import os
from dotenv import load_dotenv
from fastapi_mail import ConnectionConfig

load_dotenv()

MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))

conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME", ""),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD", ""),
    MAIL_FROM=os.environ["MAIL_FROM"],
    MAIL_FROM_NAME=os.getenv("MAIL_FROM_NAME", "AI Support Intelligence Platform"),
    MAIL_PORT=MAIL_PORT,
    MAIL_SERVER=os.environ["MAIL_SERVER"],
    MAIL_SSL_TLS=(MAIL_PORT == 465),
    MAIL_STARTTLS=(MAIL_PORT != 465),
    USE_CREDENTIALS=bool(os.getenv("MAIL_USERNAME")),
    VALIDATE_CERTS=True,
)