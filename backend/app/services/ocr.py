from pathlib import Path

import pytesseract
from PIL import Image

from app.core.config import settings

TESSERACT = settings.TESSERACT_CMD if Path(settings.TESSERACT_CMD).exists() else "tesseract"
pytesseract.pytesseract.tesseract_cmd = TESSERACT


def ocr_image(image: Image.Image) -> str:
    return pytesseract.image_to_string(image, lang=settings.OCR_LANG)