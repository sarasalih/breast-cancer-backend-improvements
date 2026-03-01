from fastapi import APIRouter, UploadFile, File, HTTPException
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
async def predict(file: UploadFile = File(...)):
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

    # 7) Preprocess (this is what the real AI model will use later)
    processed = preprocess_for_model(img, target_size=(224, 224))

    # 8) Mock AI flow (will be replaced by real model later)
    has_tumor = gate_has_tumor(processed["input_array"])

    if not has_tumor:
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

    return {
        "status": "success",
        "analysis": {
            "has_tumor": True,
            "tumor_type": tumor_type,   # benign/malignant (mock)
            "mask_path": mask_path      # mock path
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