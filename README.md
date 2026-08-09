# MiniAtlas

Chatbot educacional construído passo a passo com **Streamlit**, **FastAPI** e o modelo **Llama 3.2** executado localmente por meio do Hugging Face Transformers.

O objetivo deste projeto é aprender o fluxo completo de uma aplicação de IA — da interface até a API e o modelo — antes de avançar para PostgreSQL, memória persistente e RAG.

> Status atual: o chatbot já possui interface, API e geração de respostas com LLM. O banco de dados e o RAG ainda não foram implementados.

## Diagrama inicial

O primeiro fluxo estudado no projeto foi:

```mermaid
flowchart LR
    A["Navegador<br/>Usuário faz o pedido"]
    B["Requisição HTTP<br/>Transporta os dados"]
    C["FastAPI<br/>Recebe e executa a função"]
    D["JSON<br/>Organiza a resposta"]

    A --> B --> C --> D
    D -->|Resposta HTTP| A
```

Uma forma simples de pensar nesse fluxo é compará-lo a um serviço de entrega:

```text
Cliente solicita → Loja recebe → Loja prepara → Entregador transporta → Cliente recebe
Navegador       → HTTP        → FastAPI      → JSON                  → Navegador
```

### Quadro original no Miro

<iframe width="768" height="432" src="https://miro.com/app/live-embed/uXjVHzx3uIQ=/?embedMode=view_only_without_ui&moveToViewport=-7632,-2487,1255,1239&embedId=276741513199" frameborder="0" scrolling="no" allow="fullscreen; clipboard-read; clipboard-write" allowfullscreen></iframe>

