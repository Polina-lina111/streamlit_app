# #python -m streamlit run app.py
#
#
# import streamlit as st
#
# st.title("Hello World")
#
# st.header("Subtitle")
#
# st.write("Theis is a regular text")
#
#
# name = st.text_input("Enter your name: ")
#
# description = st.text_input("Enter your description:")
#
# number = st.number_input("Enter your number:")
#
# st.write(name)
#
# left, right = st.columns(2)
#
# with left:
#     clicked = st.button("Calculate")
#
#     if clicked:
#         st.write("Calculating...")
#
# with right:
#     st.metric("RMSE", 29.7)
#
# model = st.selectbox("Select model:", ["gpt-5.6", "claude opus 4.8"])
#
# st.metric("RMSE", 29.7)
#
# clicked = st.button("Calculate")
#
# if clicked:
#     st.write("Calculating...")
#
# uploaded_file = st.file_uploader("Upload CSV file", type="csv")
# if uploaded_file is not None:
#     df = pd.read_csv(uploaded_file)
#
#     # st.write(df)
#     st.dataframe(df)
#
#     st.write(df.describe())
#
#     numeric_columns = df.select_dtypes(include="number")
#
#     if len(numeric_columns) > 0:
#         selected_column = st.selectbox("Choose a column:", numeric_columns)
#     else:
#         st.write("No numeric columns found.")
# else:
#     st.error("Please upload a CSV file")
#     st.line_chart()


import os
import requests
import streamlit as st
from openrouter import ask_openrouter

def get_api_key():
    try:
        return st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        return os.getenv("OPENROUTER_API_KEY") or ""


st.title("OpenRouter AI чатбот")
st.write("Простий чатбот з Streamlit та OpenRouter REST API ")

with st.sidebar:
    st.header("Параметрия")
    model = st.selectbox("Модель", ["tencent/hy3:free"])
    temperature = st.slider("Тумпература", 0.0, 1.5, 0.7, 0.1)

    system_prompt = st.text_area(
        "Системний промпт",
        value="Ти навчальний АІ асистент для студентів. Відповідай українською, коротко і структуровано."
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_message = st.chat_input("Напишіть повідомлення")

if user_message:
    st.session_state.messages.append({"role": "user", "content": user_message})

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        try:
            api_messages = [{"role": "system", "content": system_prompt}]
            api_messages.extend(st.session_state.messages)
            with st.spinner("..."):
                answer = ask_openrouter(get_api_key(), api_messages, model, temperature)
        except requests.HTTPError as error:
            st.error(f"HTTP-помилка OpenRouter API: {error}")
            st.stop()
        except Exception as error:
            st.error(f"Помилка OpenRouter API: {error}")
            st.stop()

        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})





