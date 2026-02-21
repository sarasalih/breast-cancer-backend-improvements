from fastapi import APIRouter, UploadFile, File, HTTPException
from app.utils.validators import (
    read_file_bytes,
    validate_content_type,
    validate_extension,
    open_and_verify_image,
    validate_dimensions,
    looks_like_ultrasound,
)

router = APIRouter()

@router.post("/predict")
async def predict(file: UploadFile = File(...)):
    # 1) تحقق امتداد الملف (JPG / JPEG / PNG)
    validate_extension(file.filename)

    # 2) تحقق نوع المحتوى (Content-Type)
    validate_content_type(file.content_type)

    # 3) اقرأ الملف وتحقق الحجم
    contents = await read_file_bytes(file)

    # 4) تأكد أنها صورة فعلًا وافتحها
    img = open_and_verify_image(contents)

    # 5) تحقق الأبعاد
    w, h = validate_dimensions(img)

    # 6) هل تشبه السونار (تحليل بسيط)
    ultrasound_like = looks_like_ultrasound(img)

    return {
        "filename": file.filename,
        "width": w,
        "height": h,
        "ultrasound_like": ultrasound_like,
    }