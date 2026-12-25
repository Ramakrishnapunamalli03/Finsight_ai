from functools import lru_cache

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractCliOcrOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

from app.core.config import settings
from app.services.ocr import TESSERACT
from app.services.pdf_reader import pdfium_lock
from app.services.types import TableBlock


@lru_cache
def _converter(use_ocr: bool) -> DocumentConverter:
    options = PdfPipelineOptions()
    options.do_table_structure = True
    options.do_ocr = use_ocr
    if use_ocr:
        options.ocr_options = TesseractCliOcrOptions(
            lang=[settings.OCR_LANG], tesseract_cmd=TESSERACT
        )
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )


def extract_tables(path: str, use_ocr: bool) -> list[TableBlock]:
    with pdfium_lock:
        document = _converter(use_ocr).convert(path).document

    tables = []
    for table in document.tables:
        markdown = table.export_to_markdown(doc=document).strip()
        if markdown:
            page = table.prov[0].page_no if table.prov else None
            tables.append(TableBlock(page=page, markdown=markdown))
    return tables