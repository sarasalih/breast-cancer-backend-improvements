from fastapi import Depends, APIRouter, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.analysis import Analysis
from app.models.user import User
from app.routes.auth import get_current_user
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
async def predict(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()

    validate_extension(file.filename)
    validate_content_type(file.content_type)

    contents = await read_file_bytes(file)
    img = open_and_verify_image(contents)

    w, h = validate_dimensions(img)

    ultrasound_like = looks_like_ultrasound(img)
    if not ultrasound_like:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image does not appear to be an ultrasound image",
        )

    processed = preprocess_for_model(img, target_size=(224, 224))

    has_tumor = gate_has_tumor(processed["input_array"])

    if not has_tumor:
        new_analysis = Analysis(
            user_id=current_user.id,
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
                "user_id": current_user.id
            },
        }

    mask_path = segment_tumor(processed["input_array"])
    tumor_type = classify_tumor_type(processed["input_array"])

    new_analysis = Analysis(
        user_id=current_user.id,
        filename=file.filename,
        has_tumor=True,
        tumor_type=tumor_type,
        mask_path=mask_path
    )

    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    return {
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
            "preprocess": processed["meta"],
            "user_id": current_user.id
        }
    }


@router.get("/history")
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    analyses = db.query(Analysis).filter(
        Analysis.user_id == current_user.id
    ).all()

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
def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()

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