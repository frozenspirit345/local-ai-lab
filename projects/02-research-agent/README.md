# AI Research Agent · Consulta local

A primeira ferramenta do Projeto 02 recebe uma pergunta e procura trechos em duas fontes sintéticas de `sources.json`. Cada resultado mostra o título, o identificador e a linha original da fonte.

A busca ignora acentos, diferenças de maiúsculas e minúsculas e palavras comuns, como `qual`, `é` e `do`. Uma linha corresponde quando contém todos os termos restantes como palavras inteiras. Os resultados seguem a ordem das fontes e das linhas no arquivo.

## Ambiente e execução no PowerShell

Na raiz do repositório, com o Python 3.12 instalado:

```powershell
Set-Location .\projects\02-research-agent
py -3.12 -m venv .venv
```

A ferramenta usa apenas a biblioteca padrão do Python. Na pasta do projeto, execute a consulta que encontra um trecho no inventário do farol e a consulta sem correspondência:

```powershell
.\.venv\Scripts\python.exe .\research.py "Qual é o intervalo da luz do farol de Aurora?"
.\.venv\Scripts\python.exe .\research.py "Qual é a profundidade da lagoa?"
```

A primeira consulta retorna `farol-aurora` e o trecho `O intervalo da luz do Farol de Aurora é de doze segundos.` A segunda exibe `Nenhuma correspondência nas fontes locais.`

## Saída JSON

Use a opção `--json` para receber somente um array JSON. Cada resultado contém
`title` (título), `identifier` (identificador da fonte) e `excerpt` (trecho
original). Os acentos são preservados ao ler o JSON. Uma consulta sem
correspondência retorna `[]`.

```powershell
.\.venv\Scripts\python.exe .\research.py --json "Qual é o intervalo da luz do farol de Aurora?"
.\.venv\Scripts\python.exe .\research.py --json "Qual é a profundidade da lagoa?"
```

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
