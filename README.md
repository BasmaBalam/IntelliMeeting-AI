![Logo](src/assets/figures/logo.png)

# 🎯 IntelliMeeting AI  
### Smart Meeting Intelligence Platform

## 📌 Project Overview

**IntelliMeeting AI** is an end-to-end AI-powered meeting intelligence system designed to transform raw meetings into structured business insights using **LLMs + RAG + Vector Search + NLP Pipelines**.

It enables teams to upload meeting files (PDF, transcripts, audio), process them, and interact with meetings through natural language.

The platform answers critical business questions such as:

- What happened in the meeting?
- What decisions were made?
- What tasks were assigned?
- Who is responsible for each action item?
- What deadlines were mentioned?
- Ask any question about the meeting using AI.

## 🎯 Target Users

- Product Managers  
- Engineering Teams  
- Startups  
- HR Teams  
- Operations Teams  
- Project Managers  
- Remote Teams  
- Executives  

## 🧠 Core AI Capabilities

✅ Meeting Summarization  
✅ Action Item Extraction  
✅ Decision Tracking  
✅ Question Answering over Meetings  
✅ Semantic Search  
✅ Multi-file Meeting Memory  
✅ Arabic + English Support  
✅ Upload Audio / PDF / Text Files / Images
✅ Vector Database Retrieval  
✅ Real-time Chat Interface  

## 🔥 Why IntelliMeeting?

Meetings often generate:

- Hidden decisions  
- Forgotten tasks  
- Unclear responsibilities  
- Lost documents  
- Wasted time reviewing notes  

**IntelliMeeting solves this by converting meetings into searchable intelligence.**

## ⚙️ System Workflow

![System Workflow](src/assets/figures/systemWorkflow.png)

## ✨ Key Features

![Key Features](src/assets/figures/keyFeatures.png)

## 🛠️ Tech Stack

### 🚀 Backend & API
- **FastAPI** – High-performance REST API framework  
- **Uvicorn** – ASGI server for running FastAPI  
- **Python Multipart** – File upload handling  
- **Pydantic Settings** – Environment & configuration management  
- **Python Dotenv** – `.env` file support  
- **Aiofiles** – Async file operations  

### 🧠 AI / NLP / LLM Layer
- **LangChain** – Document loaders, chunking, pipelines  
- **OpenAI API** – LLM generation & embeddings  
- **Cohere API** – Alternative LLM + multilingual embeddings  
- **Whisper** – Audio transcription (speech-to-text)  
- **EasyOCR** – OCR for extracting text from images  

### 🔍 Retrieval-Augmented Generation (RAG)
- **Qdrant** – Vector database for semantic retrieval  
- **Embedding Models** – Text vectorization for similarity search  
- **Prompt Templates** – Custom RAG prompting system  

### 🗄️ Database & Storage
- **MongoDB** – Metadata storage (meetings, files, chunks)  
- **Motor** – Async MongoDB driver  
- **Pydantic Mongo** – MongoDB model integration  

### 📄 Document Processing
- **PyMuPDF** – PDF parsing & text extraction  
- **Chunking Engine** – Smart text splitting with overlap  

### 🎨 Frontend
- **Streamlit** – Interactive web dashboard for meeting intelligence  

### 🐳 DevOps & Deployment
- **Docker** – Containerized deployment  
- **Docker Compose** – Multi-service orchestration 

## 📂 Project Structure

