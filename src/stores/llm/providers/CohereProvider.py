from ..LLMInterface import LLMInterface
from ..LLMEnums import CohereEnums, DocumentTypeEnum
import cohere
import logging

class CohereProvider(LLMInterface):
    def __init__(self, api_key: str, api_url: str = None,
                default_input_max_characters: int = 1000,
                default_generation_max_output_tokens: int = 1000,
                default_generation_temp: float = 0.1):
        
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temp = default_generation_temp

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = cohere.Client(api_key = self.api_key)
        self.enums = CohereEnums

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_mode(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int= None,
                      temp: float = None):
        if not self.client:

            self.logger.error("Cohere client was not set")
            return None
        
        if not self.generation_model_id:
            self.logger.error("Generation model for Cohere was not set")
            return None

        response = self.client.chat(
            model = self.generation_model_id,
            chat_history = chat_history,
            message = self.process_text(prompt),
            max_tokens = max_output_tokens,
            temperature= temp
        )

        if not response or not response.text:
            self.logger.error("Error while generation text with Cohere")
            return None
        
        return response.text

    def embed_text(self, text: str, document_type: str = None):
        if not self.client:
            self.logger.error("Cohere client was not set")
            return None
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model for Cohere was not set")
            return None
        
        input_type = CohereEnums.DOCUMENT.value
        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = CohereEnums.QUERY.value

        response = self.client.embed(
            model=self.embedding_model_id,
            texts=[self.process_text(text)],
            input_type=input_type
        )

        if not response or not response.embeddings:
            self.logger.error("Error while embedding text with Cohere")
            return None
        
        return response.embeddings[0]

    def construct_prompt(self, prompt: str, role: str):

        return {
            "role" : role,
            "text" : self.process_text(prompt) 
        }
    
    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()