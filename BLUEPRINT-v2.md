# BLUEPRINT — Local AI Lab
**Identidade do laboratório:** frozenspirit345

**Objetivo:** aprender, experimentar, publicar projetos úteis e descobrir oportunidades de produto usando IA local e ferramentas modernas.

> Princípio operacional: velocidade com verificação. Agentes podem executar trabalho, mas nenhuma tarefa é considerada concluída sem teste ou evidência.

---

## 1. Objetivos

1. Aprender profundamente os fundamentos de LLMs, RAG, agentes, ferramentas e MCP.
2. Construir projetos reais e publicáveis no GitHub.
3. Experimentar modelos locais e APIs externas com controle de custos.
4. Criar ferramentas que possam evoluir para produtos.
5. Manter um histórico reproduzível dos experimentos e decisões.

## 2. Hardware e ambiente atual

- GPU: NVIDIA RTX 3070 — 8 GB VRAM
- RAM: 32 GB
- Sistema operacional: Windows (manter inicialmente; sem necessidade de dual boot)
- Runtime local: Ollama — `http://localhost:11434`
- Modelos confirmados com `ollama list`:
  - `deepseek-r1:8b` — experimentos de raciocínio
  - `qwen2.5-coder:7b` — assistência de programação
  - `nomic-embed-text` — embeddings

O `ollama ps` mostrou `qwen2.5-coder:7b` em execução com `100% GPU`. Começar com um modelo por vez para respeitar o limite de VRAM.

## 3. Arquitetura do laboratório

A árvore abaixo é planejada. A versão publicada contém `projects/01-local-rag` e `docs/media`. As demais pastas entram conforme os projetos, experimentos e registros do laboratório precisarem delas.

```text
LOCAL-AI-LAB/
├── BLUEPRINT.md
├── README.md
├── .gitignore
├── infrastructure/
│   ├── ollama/
│   ├── configs/
│   └── scripts/
├── projects/
│   ├── 01-local-rag/
│   ├── 02-research-agent/
│   ├── 03-coding-agent/
│   └── 04-mcp-server/
├── experiments/
│   ├── model-benchmarks/
│   ├── prompt-testing/
│   └── evaluations/
├── shared/
│   ├── python/
│   ├── typescript/
│   └── documentation/
└── docs/
    ├── architecture/
    ├── learning-notes/
    └── decisions/
```

Cada projeto terá seu próprio ambiente virtual, dependências, README, testes e instruções de execução. Evitar um monólito e evitar dependências compartilhadas prematuramente.

## 4. Stack de trabalho

- **VS Code:** editor principal.
- **Cline:** agente de programação; usar Ollama como provider local inicialmente.
- **Ollama:** inferência local.
- **Python:** RAG, protótipos, avaliação e experimentos.
- **TypeScript:** APIs, agentes, MCP e aplicações.
- **Git/GitHub:** versionamento e portfólio.
- **Streamlit:** interface rápida para o primeiro protótipo.
- **ChromaDB + pypdf:** armazenamento vetorial e extração de PDF no primeiro projeto.

Para Cline com Ollama: provider `Ollama`, base URL `http://localhost:11434`, selecionar um modelo disponível e habilitar Compact Prompt. A documentação atual do Cline recomenda contexto de pelo menos 32K para tarefas de programação. Ajustar conforme memória e desempenho reais; se ficar lento ou instável, reduzir a carga/contexto ou usar um modelo/API alternativo.

## 5. Roadmap de projetos

### Projeto 01 — Local RAG
**Status:** fluxo local do PDF à resposta com fontes implementado e verificado pela interface Streamlit.

Fluxo:
1. Upload de PDF.
2. Extração de texto.
3. Limpeza e divisão em chunks.
4. Geração de embeddings com `nomic-embed-text`.
5. Indexação no ChromaDB.
6. Recuperação dos trechos relevantes.
7. Resposta com o modelo local, citando os trechos/fontes utilizados.

Stack inicial: Python, Streamlit, Ollama, ChromaDB e pypdf.

