# Local RAG · Extração e chunking de PDF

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

## Testes

Execute os testes com o mesmo ambiente virtual. Os PDFs sintéticos são gerados em uma pasta temporária pelo `unittest`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
