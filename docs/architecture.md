# Architecture Overview

## System Design

```
┌─────────────────────────────────────────────────────────┐
│                    Angular Frontend                      │
│         Dashboard | Alerts | Analytics | Logs           │
└──────────────────────┬──────────────────────────────────┘
                       │ REST API (HTTP)
┌──────────────────────▼──────────────────────────────────┐
│               Python Flask Backend                       │
│         /api/alerts | /api/stats | /api/logs            │
│              detector.py (Pandas Engine)                │
└────────┬─────────────────────────────┬──────────────────┘
         │                             │
┌────────▼────────┐        ┌──────────▼──────────────────┐
│  PostgreSQL DB  │        │       AWS Lambda             │
│  - access_logs  │        │  leak_processor.py           │
│  - leak_alerts  │        │  (Scheduled via EventBridge) │
│  - data_sources │        └──────────┬──────────────────┘
│  - users        │                   │
└─────────────────┘        ┌──────────▼──────────────────┐
                           │       AWS SNS                │
                           │  Email/SMS Notifications     │
                           └─────────────────────────────┘
```

## Detection Rules

| Rule | Trigger | Severity |
|---|---|---|
| Bulk Download | > 5000 records/hour | HIGH |
| Off Hours Access | Before 8AM or after 8PM | MEDIUM |
| Unknown IP | First-time IP address | HIGH |
| Multiple Sources | 5+ sources in 30 min | CRITICAL |

## AWS Components

- **Lambda**: Runs detection every 15 min via EventBridge
- **RDS (PostgreSQL)**: Stores logs and alerts
- **SNS**: Sends notifications for HIGH/CRITICAL alerts
- **S3** *(optional)*: Archive old logs
