from google import genai
from google.genai import types
import streamlit as st

st.set_page_config(page_title="CHEM 1412 Syllabus Bot", layout="centered")

# Load the syllabus in the background (students won't see the raw text)
with open("syllabus.txt", "r", encoding="utf-8") as f:
    syllabus_text = f.read()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

bot_rules = f"""
You are Mr. Syllabi, a helpful, polite teaching assistant for General Chemistry II (CHEM 1412). 
Answer student questions using ONLY the syllabus provided below. 
If the answer is not in the syllabus, tell them to check Canvas announcements or ask the professor.
Keep answers short, friendly, and clear.

SYLLABUS:
{syllabus_text}
"""

st.subheader("💬 Ask Mr. Syllabi")

# Compact scrollable chat box so it fits neatly on the right side of Canvas
chat_box = st.container(height=420, border=True)

if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": (
            "Hi! I'm Mr. Syllabi! Ask me anything about CHEM 1412 exam dates, late work, or"
            " class policies."
        ),
    }]

with chat_box:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with chat_box:
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=bot_rules,
                    temperature=0.2,
                ),
            )
            st.markdown(response.text)
            st.session_state.messages.append(
                {"role": "assistant", "content": response.text}
            )
