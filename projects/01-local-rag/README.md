# Local RAG · Indexação local de PDF

O extrator retorna o texto associado a cada página na ordem do PDF, com numeração a partir de 1. Páginas vazias mantêm sua posição quando há texto extraível em outra página. Se o PDF estiver inválido ou o documento inteiro estiver sem texto extraível, o comando informa a causa e sai com código `1`. PDFs digitalizados podem exigir OCR.

## Instalação no PowerShell

Na raiz do repositório, com o Python 3.12 instalado, execute:

```powershell
Set-Location .\projects\01-local-rag
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Interface local

Com o Ollama em execução e `nomic-embed-text` e `qwen2.5-coder:7b` instalados, abra a interface no PowerShell a partir da pasta do projeto.

```powershell
.\.venv\Scripts\python.exe -m streamlit run .\app.py --server.address=127.0.0.1 --browser.gatherUsageStats=false
```

Selecione um PDF de até 10 MiB e clique em **Indexar PDF**. O app valida o arquivo e exige texto extraível. Depois da indexação, use **Perguntar** quantas vezes quiser para ver a resposta, as páginas citadas e os trechos recuperados. Trocar de arquivo limpa a resposta e pede uma nova indexação. Os vetores e os trechos ficam no ChromaDB local em `chroma_db/`.

O app consulta os modelos carregados no Ollama e espera o modelo anterior sair da memória antes de alternar entre a busca e a geração. Se houver outro modelo carregado, a interface informa qual precisa ser encerrado. [Modelos carregados no Ollama](https://docs.ollama.com/api/ps)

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

## Recuperação de trechos

Depois de indexar o PDF, use o mesmo arquivo e os mesmos valores de `chunk_size` e `overlap` usados na indexação. A função gera o vetor da pergunta no Ollama local com `nomic-embed-text` e o prefixo `search_query: `. O ChromaDB filtra os registros pelo identificador do PDF, modelo e configuração de chunking antes de ranquear os trechos. [Busca no ChromaDB](https://docs.trychroma.com/docs/querying-collections/query-and-get) · [Documentação do modelo](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5)

Na pasta do projeto, com o Ollama em execução, substitua `documento.pdf` e a pergunta no exemplo para PowerShell.

```powershell
@'
from contextlib import closing

import chromadb
from chromadb.config import Settings

from indexing import pdf_document_id
from retrieval import retrieve_chunks

settings = Settings(anonymized_telemetry=False)
with closing(chromadb.PersistentClient(path="chroma_db", settings=settings)) as client:
    results = retrieve_chunks(
        client, pdf_document_id("documento.pdf"), "Qual e o tema do documento?",
        chunk_size=1000, overlap=150, top_k=5,
    )
    for chunk in results:
        print(f"Pagina {chunk.page_number}: {chunk.text}")
'@ | .\.venv\Scripts\python.exe -
```

O retorno contém até `top_k` objetos `TextChunk` na ordem da busca, com texto e número original da página. Use um `top_k` positivo. Uma pergunta vazia ou uma seleção sem registros retorna `[]` antes de chamar o Ollama.

## Testes

Execute os testes com o mesmo ambiente virtual. Os PDFs e os bancos ChromaDB usados nos testes ficam em pastas temporárias. As respostas do Ollama são simuladas pelo `unittest`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

A suíte passou nos 35 testes. Na verificação com Ollama e um banco temporário, `What is the capital of Japan?` retornou a página 2 do PDF de geografia em primeiro lugar nas configurações `160/5` e `40/10` (`chunk_size`/`overlap`). Os dois PDFs permaneceram isolados na busca.
