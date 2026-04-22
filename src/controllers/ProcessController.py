from .BaseController import BaseController
from .MeetingController import MeetingController
import os 
import whisper
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from models import ProcessingEnum
from langchain_core.documents import Document

class ProcessController(BaseController):
    def __init__(self, meeting_id: str):
        super().__init__()

        self.meeting_id = meeting_id
        meeting_controller = MeetingController()   
        self.meeting_path = meeting_controller.get_meeting_path(meeting_id)

    def get_file_extension(self, file_id: str):
        return os.path.splitext(file_id)[-1]
    
    def get_file_loader(self, file_id: str):

        file_ext = self.get_file_extension(file_id= file_id)
        file_path = os.path.join(
            self.meeting_path,
            file_id
        )

        if not os.path.exists(file_path): 
            return None

        if file_ext == ProcessingEnum.TXT.value:
            return TextLoader(file_path, encoding="utf-8")
        
        if file_ext == ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)
        
        return None
    
    def get_file_type(self, file_id: str):

        ext = self.get_file_extension(file_id)

        if ext in [".txt"]:
            return "text"
        
        elif ext in [".pdf"]:
            return "pdf"
        
        elif ext in [".mp3", ".wav", ".mpeg"]:
            return "audio"
        
        elif ext in [".jpg", ".png", ".jpeg"]:
            return "image"
        
        return None

    def load_file_content_by_type(self, file_id: str):

        file_type = self.get_file_type(file_id)

        if file_type == "text" or file_type == "pdf":
            return self.get_file_content(file_id)

        elif file_type == "audio":
            return self.get_audio_content(file_id)

        elif file_type == "image":
            return self.get_image_content(file_id)

        return None
    
    def get_file_content(self, file_id: str):

        loader = self.get_file_loader(file_id=file_id)
        if loader:
            return loader.load()
        
        return None
    
    def get_audio_content(self, file_id: str):

        file_path = os.path.join(
            self.meeting_path,
            file_id
        )

        whisperModel = whisper.load_model("base")
        result = whisperModel.transcribe(file_path)
          
        return [
            Document(
                page_content=result["text"],
                metadata={"source": file_id}
            )
        ]

    def get_image_content(self, file_id: str):
        import easyocr

        file_path = os.path.join(
            self.meeting_path,
            file_id
        )

        reader = easyocr.Reader(['en'])

        result = reader.readtext(file_path, detail=0)
        text = " ".join(result)

        return [
            Document(
                page_content= text,
                metadata={"source": file_id}
            )
        ]

    def process_file_content(self, file_content: list, file_id: str,
                             chunk_size: int = 100, overlap_size: int= 20):
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap = overlap_size,
            length_function=len,
        ) 
    
        file_content_texts = [
            rec.page_content
            for rec in file_content
        ]

        file_content_metadata = [
            rec.metadata
            for rec in file_content
        ]

        chunks = text_splitter.create_documents(
            file_content_texts,
            metadatas=file_content_metadata
        )

        return chunks
    
    def process_file(self, file_id: str, chunk_size: int, overlap_size: int):

        content = self.load_file_content_by_type(file_id)

        if not content:
            return None
        
        chunks = self.process_file_content(
            file_content = content,
            file_id = file_id,
            chunk_size = chunk_size,
            overlap_size = overlap_size
        )

        return chunks