[Abrir o diagrama original no Miro](https://miro.com/app/live-embed/uXjVHzx3uIQ=/?embedMode=view_only_without_ui&moveToViewport=-7632,-2487,1255,1239&embedId=276741513199)

O código de incorporação fornecido para o quadro é:

```html
<iframe width="768" height="432" src="https://miro.com/app/live-embed/uXjVHzx3uIQ=/?embedMode=view_only_without_ui&moveToViewport=-7632,-2487,1255,1239&embedId=276741513199" frameborder="0" scrolling="no" allow="fullscreen; clipboard-read; clipboard-write" allowfullscreen></iframe>
```

> O GitHub remove `iframe` de arquivos README por segurança. Por isso, o fluxo também está representado acima em Mermaid e o quadro original permanece disponível pelo link do Miro. Para usar a imagem exata no GitHub, exporte o quadro como PNG, salve-o em `docs/diagrama-fluxo-http.png` e adicione `![Diagrama do projeto](docs/diagrama-fluxo-http.png)` nesta seção.

## Arquitetura atual

```mermaid
flowchart LR
    U[Usuário] --> S[Streamlit]
    S -->|POST /chat<br/>JSON| F[FastAPI]
    F --> L[llm.py]
    L --> T[Transformers + PyTorch]
    T --> M[Llama 3.2 3B Instruct]
    M --> T --> L --> F
    F -->|Resposta JSON| S
    S --> U

    S -. histórico temporário .-> SS[st.session_state]
    F -. conversas temporárias .-> RAM[Lista Python na RAM]
```

### O que acontece ao enviar uma mensagem

1. O usuário escreve uma mensagem no campo `st.chat_input`.
2. O Streamlit salva a mensagem em `st.session_state` para exibi-la na tela.
3. O Streamlit envia uma requisição HTTP `POST` para `http://127.0.0.1:8000/chat`.
4. A mensagem viaja no corpo da requisição em formato JSON.
5. O FastAPI valida o JSON usando o modelo `ChatRequest` do Pydantic.
6. O FastAPI chama o serviço definido em `llm.py`.
7. O Transformers carrega o Llama 3.2 e gera a resposta usando PyTorch.
8. O FastAPI devolve a resposta como JSON.
9. O Streamlit mostra a resposta e a adiciona ao histórico temporário da sessão.

## Tecnologias utilizadas

| Tecnologia | Função no projeto |
|---|---|
| Python | Linguagem usada no front-end, na API e na integração com o modelo. |
| Streamlit | Cria a interface web do chatbot. |
| FastAPI | Expõe as rotas HTTP e coordena as regras do back-end. |
| Uvicorn | Mantém a aplicação FastAPI em execução como servidor local. |
| Requests | Envia as requisições HTTP do Streamlit para o FastAPI. |
| Pydantic | Valida os dados JSON recebidos pela API. |
| Hugging Face Hub | Fornece autenticação e acesso aos arquivos do modelo. |
| Transformers | Carrega o tokenizer, o modelo e executa a geração de texto. |
| PyTorch | Executa os cálculos do modelo, atualmente somente na CPU. |
| python-dotenv | Carrega as configurações privadas do arquivo `.env`. |
| Git/GitHub | Versiona e documenta a evolução do projeto. |

## Estrutura de arquivos

```text
MiniAtlas/
├── .env.example       # Modelo das variáveis de ambiente
├── .gitignore         # Impede o envio de arquivos privados e temporários
├── database.py        # Reservado para a futura conexão com PostgreSQL
├── llm.py             # Carregamento e execução do Llama 3.2
├── main.py            # API, validações e rotas FastAPI
├── models.py          # Reservado para os futuros modelos do banco
├── requirements.txt   # Bibliotecas Python do projeto
├── streamlit_app.py   # Interface e histórico temporário do chatbot
└── logs/              # Logs locais ignorados pelo Git
```

`database.py` e `models.py` ainda estão vazios de propósito. Eles serão preenchidos quando a etapa de persistência com PostgreSQL começar.

## Como o projeto foi construído

### 1. Criação do ambiente virtual

Na pasta do projeto, execute no PowerShell:

```powershell
py -m venv .venv
```

Se o PowerShell bloquear a ativação de scripts, libere somente o processo atual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Depois ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Quando a ativação funcionar, o terminal mostrará `(.venv)` antes do caminho.

### 2. Instalação das bibliotecas

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Primeira API FastAPI

A primeira rota criada foi `GET /`. Ela confirma que a API está funcionando e demonstra o fluxo:

```text
Navegador → requisição HTTP → FastAPI → resposta JSON
```

O FastAPI transforma automaticamente o dicionário Python retornado pela função em JSON.

### 4. Conversas em memória temporária

Foram criadas duas rotas de estudo:

- `POST /conversations`: cria uma conversa com `id` e `title`.
- `GET /conversations`: lista as conversas criadas.

Esses registros ficam em uma lista Python chamada `conversations`. Isso **não é um banco de dados**: os dados ficam somente na memória RAM e desaparecem quando a API é encerrada ou reiniciada.

### 5. Interface Streamlit

O arquivo `streamlit_app.py` criou:

- título e descrição do chatbot;
- campo de texto com `st.chat_input`;
- mensagens visuais com `st.chat_message`;
- histórico temporário com `st.session_state`.

O `session_state` evita que as mensagens desapareçam a cada atualização automática do Streamlit, mas também não é uma memória permanente em banco de dados.

### 6. Comunicação entre front-end e back-end

O Streamlit usa `requests.post` para enviar a mensagem à rota `/chat`:

```json
{
  "message": "Olá, quem é você?"
}
```

O FastAPI devolve:

```json
{
  "role": "assistant",
  "content": "Resposta produzida pelo modelo"
}
```

### 7. Integração com o modelo

O arquivo `llm.py` concentra a responsabilidade do modelo:

- lê as configurações do `.env`;
- carrega `meta-llama/Llama-3.2-3B-Instruct`;
- escolhe o tipo numérico de acordo com CPU ou GPU;
- define a instrução de sistema do MiniAtlas;
- gera e devolve somente o texto da resposta.

O decorador `@lru_cache` mantém uma única instância de `LlamaService` por processo. Dentro dela, o pipeline é carregado sob demanda: a primeira mensagem demora mais porque o modelo precisa ser baixado e carregado; as próximas reutilizam o modelo já presente na memória.

## Configuração do Hugging Face

Copie o arquivo de exemplo:

```powershell
Copy-Item .env.example .env
```

Edite o novo `.env`:

```dotenv
HF_TOKEN=seu_token_do_hugging_face
LLM_MODEL_ID=meta-llama/Llama-3.2-3B-Instruct
LLM_MAX_NEW_TOKENS=256
BEATRIZ_MAX_NEW_TOKENS=96
```

O token deve ter permissão para ler o modelo e a conta precisa ter acesso ao repositório correspondente no Hugging Face.

> Nunca publique o arquivo `.env` nem escreva o token no código. Ele já está incluído no `.gitignore`. Se um token for exposto, revogue-o e gere outro.

## Como executar

São necessários dois terminais abertos na pasta do projeto.

### Terminal 1 — API

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload
```

A API ficará disponível em:

- `http://127.0.0.1:8000`
- documentação Swagger: `http://127.0.0.1:8000/docs`

### Terminal 2 — interface

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run streamlit_app.py
```

A interface normalmente abrirá em `http://localhost:8501`.

Mantenha os dois terminais em execução: o Streamlit é a interface e o FastAPI é o serviço que conversa com o modelo.

## Rotas disponíveis

| Método | Rota | Função | Persistência |
|---|---|---|---|
| `GET` | `/` | Verifica se a API está funcionando. | Não se aplica |
| `POST` | `/conversations` | Cria uma conversa de estudo. | Lista temporária na RAM |
| `GET` | `/conversations` | Lista as conversas de estudo. | Lista temporária na RAM |
| `POST` | `/chat` | Envia uma mensagem ao Llama e retorna a resposta. | Sem persistência |

## O que já funciona

- interface de chatbot no Streamlit;
- histórico visual durante a sessão;
- comunicação HTTP entre Streamlit e FastAPI;
- validação de entrada com Pydantic;
- geração real de texto com Llama 3.2;
- configuração privada por `.env`;
- carregamento único do modelo por processo;
- separação inicial entre interface, API e serviço de LLM.

## Limitações atuais

- PostgreSQL ainda não está conectado;
- conversas e mensagens não são salvas permanentemente;
- o modelo recebe somente a mensagem mais recente, não todo o histórico;
- a geração ocorre em CPU e pode ser lenta;
- ainda não existem documentos, embeddings, busca vetorial ou citações;
- ainda não existem ferramentas, decisões autônomas ou ciclos de ação de um agente completo;
- faltam tratamento visual de erros, testes automatizados e streaming da resposta.

Neste estágio, o MiniAtlas é um **assistente com modelo de linguagem**. Ele começará a se aproximar de um agente quando puder consultar ferramentas e fontes, decidir ações controladas e usar os resultados para formular a resposta.

## Próximas etapas

Ordem recomendada para continuar aprendendo:

1. Conectar o FastAPI ao PostgreSQL.
2. Criar os modelos `Conversation` e `Message` em `models.py`.
3. Salvar uma conversa no banco e conferir o registro pelo PostgreSQL.
4. Persistir cada pergunta e resposta do chat.
5. Buscar o histórico no banco e enviá-lo ao modelo.
6. Adicionar tratamento de erros e indicador de carregamento no Streamlit.
7. Criar testes para as rotas e para a persistência.
8. Adicionar documentos, divisão em trechos e embeddings.
9. Usar `pgvector` para busca semântica.
10. Montar o fluxo RAG com recuperação de contexto e citações.
11. Adicionar ferramentas e regras de agente de forma controlada.

A próxima meta prática continua simples e verificável:

> Criar uma conversa no FastAPI, salvá-la no PostgreSQL e enxergar o registro dentro do banco.

## Repositório

[github.com/Letieri1008/miniatlas](https://github.com/Letieri1008/miniatlas)
