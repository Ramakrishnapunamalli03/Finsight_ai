import threading

import pypdfium2 as pdfium

from app.core.config import settings
from app.services.ocr import ocr_image
from app.services.types import PageText

# PDFium is not thread-safe, and uploads are processed in background threads.
pdfium_lock = threading.Lock()


def read_pdf(path: str) -> list[PageText]:
    pages: list[PageText] = []
    with pdfium_lock:
        pdf = pdfium.PdfDocument(path)
        try:
            for index in range(len(pdf)):
                page = pdf[index]
                textpage = page.get_textpage()
                text = textpage.get_text_bounded().replace("\r\n", "\n").strip()
                method = "text"
                if len(text) < settings.MIN_TEXT_CHARS:
                    image = page.render(scale=settings.OCR_DPI / 72).to_pil()
                    text = ocr_image(image).strip()
                    method = "ocr"
                textpage.close()
                page.close()
                pages.append(PageText(page=index + 1, text=text, method=method))
        finally:
            pdf.close()
    return pages