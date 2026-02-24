import random


def predict_gate(image):
    """
    المرحلة الأولى:
    تحدد هل فيه ورم ولا لا
    ترجع True لو abnormal
    """
    return random.choice([True, False])


def segment(image):
    """
    تمثل عملية segmentation
    حالياً ترجع اسم ملف mask وهمي
    """
    return "mock_mask.png"


def classify_tumor(image):
    """
    المرحلة الثانية:
    تحدد benign او malignant
    """
    return random.choice(["benign", "malignant"])