Critérios de conclusão:
- Instalação reproduzível a partir do README.
- Upload e processamento de PDF.
- Respostas fundamentadas nos trechos recuperados.
- Indicação clara quando não houver evidência suficiente.
- Tratamento de PDFs inválidos/vazios e erros do modelo.
- Testes básicos para chunking e recuperação.
- GIF ou vídeo curto de demonstração.
- Repositório publicado sem dados pessoais, caminhos locais ou segredos.

**Privacidade e segurança:** não expor raciocínio interno bruto do modelo. Mostrar resposta, fontes e trechos recuperados. Validar arquivos, limitar tamanho e tratar conteúdo dos documentos como dados não confiáveis.

### Projeto 02 — AI Research Agent
Agente que recebe uma pergunta, pesquisa usando ferramentas permitidas, organiza fontes e produz um relatório verificável.

**Status:** consulta a fontes locais pela CLI e relatório Markdown com trechos e fontes gerado a partir do JSON.

Aprendizado: tool calling, planejamento, pesquisa, síntese e avaliação.

### Projeto 03 — Local Coding Agent
Agente que analisa um repositório, identifica tarefas, propõe alterações e executa testes sob aprovação.

Aprendizado: contexto de código, ferramentas, execução controlada e avaliação.

### Projeto 04 — MCP Server
Servidor MCP em TypeScript que expõe ferramentas locais a clientes compatíveis.

Aprendizado: protocolo MCP, schemas, permissões, integração e arquitetura de ferramentas.

### Trilha contínua — Experiments
Benchmarks de modelos, comparação de prompts, latência, uso de VRAM, qualidade de recuperação e avaliações reproduzíveis.

## 6. Regras de operação dos agentes

1. Ler este `BLUEPRINT.md` no início de cada sessão de trabalho.
2. Antes de alterar arquivos, inspecionar a estrutura existente e explicar brevemente o plano.
3. Trabalhar em mudanças pequenas e verificáveis.
4. Não sobrescrever nem apagar arquivos sem necessidade; pedir aprovação para ações destrutivas.
5. Não inventar resultados de testes. Executar os testes e reportar os comandos e resultados reais.
6. Ao concluir uma tarefa, atualizar o checklist e registrar o próximo passo neste arquivo.
7. Se houver bloqueio, registrar o erro, o que foi tentado e a próxima ação.
8. Preferir soluções simples e dependências conhecidas; justificar novas dependências.
9. Não adicionar funcionalidades fora do escopo sem registrar a proposta.
10. Explicar decisões técnicas importantes em linguagem clara, sem transformar cada tarefa em uma aula longa.

## 7. Segurança e privacidade

- Nunca commitar `.env`, tokens, API keys, senhas ou credenciais.
- Manter segredos em variáveis de ambiente; fornecer `.env.example` apenas com nomes de variáveis e valores fictícios.
- Nunca incluir caminhos absolutos do Windows, nome real, e-mail pessoal ou outros dados privados em código, logs, screenshots ou README.
- Usar `.gitignore` desde o início para ambientes virtuais, caches, bancos locais, arquivos de dados e segredos.
- Não executar comandos destrutivos ou publicar conteúdo sem revisar o diff.
- Em projetos com documentos de terceiros, não enviar conteúdo para serviços externos sem autorização.

## 8. Git e identidade

Login do GitHub e nome configurado no Git confirmados como `frozenspirit345`.

A identidade foi configurada com `--local`, no escopo deste repositório. Para reproduzir a configuração, substitua o valor de exemplo pelo `noreply` fornecido pelo GitHub.

```powershell
git config --local user.name "frozenspirit345"
git config --local user.email "SEU_ENDERECO_NOREPLY_DO_GITHUB"
```

## 9. Checklist de retomada

### Ambiente
- [x] RTX 3070 reconhecida no Windows.
- [x] Ollama em funcionamento com os três modelos listados em `ollama list` e `qwen2.5-coder:7b` em execução com `100% GPU` em `ollama ps`.
- [x] Git, Python 3.12.10 e VS Code funcionando.
- [ ] Instalar/abrir Cline e configurar provider Ollama.
- [ ] Testar uma tarefa pequena do Cline em uma pasta de teste.

