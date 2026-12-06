from fastapi import FastAPI
from backend.routes.tickets import router as tickets_router
from backend.routes.auth import router as auth_router


app = FastAPI()

app.include_router(tickets_router)
app.include_router(auth_router)


