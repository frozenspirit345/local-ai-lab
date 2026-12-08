import unittest

from chunking import TextChunk, chunk_pages
from extract_pdf import PageText


class ChunkPagesTests(unittest.TestCase):
    def test_pagina_curta_preserva_texto_e_numero(self) -> None:
        self.assertEqual(chunk_pages([PageText(3, " Olá ")]), [TextChunk(3, " Olá ")])

    def test_pagina_longa_com_sobreposicao(self) -> None:
        chunks = chunk_pages([PageText(2, "abcdefghijk")], chunk_size=5, overlap=2)

        self.assertEqual(
            chunks, [TextChunk(2, "abcde"), TextChunk(2, "defgh"), TextChunk(2, "ghijk")]
        )

    def test_ultimo_trecho_pode_ser_menor(self) -> None:
        chunks = chunk_pages([PageText(1, "abcdefghi")], chunk_size=5, overlap=2)

        self.assertEqual(
            chunks, [TextChunk(1, "abcde"), TextChunk(1, "defgh"), TextChunk(1, "ghi")]
        )

    def test_valores_padrao_contam_caracteres(self) -> None:
        text = "á" * 850 + "b" * 150 + "c" * 10

        self.assertEqual(
            chunk_pages([PageText(1, text)]),
            [TextChunk(1, text[:1000]), TextChunk(1, text[850:])],
        )

    def test_pula_paginas_vazias_e_paginas_so_com_espacos(self) -> None:
        pages = [PageText(1, ""), PageText(2, " \n\t"), PageText(3, "Texto")]

        self.assertEqual(chunk_pages(pages), [TextChunk(3, "Texto")])

    def test_sobreposicao_recomeca_em_cada_pagina(self) -> None:
        pages = [PageText(7, "abcdef"), PageText(8, "UVWXYZ")]

        self.assertEqual(
            chunk_pages(pages, chunk_size=4, overlap=2),
            [
                TextChunk(7, "abcd"),
                TextChunk(7, "cdef"),
                TextChunk(8, "UVWX"),
                TextChunk(8, "WXYZ"),
            ],
        )

    def test_aceita_sobreposicao_zero(self) -> None:
        self.assertEqual(
            chunk_pages([PageText(1, "abcdef")], chunk_size=3, overlap=0),
            [TextChunk(1, "abc"), TextChunk(1, "def")],
        )

    def test_rejeita_tamanho_zero_ou_negativo(self) -> None:
        for chunk_size in (0, -1):
            with self.subTest(chunk_size=chunk_size):
                with self.assertRaisesRegex(ValueError, "tamanho do trecho deve ser positivo"):
                    chunk_pages([], chunk_size=chunk_size, overlap=0)

    def test_rejeita_sobreposicao_negativa_igual_ou_maior_que_o_tamanho(self) -> None:
        for overlap in (-1, 5, 6):
            with self.subTest(overlap=overlap):
                with self.assertRaisesRegex(ValueError, "sobreposição deve ser não negativa"):
                    chunk_pages([], chunk_size=5, overlap=overlap)
