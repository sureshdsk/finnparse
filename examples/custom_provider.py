"""Example: use a custom OCR provider with finn-parse."""

from finn_parse import parse_statement, parse_cc_statement
from finn_parse.models import OCRResult, PageResult
from finn_parse.providers import OCRProvider, register_provider


class PyMuPDFProvider(OCRProvider):
    """Use PyMuPDF instead of the default LiteParse provider."""

    def extract(self, file_path=None, file_bytes=None, password=None):
        import pymupdf

        if file_path:
            doc = pymupdf.open(str(file_path))
        else:
            doc = pymupdf.open(stream=file_bytes, filetype="pdf")

        if password:
            doc.authenticate(password)

        pages = []
        full_text = []
        for i, page in enumerate(doc):
            text = page.get_text()
            pages.append(PageResult(page_number=i + 1, text=text))
            full_text.append(text)

        return OCRResult(text="\n".join(full_text), pages=pages)


# Register once, use everywhere
register_provider("pymupdf", PyMuPDFProvider)

# Works with both bank statements and credit cards
result = parse_statement("statement.pdf", provider="pymupdf", password="xxx")
cc_result = parse_cc_statement("cc_statement.pdf", provider="pymupdf")
