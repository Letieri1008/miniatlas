# criando a primeira api
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from llm import get_llm_service


app = FastAPI()


class Conversation(BaseModel):
    title: str


class ChatRequest(BaseModel):
    message: str

conversations = [] # lista que vai armazenar as conversas

@app.get("/") # decorador que define a rota da api, nesse caso a rota raiz
def home():
    return {"message": "Miniatlas API is running!"} # retorna um dicionário python. O fastapi o converte para json automaticamente

@app.post("/conversations") # decorador que define a rota para criar uma nova conversa
def create_conversation(conversation: Conversation): # função que cria uma nova conversa
    conversation = {
        "id": len(conversations) + 1, # id da conversa
        "title": conversation.title # título da conversa
    }
    conversations.append(conversation)
    return conversation

# criando um rota para lista as conversas guardads na lista python que é a nossa memória temporária

@app.get("/conversations") # decorador que define a rota para listar as conversas
def list_conversations(): # função que lista as conversas
    return conversations # retorna a lista de conversas

@app.post("/chat") # decorador que define a rota para enviar uma mensagem
def chat(request: ChatRequest): # função que envia uma mensagem
    try:
        assistant_response = get_llm_service().generate(request.message)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível gerar a resposta do modelo.",
        ) from error

    return {
        "role": "assistant",
        "content": assistant_response
    }
