# AI Research Agent · Consulta local

A primeira ferramenta do Projeto 02 recebe uma pergunta e procura trechos em duas fontes sintéticas de `sources.json`. Cada resultado mostra o título, o identificador e a linha original da fonte.

A busca ignora acentos, diferenças de maiúsculas e minúsculas e palavras comuns, como `qual`, `é` e `do`. Uma linha corresponde quando contém todos os termos restantes como palavras inteiras. Os resultados seguem a ordem das fontes e das linhas no arquivo.

Se a busca literal não encontrar trechos, expressões como “tempo entre os
clarões” e “intervalo entre os clarões” são consultadas como “intervalo da luz”.
A busca continua exigindo os outros termos relevantes da pergunta.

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

## Relatório com trechos e fontes

O `report.py` recebe o JSON da busca pela entrada padrão e escreve um relatório
Markdown. Cada trecho mantém o identificador de origem, e a seção **Fontes**
lista uma vez o título e o identificador de cada fonte, na ordem em que ela aparece.

```powershell
.\.venv\Scripts\python.exe .\research.py --json "Qual é o intervalo da luz do farol de Aurora?" |
    .\.venv\Scripts\python.exe -X utf8 .\report.py

.\.venv\Scripts\python.exe .\research.py --json "Qual é a profundidade da lagoa?" |
    .\.venv\Scripts\python.exe -X utf8 .\report.py
```

A primeira consulta cita `farol-aurora` junto ao trecho original e na lista de
fontes. A segunda gera um relatório com a mensagem **Nenhuma correspondência nas
fontes locais.** Uma entrada JSON inválida gera uma mensagem de erro e código
de saída 2.

## Avaliação da busca e do relatório

O arquivo `evaluation_cases.json` reúne nove consultas com os títulos,
identificadores e trechos esperados. Três consultas têm `expected_results: []`,
o que representa ausência de evidência nas fontes locais. O avaliador executa
`research.py --json` e passa a saída para `report.py`. Cada caso verifica o
JSON e o relatório. O resultado inclui a pontuação e detalhes das divergências.

Na pasta do projeto, execute no PowerShell:

```powershell
.\.venv\Scripts\python.exe -X utf8 .\evaluate.py
```

O código de saída é 0 quando todos os casos passam e 1 quando há divergência.
A avaliação atual aprova os nove casos. A pergunta sobre o intervalo entre os
clarões cita `farol-aurora` e recupera o trecho de doze segundos. As três
consultas sem evidência continuam com resultados vazios.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