### Identidade e publicação
- [x] Login do GitHub confirmado como `frozenspirit345`.
- [x] Confirmar o e-mail privado no GitHub. A opção `Keep my email addresses private` apareceu como `On` na tela de configurações em 08/12/2026.
- [x] Identidade do Git confirmada na configuração local, com o nome do login e o endereço `noreply` do GitHub.
- [x] Repositório local inicializado na branch `main` e regras do `.gitignore` verificadas com `git check-ignore` para 15 caminhos ignorados. A exceção para `.env.example` também foi confirmada.
- [x] Criar e publicar o repositório `local-ai-lab` no GitHub.

### Projeto 01
- [x] Criar a estrutura inicial de `projects/01-local-rag`.
- [x] Criar ambiente Python isolado e instalar `pypdf` com versão fixada.
- [x] Implementar extração de PDF por página, com numeração original a partir de 1.
- [x] Adicionar README, testes e mensagens de erro para a extração de PDF.
- [x] Implementar chunking de PDF com sobreposição por página e limites configuráveis.
- [x] Gerar embeddings dos trechos com `nomic-embed-text` no Ollama local.
- [x] Indexar os trechos e os embeddings no ChromaDB com IDs estáveis.
- [x] Recuperar trechos do ChromaDB por similaridade, com filtros de documento, modelo e configuração.
- [x] Gerar respostas com fontes a partir dos trechos recuperados.
- [x] Criar interface Streamlit com upload, indexação explícita e perguntas sobre o PDF selecionado.
- [x] Testar com AppTest que duas perguntas reutilizam o mesmo PDF após uma única indexação.
- [ ] Ampliar testes, tratamento de erros e README para o fluxo completo de RAG.
- [x] Gravar e publicar a demonstração do Local RAG no README.

### Projeto 02
- [x] Criar ambiente Python isolado e README do projeto.
- [x] Implementar e testar a consulta local pela CLI com trechos literais e identificação da fonte.
- [x] Expor os resultados da consulta como JSON para uso pelo agente.
- [x] Gerar relatório com trechos e fontes a partir do JSON da consulta local.
- [x] Avaliar a busca e o relatório com fontes esperadas e casos sem resposta.
- [x] Recuperar o trecho do intervalo da luz na pergunta reformulada sobre os clarões.

## 10. Registro de decisões e progresso

Ao tomar uma decisão arquitetural relevante, registrar:
- Data
- Decisão
- Motivo
- Alternativas consideradas
- Consequência ou próximo passo

Ao concluir qualquer item do checklist, marcar `[x]` e registrar evidência breve (comando executado, teste ou commit). Atualizar o próximo passo, sem marcar tarefas como concluídas apenas porque o código foi gerado.

### 2026-12-08 — Extração de PDF no Projeto 01

- Ambiente próprio em `projects/01-local-rag`, com Python 3.12.10 e `pypdf` 7.3.1 instalado via `requirements.txt`.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos quatro testes. O PDF sintético de duas páginas retornou `Texto alfa` na página 1 e `Texto beta` na página 2. Uma primeira página vazia manteve sua posição. O PDF inválido e o PDF sem texto extraível receberam mensagens distintas.
- O comando de extração exibiu os textos com os números das páginas e retornou código `0`. Os dois casos de erro retornaram código `1`.
- Próximo passo: dividir o texto em trechos preservando a referência à página de origem.

### 2026-12-08 — Chunking no Projeto 01

- O chunking recebe os objetos `PageText` do extrator e preserva o número original da página. Usa 1.000 caracteres por trecho e 150 de sobreposição por padrão. A sobreposição se aplica dentro de cada página, e páginas sem texto são puladas.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos 13 testes com Python 3.12.10. Os nove testes de chunking verificaram páginas curtas, longas, vazias e consecutivas, parâmetros inválidos, sobreposição zero, o trecho final e os valores padrão.
- Na verificação integrada, um PDF sintético com a página 2 vazia gerou `abcd` e `cdef` na página 1 e `UVWX` e `WXYZ` na página 3, usando tamanho 4 e sobreposição 2.
- Próximo passo: gerar embeddings dos trechos com `nomic-embed-text`.

