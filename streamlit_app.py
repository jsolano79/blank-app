import streamlit as st
from google import genai

st.set_page_config(page_title="Chatbot con Gemini", page_icon="🤖")

st.title("🤖 Chatbot con Gemini")
st.caption("Conectado a Google AI Studio")

# Leer la API key desde los secretos de Streamlit.
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except (FileNotFoundError, KeyError):
    st.error("Configura GEMINI_API_KEY en .streamlit/secrets.toml")
    st.stop()

client = genai.Client(api_key=api_key)

# Inicializar el historial visual y el identificador de conversación.
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "¡Hola! ¿En qué puedo ayudarte?"}
    ]

if "previous_interaction_id" not in st.session_state:
    st.session_state.previous_interaction_id = None

# Reiniciar tanto la interfaz como el contexto enviado a Gemini.
if st.sidebar.button("🗑️ Nueva conversación"):
    st.session_state.messages = [
        {"role": "assistant", "content": "¡Hola! ¿En qué puedo ayudarte?"}
    ]
    st.session_state.previous_interaction_id = None
    st.rerun()

# Mostrar los mensajes guardados.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Recibir el mensaje del usuario.
if prompt := st.chat_input("Escribe tu mensaje..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Gemini está respondiendo..."):
                # Cada interacción se enlaza con la anterior.
                params = {
                    "model": "gemini-4-hydrogen",
                    "input": prompt,
                }

                if st.session_state.previous_interaction_id:
                    params["previous_interaction_id"] = (
                        st.session_state.previous_interaction_id
                    )

                interaction = client.interactions.create(**params)
                response = interaction.output_text

                if not response or not response.strip():
                    raise ValueError("El modelo no devolvió una respuesta de texto.")

            st.markdown(response)

            # Guardar el turno únicamente si la respuesta fue exitosa.
            st.session_state.messages.extend([
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": response},
            ])
            st.session_state.previous_interaction_id = interaction.id

        except Exception:
            st.error(
                "No se pudo obtener una respuesta. "
                "Revisa tu API key, la conexión y la cuota de tu proyecto. "
                "Puedes volver a enviar el mensaje."
            )