```text
IntelliMeeting AI/
│
├── README.md                         # Project documentation
├── docker/                          # Docker environment files
│   ├── .env
│   ├── .env.example
│   ├── .gitignore
│   └── docker-compose.yml
│
└── src/
    │
    ├── main.py                     # FastAPI application entry point
    ├── requirements.txt            # Python dependencies
    ├── .env                        # Main environment variables
    ├── .env.example
    ├── .gitignore
    │
    ├── .streamlit/                # Streamlit configuration
    │   └── config.toml
    │
    ├── assets/                    # Uploaded meeting files / storage
    │
    ├── controllers/              # Business logic layer
    │   ├── BaseController.py
    │   ├── DataController.py
    │   ├── MeetingController.py
    │   ├── NLPController.py
    │   └── ProcessController.py
    │
    ├── helpers/                  # Utilities / helpers
    │   ├── config.py
    │   └── meeting_tasks.py
    │
    ├── models/                   # Database models
    │   ├── AssetModel.py
    │   ├── BaseDataModel.py
    │   ├── ChunkModel.py
    │   ├── MeetingModel.py
    │   │
    │   ├── db_schemes/          # DB schemas
    │   │   ├── asset.py
    │   │   ├── data_chunk.py
    │   │   └── meeting.py
    │   │
    │   └── enums/              # Enumerations
    │       ├── AssetTypeEnum.py
    │       ├── DataBaseEnum.py
    │       ├── ProcessingEnum.py
    │       └── ResponseEnum.py
    │
    ├── routes/                  # API routers
    │   ├── base.py
    │   ├── data.py
    │   ├── nlp.py
    │   │
    │   └── schemes/            # Request schemas
    │       ├── data.py
    │       └── nlp.py
    │
    ├── stores/                  # External providers abstraction layer
    │
    │   ├── llm/                # LLM providers
    │   │   ├── LLMEnums.py
    │   │   ├── LLMInterface.py
    │   │   ├── LLMProviderFactory.py
    │   │   │
    │   │   ├── providers/
    │   │   │   ├── CohereProvider.py
    │   │   │   └── OpenAIProvider.py
    │   │   │
    │   │   └── templates/      # Prompt templates
    │
    │   └── vectordb/           # Vector database providers
    │       ├── VectorDBEnums.py
    │       ├── VectorDBInterface.py
    │       ├── VectorDBProviderFactory.py
    │       │
    │       └── providers/
    │           └── QdrantDBProvider.py
    │
    └── views/                  # Frontend (Streamlit)
        ├── app.py              # Main dashboard
        │
        ├── services/          # API client layer
        │   └── api_client.py
        │
        └── pages/             # Streamlit pages
            ├── summary.py
            ├── action_items.py
            ├── report.py
            └── chat.py
```

## 🚀 API Endpoints

### 🟢 System Info

```http
GET /api/v1/
```

Returns application name and version.

## 📁 Data APIs

### 📤 Upload Meeting File

```http
POST /api/v1/data/upload/{meeting_id}
```

Upload a file and attach it to a meeting.

**Body:**

* file (UploadFile)
* meeting_title (form)
* meeting_description (form)

### ⚙️ Process Meeting Data (Chunking)

```http
POST /api/v1/data/process/{meeting_id}
```

Splits meeting files into chunks for NLP processing.

**Options:**

* chunk_size
* overlap_size
* file_id (optional)
* do_reset (optional)

### 📦 Index to Vector Database

```http
POST /api/v1/data/index/push/{meeting_id}
```

Generates embeddings and stores chunks in Qdrant.

## 🧠 NLP & RAG APIs

### 🔍 Ask Questions (RAG)

```http
POST /api/v1/data/index/answer/{meeting_id}
```

Ask natural language questions about a meeting.

**Response includes:**

* Generated answer
* Full prompt used
* Chat history

### 🔎 Semantic Search

```http
POST /api/v1/data/index/search/{meeting_id}
```

Search meeting content using vector similarity.

### 📊 Vector DB Info

```http
GET /api/v1/data/index/info/{meeting_id}
```

Returns metadata about stored embeddings.

## 🧾 Meeting Intelligence APIs

### 📝 Generate Summary

```http
POST /api/v1/data/meetings/{meeting_id}/summary
```

Creates an AI-generated meeting summary.

### ✅ Extract Action Items

```http
POST /api/v1/data/meetings/{meeting_id}/action-items
```

Extracts tasks and responsibilities from meeting.

### 📄 Generate Report

```http
POST /api/v1/data/meetings/{meeting_id}/report
```

Creates a structured meeting report.


## ⚙️ Setup & Installation

### 1. Clone Project

```bash
git clone https://github.com/BasmaBalam/IntelliMeeting-AI.git
cd IntelliMeeting AI
```
### 2. Install Dependencies

```bash
pip install -r src/requirements.txt
```

### 3. Run with Docker (Recommended)

```bash
cd docker
docker compose up --build
```

### 4. Run Backend Locally

```bash
cd src
python -m uvicorn main:app --reload
```

### 5. Run Streamlit Frontend

```bash
streamlit run src/views/app.py
```
## 👨‍💻 Author

**Basma Balam**

AI Engineer | NLP | LLM Systems | Data Science


## 📜 License

Apache License 2.0

Free to use, modify, and extend with attribution.