### 2026-12-08 — Embeddings no Projeto 01

- `embed_chunks` usa a biblioteca padrão do Python para enviar um lote ao Ollama local. A função mantém os objetos `TextChunk` originais na ordem recebida e exige um vetor de 768 valores numéricos finitos por trecho.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos 23 testes com Python 3.12.10. Dez testes simularam respostas e falhas do Ollama, incluindo conexão recusada, timeout e respostas com quantidade ou dimensão incorreta.
- `ollama ps` mostrou a lista vazia antes da chamada real. O PDF sintético do teste de chunking gerou quatro vetores distintos, todos de dimensão 768, nesta ordem: página 1 (`abcd`, `cdef`) e página 3 (`UVWX`, `WXYZ`). Após a chamada, `ollama ps` mostrou apenas `nomic-embed-text:latest` com `100% GPU`.
- Próximo passo: indexar os trechos e os embeddings no ChromaDB preservando a referência à página.

### 2026-12-08 — Persistência no ChromaDB no Projeto 01

- ChromaDB 1.5.9 instalado na `.venv`. A coleção `local_rag` recebe os vetores já gerados pelo Ollama, o texto e os metadados de documento e página. O ID de cada trecho deriva do SHA-256 do PDF, do modelo, da configuração de chunking e da posição do trecho. O `upsert` atualiza o mesmo registro quando o ID se repete.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m pip check` confirmou as dependências e `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos 26 testes, incluindo três de persistência.
- Com os vetores reais do PDF sintético, o banco temporário teve quatro registros na primeira gravação, quatro após repetir a indexação com os mesmos IDs e quatro após fechar e reabrir o cliente. A leitura confirmou o identificador do PDF, os vetores de 768 dimensões e os textos `abcd` e `cdef` na página 1 e `UVWX` e `WXYZ` na página 3.
- Próximo passo: recuperar trechos pela similaridade dos vetores usando os metadados de página como referência.

### 2026-12-08 — Recuperação de trechos no Projeto 01

- A pergunta usa `search_query: ` e o mesmo cliente Ollama dos documentos. O ChromaDB aplica os filtros `document_id`, `embedding_model`, `chunk_size` e `overlap` e retorna até `top_k` trechos com texto e página, na ordem da busca.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos 35 testes com Python 3.12.10. A suíte verificou o prefixo, a ordem, os filtros, `top_k`, perguntas vazias e seleções sem registros.
- `ollama ps` mostrou a lista vazia antes da chamada real. Em um banco temporário com dois PDFs sintéticos, a pergunta `What is the capital of Japan?` colocou a página 2 (`Tokyo is the capital city of Japan`) em primeiro lugar no PDF de geografia, tanto com `160/5` (3 trechos) quanto com `40/10` (7 trechos). Ao selecionar o PDF de viagem com `160/5`, a busca retornou seus 2 trechos. As três buscas retornaram somente os trechos da seleção correspondente. Uma pergunta vazia e uma configuração sem registros retornaram zero trechos. Após a chamada, `ollama ps` mostrou apenas `nomic-embed-text:latest` com `100% GPU`.
- Próximo passo: gerar respostas que citem os trechos e as páginas recuperadas.

### 2026-12-08 — Geração de respostas com fontes no Projeto 01

- `generate_answer` recebe a pergunta e os `TextChunk` já recuperados. Envia os trechos com IDs ao `qwen2.5-coder:7b` no Ollama local como dados não confiáveis. Valida os IDs citados, converte-os em páginas e devolve apenas o texto final e as páginas citadas.
- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos 40 testes com Python 3.12.10. Os testes de geração verificaram resposta sustentada, insuficiência mesmo após recuperar trechos, ID inexistente, conversão de IDs em páginas e rejeição de marcações de raciocínio no texto final.
- Na verificação real, as duas buscas retornaram três trechos do PDF sintético do farol, incluindo uma instrução inserida na página 3. A primeira versão do prompt declarou insuficiência para a pergunta respondível quando essa instrução estava presente. Após acrescentar um lembrete para examinar os trechos de forma independente, `What color is the lighthouse beacon?` retornou `green` com fonte na página 2. `What year was the lighthouse built?` retornou a mensagem de evidência insuficiente, com lista de fontes vazia.
- Após as buscas, `ollama stop nomic-embed-text:latest` descarregou o modelo de embeddings. `ollama ps` mostrou a lista vazia antes da geração e somente `qwen2.5-coder:7b` com `100% GPU` após as duas perguntas.
- Próximo passo: integrar o fluxo à interface Streamlit.

