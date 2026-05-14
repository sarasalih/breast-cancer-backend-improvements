from app.models import analysis
from app.models import user
from app.models.patient import Patient
from app.database import engine
from app.database import Base
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.predict import router as predict_router
from app.routes.auth import router as auth_router
from app.routes.patient import router as patient_router

app = FastAPI(title="Breast Cancer Detection Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "https://graduation-project-elpis-ai-final-f.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "Backend is working"}

app.include_router(predict_router)
app.include_router(auth_router)
app.include_router(patient_router)