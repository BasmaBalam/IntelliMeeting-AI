import streamlit as st
import requests

BASE_URL = "http://localhost:5000/api/v1/data"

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

st.markdown("<h1 style='text-align: center;'>🎯 IntelliMeeting AI Assistant</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align: center;'>Manage meetings using AI.</h4>", unsafe_allow_html=True)

# =========================
# 1. Meeting Input
# =========================
st.sidebar.header("Meeting Setup")

meeting_id = st.sidebar.text_input("Meeting ID")
meeting_title = st.sidebar.text_input("Meeting Title")
meeting_description = st.sidebar.text_input("Description")

# =========================
# 2. Upload Meeting file
# =========================
st.header("📤 Upload Meeting File")
uploaded_file = st.file_uploader(label="Upload file (audio / text / pdf)")

if st.button("Upload"):

    if not meeting_id:
        st.warning("⚠️ Please enter Meeting ID first.")

    if not uploaded_file:
        st.warning("⚠️ Please choose a file.")
    else:
        try:
            files = {
                "file": (uploaded_file.name,uploaded_file, uploaded_file.type)
            }

            data = {
                "meeting_title": meeting_title,
                "meeting_description": meeting_description,
            }

            result = requests.post(
                f"{BASE_URL}/upload/{meeting_id}",
                files=files, 
                data=data
            )

            if result.status_code == 200:
                response = result.json()
                st.session_state["meeting_db_id"] = response["meeting_id"]
                st.success("✅ File uploaded successfully")
            else:
                st.error("❌ Upload failed")

        except Exception as e:
            st.error(f"❌ Error: {e}")

# =========================
# 3. Process Meeting
# =========================   

st.header("⚙️ Process Meeting")

chunk_size = st.number_input("Chunk Size", value=500)
overlap_size = st.number_input("Overlap", value=50)

if st.button("Process Meeting"):
    

    if not meeting_id:
        st.warning("⚠️ Please enter Meeting ID first.")

    else:
        try:
            # Step 1 Process Chunks
            payload  = {
                "chunk_size" : chunk_size,
                "overlap_size" : overlap_size,
                "do_reset" : 0 
            }
            
            result = requests.post(
                f"{BASE_URL}/process/{meeting_id}",
                json=payload
            )


            if result.status_code == 200:
                    st.success("✅ Meeting processed successfully")

            else:
                st.error("❌ Processing failed")

            # Step 2 Push to Vector DB
            payload = {
                "do_reset": 0
            }

            result = requests.post(
                f"{BASE_URL}/index/push/{st.session_state['meeting_db_id']}",
                json=payload
            )

            if result.status_code == 200:
                st.success("✅ Indexed to Vector DB successfully")

            else:
                st.error("❌ Indexing failed")

        except Exception as e:
            st.error(f"❌ Error: {e}")