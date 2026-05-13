# 🔐 Data Leak Detection System

A full-stack data leak detection platform that monitors, detects, and alerts on anomalous data access patterns using Python, SQL, AWS Lambda, Pandas, and Angular.

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| Backend / Detection Engine | Python 3.10+, Pandas |
| Serverless Processing | AWS Lambda |
| Database | SQL (PostgreSQL) |
| Frontend Dashboard | Angular 16+ |
| Cloud | AWS (Lambda, S3, RDS, SNS) |
| API | REST APIs (Flask) |

---

## 📁 Project Structure

```
data-leak-detection/
├── backend/               # Python Flask REST API + detection engine
│   ├── app.py
│   ├── detector.py
│   ├── requirements.txt
│   └── config.py
├── lambda/                # AWS Lambda function for serverless processing
│   └── leak_processor.py
├── sql/                   # Database schema and seed data
│   ├── schema.sql
│   └── seed.sql
├── frontend/              # Angular dashboard
│   └── src/
│       └── app/
│           ├── components/
│           │   ├── dashboard/
│           │   ├── alerts/
│           │   └── analytics/
│           ├── services/
│           └── models/
└── docs/
    └── architecture.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL
- AWS CLI configured

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend Setup

```bash
cd frontend
npm install
ng serve
```

### Lambda Deployment

```bash
cd lambda
zip -r leak_processor.zip leak_processor.py
aws lambda create-function \
  --function-name DataLeakProcessor \
  --runtime python3.10 \
  --handler leak_processor.lambda_handler \
  --zip-file fileb://leak_processor.zip \
  --role arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-role
```

---

## ⚙️ Features

- ✅ Real-time data leak detection using pattern analysis
- ✅ Automated alerts via AWS SNS
- ✅ Serverless processing with AWS Lambda
- ✅ Interactive Angular dashboard with charts
- ✅ REST API for frontend-backend communication
- ✅ SQL-based audit trail and log management

---

## 📸 Dashboard Preview

The Angular dashboard provides:
- Real-time alert feed
- Leak severity heatmap
- Data source monitoring panel
- Historical analytics charts

---

## 📄 License

MIT License