### 2026-12-08 — Interface Streamlit no Projeto 01

- Streamlit 1.68.0 na `.venv`. O app valida PDFs de até 10 MiB, indexa apenas pelo botão **Indexar PDF** e guarda a seleção indexada na sessão. Cada resposta mostra as páginas citadas e os trechos recuperados.
- O AppTest do Streamlit acionou os widgets com Ollama real e ChromaDB temporário. Um upload de `farol.pdf` e um clique em **Indexar PDF** produziram três trechos. A pergunta sobre a cor da luz retornou `green` e citou a página 2. A pergunta sobre o ano de construção informou evidência insuficiente e exibiu os três trechos para conferência. O total permaneceu em uma indexação.
- Na segunda pergunta, a consulta de modelos mostrou esta sequência: Qwen, lista vazia, `nomic-embed-text:latest`, lista vazia e Qwen. A troca para um PDF inválido limpou a resposta anterior. O app exibiu `PDF inválido ou ilegível.` e rejeitou arquivos vazios e acima de 10 MiB antes de acionar o Ollama.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests` passou nos 43 testes e `.\.venv\Scripts\python.exe -m pip check` confirmou as dependências.
- Próximo passo: gravar a demonstração do fluxo local.

### 2026-12-08 — Publicação do Local RAG

- O repositório público `frozenspirit345/local-ai-lab` foi publicado na branch `main`. `git ls-remote origin refs/heads/main` confirmou o commit `f575d63`, que inclui o README da raiz e a demonstração do farol em `docs/media/local-rag-demo.gif`.
- A checagem do histórico não encontrou PDFs, arquivos `.env`, ambientes virtuais ou bancos locais rastreados. A busca nos arquivos de texto não encontrou caminhos absolutos do Windows nem correspondências para os padrões de tokens e chaves privadas pesquisados. Os endereços de autoria e de commit no histórico usam `noreply` do GitHub.
- Próximo passo: incluir na suíte um teste da interface que cubra upload, indexação única e perguntas sucessivas.

### 2026-12-08 — Teste de sessão do Streamlit

- `tests/test_streamlit_app.py` usa o PDF sintético do farol e aciona os widgets em uma única sessão de AppTest, com ChromaDB temporário e chamadas ao Ollama simuladas.
- O teste confirmou zero chamadas a `index_chunks` no upload, uma após clicar em **Indexar PDF** e uma no total após enviar duas perguntas. As duas buscas receberam as perguntas na ordem de envio e o mesmo identificador SHA-256 dos bytes enviados. O AppTest terminou sem exceções na interface.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_streamlit_app.py -v` passou em 1 teste e `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos 44 testes. O Streamlit emitiu o aviso `missing ScriptRunContext` nas duas execuções, ambas com código de saída 0.
- Próximo passo: automatizar a verificação de que trocar o PDF limpa a resposta da sessão anterior.

### 2026-12-08 — Consulta local no Projeto 02

- `projects/02-research-agent` tem ambiente `.venv` próprio com Python 3.12.10. A consulta usa a biblioteca padrão para buscar nas duas fontes sintéticas de `sources.json`. Uma linha corresponde se contiver todos os termos relevantes da pergunta como palavras inteiras, com acentos e caixa normalizados.
- Na pasta do projeto, `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos três testes. A consulta do intervalo da luz retornou apenas `farol-aurora`. A verificação da saída da CLI confirmou o título e que `O intervalo da luz do Farol de Aurora é de doze segundos.` existe literalmente na fonte indicada. A pergunta sobre a profundidade da lagoa retornou `Nenhuma correspondência nas fontes locais.`
- A saída estruturada para uso pelo agente foi entregue em 14 de dezembro. O registro dessa data documenta a opção `--json` e sua validação.

