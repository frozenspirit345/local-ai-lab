from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import chromadb
from chromadb.api import ClientAPI
from chromadb.config import Settings
from chromadb.errors import ChromaError
import streamlit as st
from streamlit.runtime.uploaded_file_manager import UploadedFile

from chunking import chunk_pages
from embeddings import MODEL as EMBEDDING_MODEL, EmbeddingError, embed_chunks
from extract_pdf import PdfExtractionError, extract_pages
from generation import MODEL as GENERATION_MODEL, GenerationError, generate_answer
from indexing import index_chunks, pdf_document_id
from ollama_runtime import OLLAMA_LOCK, OllamaRuntimeError, select_model
from retrieval import retrieve_chunks


MAX_PDF_MIB = 10
CHUNK_CONFIG = {"chunk_size": 1000, "overlap": 150}


def open_database() -> ClientAPI:
    return chromadb.PersistentClient(path="chroma_db", settings=Settings(anonymized_telemetry=False))


def index_pdf(upload: UploadedFile) -> tuple[str, int]:
    if not 0 < upload.size <= MAX_PDF_MIB * 1024 * 1024:
        raise PdfExtractionError(f"Selecione um PDF com conteúdo e no máximo {MAX_PDF_MIB} MiB.")

    with TemporaryDirectory() as directory:
        pdf = Path(directory) / "documento.pdf"
        pdf.write_bytes(upload.getbuffer())
        chunks = chunk_pages(extract_pages(pdf), **CHUNK_CONFIG)
        document_id = pdf_document_id(pdf)

    with OLLAMA_LOCK:
        select_model(EMBEDDING_MODEL)
        embedded = embed_chunks(chunks)
    with closing(open_database()) as client:
        ids = index_chunks(client, document_id, embedded, **CHUNK_CONFIG)
    return document_id, len(ids)


def clear_selection() -> None:
    for key in ("indexed_pdf", "answer_result", "question"):
        st.session_state.pop(key, None)


def main() -> None:
    st.set_page_config(page_title="Local RAG", page_icon="📄")
    st.title("Pergunte ao seu PDF")
    st.caption("Local RAG · Processamento no seu computador")

    st.subheader("Documento")
    upload = st.file_uploader(
        "Selecione um PDF", type="pdf", max_upload_size=MAX_PDF_MIB,
        on_change=clear_selection, key="pdf_upload",
    )
    indexed = st.session_state.get("indexed_pdf")
    if upload is None:
        return

    if indexed is None and st.button("Indexar PDF", type="primary"):
        try:
            with st.spinner("Validando e indexando o PDF…"):
                indexed = index_pdf(upload)
            st.session_state.indexed_pdf = indexed
            st.rerun()
        except (PdfExtractionError, EmbeddingError, OllamaRuntimeError) as error:
            st.error(str(error))
        except (ChromaError, OSError):
            st.error("Não foi possível gravar o PDF no índice local.")

    if indexed is None:
        return

    document_id, count = indexed
    st.success(f"PDF indexado · {count} trechos disponíveis")
    st.subheader("Pergunta")
    with st.form("ask_pdf", clear_on_submit=True):
        question = st.text_input("O que você quer saber?", key="question")
        submitted = st.form_submit_button("Perguntar", type="primary")

    if submitted:
        st.session_state.pop("answer_result", None)
        if not question.strip():
            st.warning("Digite uma pergunta para consultar o PDF.")
        else:
            try:
                with (
                    st.spinner("Buscando trechos e preparando a resposta…"),
                    OLLAMA_LOCK,
                    closing(open_database()) as client,
                ):
                    select_model(EMBEDDING_MODEL)
                    chunks = retrieve_chunks(client, document_id, question, **CHUNK_CONFIG)
                    if chunks:
                        select_model(GENERATION_MODEL)
                    answer = generate_answer(question, chunks)
                st.session_state.answer_result = (question, answer, chunks)
            except (EmbeddingError, GenerationError, OllamaRuntimeError) as error:
                st.error(str(error))
            except (ChromaError, OSError):
                st.error("Não foi possível consultar o índice local.")

    if result := st.session_state.get("answer_result"):
        asked, answer, chunks = result
        st.subheader("Resposta")
        st.text(asked)
        st.text(answer.text)
        pages = ", ".join(str(page) for page in answer.source_pages)
        st.text(f"Páginas citadas: {pages}" if pages else "Páginas citadas: nenhuma")
        with st.expander(f"Trechos recuperados ({len(chunks)})", expanded=True):
            for chunk in chunks:
                st.markdown(f"**Página {chunk.page_number}**")
                st.text(chunk.text)


if __name__ == "__main__":
    main()
