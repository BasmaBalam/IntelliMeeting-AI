import streamlit as st
from services.api_client import generate_report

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

st.title("📄 Meeting Report")

meeting_id = st.text_input("Meeting ID")

if st.button("Generate Report"):

    if not meeting_id:
        st.warning("⚠️ Please enter Meeting ID first.")
    else:
        try:
            result = generate_report(meeting_id)
            st.markdown(result["report"])

        except Exception as e:
            st.error(f"❌ Error: {e}")