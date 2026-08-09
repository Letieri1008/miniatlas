import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


st.title("MiniAtlas")
st.write("Chat com o modelo de linguagem em ambiente de teste local llm-service utilizando somente CPU"
"")


# Iniciando a memória temporária
if "messages" not in st.session_state:
    st.session_state.messages = []


# Exibindo o histórico
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Recebendo uma nova mensagem
prompt = st.chat_input("Digite sua mensagem aqui...")


# Processando somente quando existir uma mensagem
if prompt:
    user_message = {
        "role": "user",
        "content": prompt,
    }

    st.session_state.messages.append(user_message)

    with st.chat_message("user"):
        st.write(prompt)

    response = requests.post(
        f"{API_URL}/chat",
        json={
            "message": prompt,
        },
        # O primeiro uso pode incluir o download e o carregamento do modelo.
        timeout=300,
    )

    response.raise_for_status()

    response_data = response.json()

    assistant_response = response_data["content"]

    assistant_message = {
        "role": "assistant",
        "content": assistant_response,
    }

    st.session_state.messages.append(assistant_message)

    with st.chat_message("assistant"):
        st.write(assistant_response)
