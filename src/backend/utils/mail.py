from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from starlette.responses import JSONResponse
from fastapi_mail import FastMail, MessageSchema, MessageType
from backend.schemas.email_schema import EmailSchema
from backend.config.email_config import conf

load_dotenv()

async def send_mail(email: EmailSchema, token: str):
    try:
        verification_url = f"http://localhost:8000/auth/verify-email?token={token}"
        html = f"""
        <html>
        <body>
            <p>Hi,</p>
            <p>Welcome!
            Welcome to AI Support Intelligence Platform.
            Click <a href="{verification_url}">on this to verify your account.</a>.   
            </p>
            <p>{verification_url}</p>
        </body>
        </html>
        """

        message = MessageSchema(
        subject="Welcome",
        recipients=[email],
        body=html,
        subtype=MessageType.html)

        fm = FastMail(conf)
        await fm.send_message(message)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Email delivery failed{e} ")
      


