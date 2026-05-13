import json
import boto3
import pandas as pd
import psycopg2
import os
from datetime import datetime

# ─── DB & AWS Config ───────────────────────────────────────
DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": os.environ.get("DB_PORT", 5432),
    "dbname": os.environ["DB_NAME"],
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"]
}
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]
BULK_THRESHOLD = int(os.environ.get("BULK_THRESHOLD", 5000))

sns_client = boto3.client("sns", region_name=os.environ.get("AWS_REGION", "us-east-1"))


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def load_recent_logs() -> pd.DataFrame:
    conn = get_connection()
    query = """
        SELECT al.user_id, u.username, al.source_id, ds.name AS source_name,
               al.action, al.records_accessed, al.ip_address, al.accessed_at
        FROM access_logs al
        JOIN users u ON al.user_id = u.id
        JOIN data_sources ds ON al.source_id = ds.id
        WHERE al.accessed_at >= NOW() - INTERVAL '1 hour'
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def detect_anomalies(df: pd.DataFrame) -> list:
    alerts = []

    # Bulk download detection
    grouped = df.groupby(['user_id', 'source_id'])['records_accessed'].sum().reset_index()
    bulk = grouped[grouped['records_accessed'] > BULK_THRESHOLD]
    for _, row in bulk.iterrows():
        alerts.append({
            "user_id": int(row['user_id']),
            "source_id": int(row['source_id']),
            "severity": "HIGH",
            "alert_type": "BULK_DOWNLOAD",
            "description": f"Bulk access: {row['records_accessed']} records in last hour"
        })

    # Off-hours detection
    df['hour'] = pd.to_datetime(df['accessed_at']).dt.hour
    off_hours = df[(df['hour'] >= 20) | (df['hour'] < 8)]
    for _, row in off_hours.iterrows():
        alerts.append({
            "user_id": int(row['user_id']),
            "source_id": int(row['source_id']),
            "severity": "MEDIUM",
            "alert_type": "OFF_HOURS_ACCESS",
            "description": f"Access by {row['username']} from {row['source_name']} outside business hours"
        })

    return alerts


def save_alerts(alerts: list):
    if not alerts:
        return
    conn = get_connection()
    cursor = conn.cursor()
    for alert in alerts:
        cursor.execute("""
            INSERT INTO leak_alerts (user_id, source_id, severity, alert_type, description)
            VALUES (%s, %s, %s, %s, %s)
        """, (alert['user_id'], alert['source_id'], alert['severity'],
              alert['alert_type'], alert['description']))
    conn.commit()
    conn.close()


def send_sns_notification(alerts: list):
    if not alerts:
        return
    critical = [a for a in alerts if a['severity'] in ('HIGH', 'CRITICAL')]
    if critical:
        message = f"🚨 {len(critical)} HIGH/CRITICAL data leak alert(s) detected at {datetime.now()}\n\n"
        for a in critical:
            message += f"- [{a['severity']}] {a['alert_type']}: {a['description']}\n"

        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="🔐 Data Leak Alert",
            Message=message
        )


def lambda_handler(event, context):
    """AWS Lambda entry point — triggered on schedule (EventBridge)."""
    print(f"Lambda triggered at {datetime.now()}")
    try:
        df = load_recent_logs()
        if df.empty:
            return {"statusCode": 200, "body": "No logs to process"}

        alerts = detect_anomalies(df)
        save_alerts(alerts)
        send_sns_notification(alerts)

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Detection complete",
                "alerts_generated": len(alerts)
            })
        }
    except Exception as e:
        print(f"Error: {str(e)}")
        return {"statusCode": 500, "body": str(e)}
