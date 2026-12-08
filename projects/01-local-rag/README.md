# Local RAG · Extração de PDF

O extrator retorna o texto associado a cada página na ordem do PDF, com numeração a partir de 1. Páginas vazias mantêm sua posição quando há texto extraível em outra página. Se o PDF estiver inválido ou o documento inteiro estiver sem texto extraível, o comando informa a causa e sai com código `1`. PDFs digitalizados podem exigir OCR.

## Instalação no PowerShell

Na raiz do repositório, com o Python 3.12 instalado, execute:

```powershell
Set-Location .\projects\01-local-rag
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Extração e testes

Na pasta do projeto, substitua `documento.pdf` pelo caminho do PDF. Cada texto aparece sob o número da sua página.

```powershell
.\.venv\Scripts\python.exe .\extract_pdf.py .\documento.pdf
```

Execute os testes com o mesmo ambiente virtual. Os PDFs sintéticos são gerados em uma pasta temporária pelo `unittest`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
