import os
import requests
import streamlit as st

from openrouter import ask_openrouter


def get_api_key():
    try:
        return st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        return os.getenv("OPENROUTER_API_KEY") or ""


st.set_page_config(
    page_title="OpenRouter AI чатбот",
    page_icon="🤖",
    layout="wide"
)

st.title("OpenRouter AI чатбот")
st.write("Простий чатбот зі Streamlit та OpenRouter REST API")


# ---------- Sidebar ----------

prompts = {
    "Python tutor":
        "Ти дружній AI-помічник і викладач Python. Твоє головне завдання — допомагати з Python, програмуванням та навчанням."
        "Пояснюй матеріал простою українською мовою. Наводь короткі приклади коду. Якщо користувач ставить питання не про "
        "Python — також допоможи, але якщо питання пов'язане з програмуванням, роби акцент саме на Python.",

    "Code reviewer":
        "Ти AI-помічник для аналізу програмного коду. Перевіряй код, знаходь можливі помилки та пропонуй покращення. "
        "Пояснюй свої рекомендації коротко та зрозуміло. Зазвичай давай 2–4 конкретні поради. Якщо користувач ставить "
        "питання не про код — також відповідай як звичайний AI-помічник.",

    "Study assistant":
        "Ти AI-помічник для навчання. Допомагай пояснювати теми, складати плани навчання, повторення та підготовки до занять. "
        "Відповідай українською мовою, структуровано і зрозуміло. Якщо користувач ставить інші запитання, також допомагай "
        "як універсальний AI-помічник."
}

with st.sidebar:

    st.header("Параметри")

    assistant_mode = st.selectbox(
        "Режим асистента",
        list(prompts.keys())
    )

    system_prompt = prompts[assistant_mode]

    st.text_area(
        "Системний промпт",
        value=system_prompt,
        height=140,
        disabled=True
    )

    model = st.selectbox(
        "Модель",
        [
            "openai/gpt-oss-20b:free",
            "deepseek/deepseek-r1-0528:free",
            "qwen/qwen3-235b-a22b:free"
        ]
    )

    temperature = st.slider(
        "Температура",
        min_value=0.0,
        max_value=1.5,
        value=0.7,
        step=0.1
    )


# ---------- Session ----------

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------- Chat ----------

user_message = st.chat_input("Напишіть повідомлення")

if user_message:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_message
        }
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):

        try:

            api_messages = [
                {
                    "role": "system",
                    "content": system_prompt
                }
            ]

            api_messages.extend(st.session_state.messages)

            with st.spinner("Генерую відповідь..."):

                answer = ask_openrouter(
                    get_api_key(),
                    api_messages,
                    model,
                    temperature
                )

        except requests.HTTPError as error:

            st.error(f"HTTP-помилка OpenRouter API:\n\n{error}")
            st.stop()

        except Exception as error:

            st.error(f"Помилка OpenRouter API:\n\n{error}")
            st.stop()

        st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )


# ---------- Export chat ----------

chat_history = f"""Режим асистента: {assistant_mode}
Модель: {model}

"""

for message in st.session_state.messages:

    role = "Користувач" if message["role"] == "user" else "Асистент"

    chat_history += (
        f"{role}:\n"
        f"{message['content']}\n\n"
    )


st.download_button(
    label="Завантажити історію чату",
    data=chat_history,
    file_name="chat_history.txt",
    mime="text/plain"
)