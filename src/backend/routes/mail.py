from fastapi import APIRouter
from starlette.responses import JSONResponse
from fastapi_mail import FastMail, MessageSchema, MessageType
from backend.schemas.email_schema import EmailSchema
from backend.config.email_config import conf

router = APIRouter()

@router.post("/email")
async def send_mail(email: EmailSchema):
    html = """
            <p> Hi, this is a test mail.
           """

    message = MessageSchema(
        subject="Welcome",
        recipients=email.email,
        body=html,
        subtype=MessageType.html)

    fm = FastMail(conf)
    await fm.send_message(message)
    return JSONResponse(status_code=200, content={"message": "email has been sent"} )


