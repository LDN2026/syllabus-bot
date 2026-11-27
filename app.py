from google import genai
from google.genai import types
import streamlit as st

st.title("📚 Course Syllabus Helper Bot")
st.caption(
    "Ask me anything about exam dates, late work, or grading policies!"
)

# 1. Load the syllabus
with open("syllabus.txt", "r", encoding="utf-8") as f:
    syllabus_text = f.read()

# 2. Connect to Gemini using Streamlit's hidden Secrets
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

bot_rules = f"""
You are a helpful, polite teaching assistant for this class. 
Answer student questions using ONLY the syllabus provided below. 
If the answer is not in the syllabus, tell them to check Canvas announcements or ask the professor.
Keep answers short, friendly, and clear.

SYLLABUS:
{syllabus_text}
"""

# 3. Keep track of chat messages on screen
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 4. Handle new student questions
if prompt := st.chat_input("Ask a question about the syllabus..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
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
