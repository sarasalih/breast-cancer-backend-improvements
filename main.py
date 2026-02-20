from fastapi import FastAPI, File, UploadFile, HTTPException
from PIL import Image
import io

app = FastAPI()

# الأنواع المسموحة
ALLOWED_TYPES = {"image/jpeg", "image/png"}
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

# حدود الحجم والأبعاد
MAX_MB = 10
MIN_W, MIN_H = 128, 128
MAX_W, MAX_H = 6000, 6000


def looks_like_ultrasound(img: Image.Image) -> bool:
    # Heuristic بسيط: غالبًا السونار grayscale
    if img.mode not in ("L", "RGB", "RGBA"):
        img = img.convert("RGB")

    if img.mode == "L":
        return True  # grayscale

    rgb = img.convert("RGB").resize((128, 128))
    pixels = list(rgb.getdata())

    diffs = []
    for r, g, b in pixels[::50]:  # عينة لتسريع الأداء
        diffs.append(abs(r - g) + abs(r - b) + abs(g - b))

    avg_diff = sum(diffs) / len(diffs)
    return avg_diff < 20  # كل ما قل = أقرب للرمادي


@app.get("/")
def home():
    return {"message": "Backend is working"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):

    # 1) تحقق امتداد الملف
    filename = (file.filename or "").lower()

    if "." not in filename:
        raise HTTPException(
            status_code=400,
            detail="File must have an extension: JPG, JPEG, PNG"
        )

    ext = filename.rsplit(".", 1)[-1]
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG images are allowed"
        )

    # 2) تحقق نوع المحتوى
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid content type. Only JPG, JPEG, PNG allowed"
        )

    # 3) تحقق حجم الملف
    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)

    if size_mb > MAX_MB:
        raise HTTPException(
            status_code=400,
            detail="File too large"
        )

    # 4) تأكد أنها صورة فعلًا
    try:
        img = Image.open(io.BytesIO(contents))
        img.verify()
        img = Image.open(io.BytesIO(contents))
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file"
        )

    # 5) تحقق الأبعاد
    w, h = img.size

    if w < MIN_W or h < MIN_H or w > MAX_W or h > MAX_H:
        raise HTTPException(
            status_code=400,
            detail="Invalid image dimensions"
        )

    # 6) فحص هل تشبه السونار
    ultrasound_like = looks_like_ultrasound(img)

    return {
        "filename": file.filename,
        "width": w,
        "height": h,
        "ultrasound_like": ultrasound_like
    }