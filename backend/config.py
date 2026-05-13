import os

class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", 5432)
    DB_NAME = os.getenv("DB_NAME", "leak_detection")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "password")

    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:123456789:leak-alerts")

    BULK_DOWNLOAD_THRESHOLD = int(os.getenv("BULK_DOWNLOAD_THRESHOLD", 5000))
    OFF_HOURS_START = int(os.getenv("OFF_HOURS_START", 20))  # 8 PM
    OFF_HOURS_END = int(os.getenv("OFF_HOURS_END", 8))       # 8 AM
