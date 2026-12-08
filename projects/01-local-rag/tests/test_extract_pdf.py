from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from extract_pdf import PageText, PdfExtractionError, extract_pages


def write_test_pdf(path: Path, *page_texts: str) -> None:
    writer = PdfWriter()
    for text in page_texts:
        page = writer.add_blank_page(width=300, height=300)
        if not text:
            continue

        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({
                NameObject("/F1"): DictionaryObject({
                    NameObject("/Type"): NameObject("/Font"),
                    NameObject("/Subtype"): NameObject("/Type1"),
                    NameObject("/BaseFont"): NameObject("/Helvetica"),
                }),
            }),
        })
        content = DecodedStreamObject()
        content.set_data(f"BT /F1 12 Tf 24 250 Td ({text}) Tj ET".encode("ascii"))
        page.replace_contents(content)

    with path.open("wb") as stream:
        writer.write(stream)


class ExtractPdfTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = Path(self.enterContext(TemporaryDirectory())) / "teste.pdf"

    def test_associa_cada_texto_a_pagina_original(self) -> None:
        write_test_pdf(self.path, "Texto alfa", "Texto beta")

        self.assertEqual(
            extract_pages(self.path),
            [PageText(1, "Texto alfa"), PageText(2, "Texto beta")],
        )

    def test_preserva_pagina_vazia_quando_ha_texto_em_outra_pagina(self) -> None:
        write_test_pdf(self.path, "", "Texto da segunda pagina")

        self.assertEqual(
            extract_pages(self.path),
            [PageText(1, ""), PageText(2, "Texto da segunda pagina")],
        )

    def test_rejeita_pdf_invalido(self) -> None:
        self.path.write_bytes(b"Arquivo sem estrutura PDF.")

        with self.assertRaisesRegex(PdfExtractionError, r"^PDF inválido ou ilegível\."):
            extract_pages(self.path)

    def test_rejeita_pdf_sem_texto_extraivel(self) -> None:
        write_test_pdf(self.path, "", "   ")

        with self.assertRaisesRegex(PdfExtractionError, r"^PDF sem texto extraível\."):
            extract_pages(self.path)
