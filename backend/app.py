from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from config import Config
from detector import run_detection

app = Flask(__name__)
CORS(app)


def get_db_connection():
    return psycopg2.connect(Config.DATABASE_URL)


# ─── Alerts ────────────────────────────────────────────────

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT la.id, u.username, ds.name AS source_name,
               la.severity, la.alert_type, la.description,
               la.is_resolved, la.detected_at
        FROM leak_alerts la
        JOIN users u ON la.user_id = u.id
        JOIN data_sources ds ON la.source_id = ds.id
        ORDER BY la.detected_at DESC
        LIMIT 100
    """)
    rows = cursor.fetchall()
    conn.close()
    alerts = [
        {
            "id": r[0], "username": r[1], "source": r[2],
            "severity": r[3], "type": r[4], "description": r[5],
            "resolved": r[6], "detected_at": str(r[7])
        }
        for r in rows
    ]
    return jsonify(alerts)


@app.route('/api/alerts/<int:alert_id>/resolve', methods=['PUT'])
def resolve_alert(alert_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE leak_alerts SET is_resolved = TRUE, resolved_at = NOW()
        WHERE id = %s
    """, (alert_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Alert resolved", "id": alert_id})


# ─── Stats / Analytics ─────────────────────────────────────

@app.route('/api/stats', methods=['GET'])
def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM leak_alerts WHERE is_resolved = FALSE")
    open_alerts = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leak_alerts WHERE detected_at >= NOW() - INTERVAL '24 hours'")
    alerts_today = cursor.fetchone()[0]

    cursor.execute("SELECT severity, COUNT(*) FROM leak_alerts GROUP BY severity")
    by_severity = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT COUNT(*) FROM data_sources WHERE is_active = TRUE")
    active_sources = cursor.fetchone()[0]

    conn.close()
    return jsonify({
        "open_alerts": open_alerts,
        "alerts_today": alerts_today,
        "by_severity": by_severity,
        "active_sources": active_sources
    })


@app.route('/api/alerts/trend', methods=['GET'])
def get_trend():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DATE(detected_at) AS day, COUNT(*) AS count
        FROM leak_alerts
        WHERE detected_at >= NOW() - INTERVAL '7 days'
        GROUP BY day ORDER BY day
    """)
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{"date": str(r[0]), "count": r[1]} for r in rows])


# ─── Trigger Detection Manually ────────────────────────────

@app.route('/api/detect', methods=['POST'])
def trigger_detection():
    alerts = run_detection()
    return jsonify({"message": f"{len(alerts)} alert(s) generated", "alerts": alerts})


# ─── Access Logs ───────────────────────────────────────────

@app.route('/api/logs', methods=['GET'])
def get_logs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT al.id, u.username, ds.name, al.action,
               al.records_accessed, al.ip_address, al.accessed_at
        FROM access_logs al
        JOIN users u ON al.user_id = u.id
        JOIN data_sources ds ON al.source_id = ds.id
        ORDER BY al.accessed_at DESC
        LIMIT 50
    """)
    rows = cursor.fetchall()
    conn.close()
    return jsonify([
        {
            "id": r[0], "username": r[1], "source": r[2],
            "action": r[3], "records": r[4], "ip": r[5], "time": str(r[6])
        }
        for r in rows
    ])


if __name__ == '__main__':
    app.run(debug=True, port=5000)
