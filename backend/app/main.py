from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.scan_routes import router
from app.database.database import engine, Base
from app.database import scan_model



app = FastAPI(
    title="WebGuard AI",
    description="Website Vulnerability Detection System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

Base.metadata.create_all(bind=engine)


app.include_router(router)

@app.get("/")
def home():
    return {
        "message": "Welcome to WebGuard AI API"
    }

@app.get("/health")
def health():
    return {
        "status": "running"
    }