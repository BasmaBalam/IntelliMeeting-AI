import streamlit as st
from services.api_client import ask_question

st.set_page_config(
    page_title="IntelliMeeting",
    page_icon="💼",
    layout="wide",
    menu_items={
    "About": """
        # 🎯 IntelliMeeting AI

        ## Smart Meeting Intelligence Platform

        IntelliMeeting AI is an intelligent meeting assistant designed to transform raw meeting conversations into clear, actionable business insights.

        ### 🚀 Core Features

        ✅ Upload meeting transcripts, notes, or documents  
        ✅ AI-generated meeting summaries  
        ✅ Automatic action item extraction  
        ✅ Professional meeting reports  
        ✅ Ask questions using RAG (Retrieval-Augmented Generation)  
        ✅ Multi-language support  (en, ar)
        ✅ Scalable API-first architecture

        ### 💼 Ideal For

        - Product Teams  
        - Engineering Teams  
        - Startups  
        - Project Managers  
        - HR & Operations  
        - Remote Teams

        ### 🧠 Built With

        - FastAPI  
        - Streamlit  
        - Vector Database  
        - LLM Integration  
        - Embedding Models  
        - MongoDB

        ### 📌 Version

        v1.0.0 MVP

        ### 👨‍💻 Created By

        Basma Balam
        """
        }
)

st.title("💬 Chat With Meeting")

# =========================
# 1. Meeting Input
# =========================
st.sidebar.header("Meeting Setup")
meeting_id = st.sidebar.text_input("Meeting ID")

# Session State for Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show Old Messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat Input
question = st.chat_input("Ask anything about the meeting...")

if question:

    if not meeting_id:
        st.warning("⚠️ Please enter Meeting ID first.")
        st.stop()

    # Show User Message
    st.session_state.messages.append(
        {
            "role" : "user",
            "content" : question
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    # AI Response

    with st.chat_message("assistant"):
        with st.spinner("Thinking ..."):

            result = ask_question(
                meeting_id= meeting_id,
                question= question
            )

            answer = result.get(
                "answer",
                "No response found."
            )

            st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )
