from datetime import datetime
from pydantic import BaseModel, Field, validator
from typing import Optional
from bson.objectid import ObjectId

class Meeting(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")

    meeting_id: str = Field(..., min_length=1)
    
    meeting_title: Optional[str]

    meeting_description: Optional[str]

    created_at: datetime = Field(default_factory=datetime.utcnow)

    total_files: Optional[int] = 0

    @validator("meeting_id")
    def validate_meeting_id(cls, value):
        if not value.isalnum():
            raise ValueError("project_id must be alphanumeric")
        
        return value
    
    class Config:
        arbitrary_types_allowed = True

    @classmethod     
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("meeting_id", 1)
                ],
                "name": "meeting_id_index_1",
                "unique": True
            }
        ]
    



