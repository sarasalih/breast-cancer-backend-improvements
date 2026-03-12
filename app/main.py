from app.models import analysis
from app.models import user
from app.database import engine
from app.models.analysis import Analysis
from app.database import Base
from fastapi import FastAPI
from app.routes.predict import router as predict_router

app = FastAPI(title="Breast Cancer Detection Backend", version="1.0.0")
Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "Backend is working"}

app.include_router(predict_router)