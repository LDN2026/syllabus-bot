from google import genai
from google.genai import types
import streamlit as st

# Make the app use the full wide screen so the side-by-side panels fit nicely
st.set_page_config(page_title="Course Syllabus & Helper", layout="wide")

# Load the syllabus
with open("syllabus.txt", "r", encoding="utf-8") as f:
    syllabus_text = f.read()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

bot_rules = f"""
You are a helpful, polite teaching assistant for this class. 
Answer student questions using ONLY the syllabus provided below. 
If the answer is not in the syllabus, tell them to check Canvas announcements or ask the professor.
Keep answers short, friendly, and clear.

SYLLABUS:
{syllabus_text}
"""

# Create two side-by-side panels: Left (Syllabus = 2 parts), Right (Chat = 1 part)
left_col, right_col = st.columns([2, 1], gap="large")

# --- LEFT PANEL: THE SYLLABUS ---
with left_col:
    st.subheader("📄 Course Syllabus")
    # Put the syllabus in a neat scrollable box so it doesn't stretch the page forever
    with st.container(height=600, border=True):
        st.markdown(syllabus_text)

# --- RIGHT PANEL: THE AI CHATBOT ---
with right_col:
    st.subheader("💬 Ask the Syllabus Bot")
    chat_box = st.container(height=530, border=True)

    if "messages" not in st.session_state:
        st.session_state.messages = [{
            "role": "assistant",
            "content": (
                "Hi! Ask me anything about exam dates, late work, or class"
                " policies."
            ),
        }]

    # Display chat history inside the scrollable right panel
    with chat_box:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # Chat input pinned right below the right panel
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