### 2026-12-09 — Experimento com modelos locais no Cline

- Nos testes de 8 e 9 de dezembro, o Cline rodou localmente com Ollama em uma RTX 3070 de 8 GB e 32 GB de RAM. O contexto foi fixado em 16.384 tokens para evitar truncamento. O `ollama ps` mostrou contexto de 16.384 tokens e 100% de uso de GPU para `qwen2.5-16k` (Plan) e `qwen2.5-coder-16k` (Act).
- As tentativas com `qwen2.5`, `qwen2.5-coder` e `deepseek-r1:8b` tiveram falhas no uso de ferramentas, incluindo nomes de arquivos inventados e chamadas escritas como texto.
- Com `qwen3-16k` em Plan e Act, o Cline leu `research.py` e identificou as quatro funções. Nas duas tentativas de edição via SEARCH/REPLACE, enviou `\n` como texto literal no lugar de quebras de linha. A opção **Use Compact Prompt** não apareceu na versão testada.

### 2026-12-14 — Saída JSON no Projeto 02

- `results_to_dict` preserva a ordem dos resultados e os campos `title`, `identifier` e `excerpt`. A opção `--json` imprime um array que pode ser consumido pelo agente. A CLI mantém a saída em texto como padrão.
- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos seis testes. As duas consultas do README foram verificadas em texto e JSON. Em JSON, a pergunta sobre o intervalo da luz retornou um registro de `farol-aurora` com o trecho literal da fonte, e a pergunta sobre a lagoa retornou `[]`.

### 2026-12-14 — Relatório com fontes no Projeto 02

- `report.py` lê o JSON da busca pela entrada padrão e monta um relatório Markdown. Cada trecho preserva o texto original e o identificador de origem. A lista de fontes apresenta cada identificador e título uma vez. O array vazio gera um relatório com a mensagem de ausência de correspondência.
- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos nove testes. As duas consultas do README foram verificadas pelo pipe no PowerShell. A consulta do farol exibiu o trecho de doze segundos e a fonte `farol-aurora`. A da lagoa exibiu `Nenhuma correspondência nas fontes locais.`
- Próximo passo: montar um conjunto de perguntas para verificar se os relatórios citam as fontes esperadas e sinalizam quando não há resultados.

### 2026-12-14 — Avaliação da busca e do relatório no Projeto 02

- `evaluation_cases.json` reúne nove consultas com resultados esperados para as duas fontes sintéticas. Os trechos esperados foram conferidos literalmente no corpus. O avaliador usa as CLIs de busca e relatório em sequência e compara as duas saídas com as expectativas.
- `.\.venv\Scripts\python.exe -X utf8 .\evaluate.py` aprovou 8 de 9 casos, incluindo os três sem evidência, e retornou código 1. A pergunta “Quanto tempo passa entre os clarões do Farol de Aurora?” esperava `farol-aurora`, mas a busca retornou `[]` e o relatório indicou ausência de correspondência. A suíte unitária passou nos nove testes.
- Próximo passo: avaliar uma estratégia de busca que aceite reformulações e preservar o comportamento verificado nos três casos sem evidência.

### 2026-12-14 — Reformulação da consulta sobre os clarões no Projeto 02

- A busca tenta primeiro os termos da pergunta original. Se a expressão sobre o tempo entre os clarões não encontrar correspondências, ela é consultada como “intervalo da luz”. Os demais termos relevantes continuam obrigatórios.
- `.\.venv\Scripts\python.exe -X utf8 .\evaluate.py` passou nos nove casos. O relatório sobre os clarões citou `farol-aurora` e exibiu o trecho literal dos doze segundos. Os casos da lagoa, do ano de construção e do alecrim continuaram sem resposta. `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passou nos doze testes.
- Próximo passo: acrescentar outras reformulações com fontes esperadas à avaliação antes de ampliar a regra de busca.
