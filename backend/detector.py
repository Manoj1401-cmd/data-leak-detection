import pandas as pd
from datetime import datetime, timedelta
import psycopg2
from config import Config


def get_db_connection():
    return psycopg2.connect(Config.DATABASE_URL)


def load_access_logs(hours: int = 24) -> pd.DataFrame:
    """Load recent access logs into a Pandas DataFrame."""
    conn = get_db_connection()
    query = """
        SELECT 
            al.id, al.user_id, u.username, al.source_id, ds.name AS source_name,
            al.action, al.records_accessed, al.ip_address, al.accessed_at
        FROM access_logs al
        JOIN users u ON al.user_id = u.id
        JOIN data_sources ds ON al.source_id = ds.id
        WHERE al.accessed_at >= NOW() - INTERVAL '%s hours'
        ORDER BY al.accessed_at DESC
    """
    df = pd.read_sql_query(query, conn, params=(hours,))
    conn.close()
    return df


def detect_bulk_downloads(df: pd.DataFrame) -> list:
    """Flag users who accessed more than threshold records in a short window."""
    alerts = []
    threshold = Config.BULK_DOWNLOAD_THRESHOLD

    df['accessed_at'] = pd.to_datetime(df['accessed_at'])
    grouped = df.groupby(['user_id', 'source_id'])['records_accessed'].sum().reset_index()

    flagged = grouped[grouped['records_accessed'] > threshold]
    for _, row in flagged.iterrows():
        alerts.append({
            "user_id": int(row['user_id']),
            "source_id": int(row['source_id']),
            "severity": "HIGH",
            "alert_type": "BULK_DOWNLOAD",
            "description": f"User accessed {row['records_accessed']} records — exceeds threshold of {threshold}"
        })
    return alerts


def detect_off_hours_access(df: pd.DataFrame) -> list:
    """Flag accesses that occurred outside business hours."""
    alerts = []
    df['accessed_at'] = pd.to_datetime(df['accessed_at'])
    df['hour'] = df['accessed_at'].dt.hour

    off_hours = df[(df['hour'] >= Config.OFF_HOURS_START) | (df['hour'] < Config.OFF_HOURS_END)]
    for _, row in off_hours.iterrows():
        alerts.append({
            "user_id": int(row['user_id']),
            "source_id": int(row['source_id']),
            "severity": "MEDIUM",
            "alert_type": "OFF_HOURS_ACCESS",
            "description": f"Data accessed at {row['accessed_at']} — outside business hours"
        })
    return alerts


def detect_unusual_ip(df: pd.DataFrame) -> list:
    """Flag accesses from IPs that appear for the first time."""
    alerts = []
    conn = get_db_connection()

    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT ip_address FROM access_logs WHERE accessed_at < NOW() - INTERVAL '1 day'")
    known_ips = {row[0] for row in cursor.fetchall()}
    conn.close()

    unique_ips = df[~df['ip_address'].isin(known_ips)]
    for _, row in unique_ips.iterrows():
        alerts.append({
            "user_id": int(row['user_id']),
            "source_id": int(row['source_id']),
            "severity": "HIGH",
            "alert_type": "UNUSUAL_IP",
            "description": f"Access from unknown IP: {row['ip_address']}"
        })
    return alerts


def save_alerts(alerts: list):
    """Persist detected alerts to the database."""
    if not alerts:
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    for alert in alerts:
        cursor.execute("""
            INSERT INTO leak_alerts (user_id, source_id, severity, alert_type, description)
            VALUES (%s, %s, %s, %s, %s)
        """, (alert['user_id'], alert['source_id'], alert['severity'],
              alert['alert_type'], alert['description']))
    conn.commit()
    conn.close()


def run_detection():
    """Main detection pipeline."""
    print(f"[{datetime.now()}] Running leak detection...")
    df = load_access_logs(hours=24)

    if df.empty:
        print("No recent access logs found.")
        return []

    alerts = []
    alerts += detect_bulk_downloads(df)
    alerts += detect_off_hours_access(df)
    alerts += detect_unusual_ip(df)

    save_alerts(alerts)
    print(f"[{datetime.now()}] Detection complete. {len(alerts)} alert(s) generated.")
    return alerts
