# Local RAG · Indexação local de PDF

O extrator retorna o texto associado a cada página na ordem do PDF, com numeração a partir de 1. Páginas vazias mantêm sua posição quando há texto extraível em outra página. Se o PDF estiver inválido ou o documento inteiro estiver sem texto extraível, o comando informa a causa e sai com código `1`. PDFs digitalizados podem exigir OCR.

## Instalação no PowerShell

Na raiz do repositório, com o Python 3.12 instalado, execute:

```powershell
Set-Location .\projects\01-local-rag
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Extração

Na pasta do projeto, substitua `documento.pdf` pelo caminho do PDF. Cada texto aparece sob o número da sua página.

```powershell
.\.venv\Scripts\python.exe .\extract_pdf.py .\documento.pdf
```

## Chunking por página

`chunk_pages` recebe os objetos `PageText` do extrator e retorna objetos `TextChunk` com o texto do trecho e o número original da página (`page_number`). Por padrão, cada trecho tem até 1.000 caracteres e a sobreposição é de 150 caracteres. Páginas vazias ou com apenas espaços em branco são puladas, e a sobreposição recomeça a cada página.

Na pasta do projeto, execute no PowerShell:

```powershell
@'
from chunking import chunk_pages
from extract_pdf import extract_pages

pages = extract_pages("documento.pdf")
for chunk in chunk_pages(pages, chunk_size=1000, overlap=150):
    print(f"Pagina {chunk.page_number}: {chunk.text}")
'@ | .\.venv\Scripts\python.exe -
```

`chunk_size` e `overlap` são contagens de caracteres. Informe um tamanho positivo e uma sobreposição de zero até um caractere a menos que o tamanho.

## Embeddings no Ollama local

Com o Ollama em execução, confirme que `nomic-embed-text` está instalado e que `ollama ps` não mostra outro modelo carregado. Se o modelo ainda não estiver instalado, use `ollama pull nomic-embed-text`.

```powershell
ollama list
ollama ps
```

Na pasta do projeto, substitua `documento.pdf` pelo arquivo que deseja processar. O exemplo exibe a página e a dimensão de cada vetor na ordem dos trechos.

```powershell
@'
from chunking import chunk_pages
from embeddings import embed_chunks
from extract_pdf import extract_pages

chunks = chunk_pages(extract_pages("documento.pdf"))
for item in embed_chunks(chunks):
    print(f"Pagina {item.chunk.page_number}: {len(item.vector)} dimensoes")
'@ | .\.venv\Scripts\python.exe -
```

`embed_chunks` usa `POST /api/embed` em `127.0.0.1:11434`, com timeout padrão de 30 segundos nas operações de rede. A função envia os textos com o prefixo `search_document: ` usado pelo modelo e preserva cada `TextChunk` original no resultado. O cliente exige um vetor de 768 valores numéricos finitos por trecho. `EmbeddingError` informa falhas de conexão, timeout, HTTP ou formato da resposta. [API do Ollama](https://docs.ollama.com/api/embed) · [Documentação do modelo](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5)

## Persistência no ChromaDB

Na pasta do projeto, com o Ollama pronto para gerar os vetores, execute no PowerShell:

```powershell
@'
from contextlib import closing
from pathlib import Path

import chromadb
from chromadb.config import Settings

from chunking import chunk_pages
from embeddings import embed_chunks
from extract_pdf import extract_pages
from indexing import index_chunks, pdf_document_id

pdf = Path("documento.pdf")
config = {"chunk_size": 1000, "overlap": 150}
chunks = chunk_pages(extract_pages(pdf), **config)
embedded = embed_chunks(chunks)

settings = Settings(anonymized_telemetry=False)
with closing(chromadb.PersistentClient(path="chroma_db", settings=settings)) as client:
    ids = index_chunks(client, pdf_document_id(pdf), embedded, **config)
    print(f"Registros gravados ou atualizados: {len(ids)}")
'@ | .\.venv\Scripts\python.exe -
```

O banco local fica em `chroma_db/`, ignorado pelo Git. Na coleção `local_rag`, cada registro guarda o vetor já gerado pelo Ollama, o texto, `document_id` e `page_number`, além da posição do trecho e da configuração usada. O identificador do documento é o SHA-256 dos bytes do PDF. O ID de cada trecho deriva desse identificador, do modelo, de `chunk_size`, de `overlap` e da posição no documento. Repetir a indexação com o mesmo PDF e configuração atualiza os mesmos registros via `upsert`. [Documentação do ChromaDB](https://docs.trychroma.com/docs/collections/update-data)

## Testes

Execute os testes com o mesmo ambiente virtual. Os PDFs e os bancos ChromaDB usados nos testes ficam em pastas temporárias. As respostas do Ollama são simuladas pelo `unittest`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
