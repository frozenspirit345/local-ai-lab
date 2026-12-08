# Local AI Lab

Projetos para experimentar IA local. O primeiro é o **Local RAG**, um app para fazer perguntas sobre PDFs e conferir as páginas que sustentam cada resposta. O processamento roda no seu computador com Streamlit, Ollama e ChromaDB.

## Demonstração

![Demonstração do Local RAG com o PDF sintético do farol](docs/media/local-rag-demo.gif)

No vídeo, um único upload serve para duas perguntas. O app responde que a luz do farol é verde e cita a página 2. Quando a pergunta é sobre o ano de construção, ele informa que os trechos recuperados não contêm evidência suficiente.

## Como experimentar

O projeto usa Python 3.12 e os modelos `nomic-embed-text` e `qwen2.5-coder:7b` no Ollama. O guia inclui os comandos de instalação e execução no PowerShell. [Guia do Local RAG](projects/01-local-rag/README.md)

O fluxo passa pela extração de texto por página, divisão em trechos, embeddings, indexação no ChromaDB, busca por similaridade e geração com citações. [Blueprint do laboratório](BLUEPRINT-v2.md)
