from fastapi import Depends, APIRouter, UploadFile, File, HTTPException
from app.models.user import User
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.analysis import Analysis
import uuid
from datetime import datetime, timezone

from app.utils.validators import (
    read_file_bytes,
    validate_content_type,
    validate_extension,
    open_and_verify_image,
    validate_dimensions,
    looks_like_ultrasound,
)

from app.utils.preprocess import preprocess_for_model
from app.services.model_service import (
    gate_has_tumor,
    segment_tumor,
    classify_tumor_type,
)

router = APIRouter()


@router.post("/predict")
async def predict(user_id:int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    request_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()

    # 1) Extension check
    validate_extension(file.filename)

    # 2) Content-Type check
    validate_content_type(file.content_type)

    # 3) Read + size check
    contents = await read_file_bytes(file)

    # 4) Open image + verify
    img = open_and_verify_image(contents)

    # 5) Dimensions check
    w, h = validate_dimensions(img)

    # 6) Ultrasound heuristic
    ultrasound_like = looks_like_ultrasound(img)
    if not ultrasound_like:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image does not appear to be an ultrasound image",
        )

    # 7) Preprocess
    processed = preprocess_for_model(img, target_size=(224, 224))

    # 8) Mock AI flow
    has_tumor = gate_has_tumor(processed["input_array"])

    if not has_tumor:

       new_analysis = Analysis(
         user_id=user_id,
         filename=file.filename,
         has_tumor=False,
         tumor_type=None,
         mask_path=None
    )

    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    return {
        "status": "success",
        "analysis": {
            "has_tumor": False,
            "tumor_type": None,
            "mask_path": None
        },
        "metadata": {
            "filename": file.filename,
            "request_id": request_id,
            "timestamp": timestamp,
            "width": w,
            "height": h,
            "ultrasound_like": ultrasound_like,
            "preprocess": processed["meta"],
        },
    }

    mask_path = segment_tumor(processed["input_array"])
    tumor_type = classify_tumor_type(processed["input_array"])

    # حفظ النتيجة في قاعدة البيانات
    new_analysis = Analysis(
        user_id=user_id,
        filename=file.filename,
        has_tumor=has_tumor,
        tumor_type=tumor_type,
        mask_path=mask_path
    )

    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    response = {
        "status": "success",
        "analysis": {
            "has_tumor": True,
            "tumor_type": tumor_type,
            "mask_path": mask_path
        },
        "metadata": {
            "filename": file.filename,
            "request_id": request_id,
            "timestamp": timestamp,
            "width": w,
            "height": h,
            "ultrasound_like": ultrasound_like,
            "preprocess": processed["meta"]
        }
    }

    return response


@router.get("/history")
def get_history(user_id: int, db: Session = Depends(get_db)):

    analyses = db.query(Analysis).filter(Analysis.user_id == user_id).all()

    history = []
    for a in analyses:
        history.append({
            "analysis_id": a.id,
            "image": a.filename,
            "has_tumor": a.has_tumor,
            "tumor_type": a.tumor_type,
            "date": a.created_at
        })

    return history

@router.get("/analysis/{analysis_id}")
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    return {
        "analysis_id": analysis.id,
        "image": analysis.filename,
        "has_tumor": analysis.has_tumor,
        "tumor_type": analysis.tumor_type,
        "mask_path": analysis.mask_path,
        "date": analysis.created_at
    }


@router.post("/users")
def create_user(username: str, email: str, password: str, db: Session = Depends(get_db)):
    new_user = User(
        username=username,
        email=email,
        password=password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "user_id": new_user.id,
        "username": new_user.username,
        "email": new_user.email
    }
