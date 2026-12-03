from fastapi import FastAPI
from backend.routes.tickets import router as tickets_router
from backend.routes.auth import router as auth_router
from backend.routes.mail import router as mail_router

app = FastAPI()

app.include_router(tickets_router)
app.include_router(auth_router)
app.include_router(mail_router)

