from pydantic import BaseModel, Field, validator
from typing import Optional
from bson.objectid import ObjectId
from datetime import datetime

class Asset(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")
    asset_meeting_id: ObjectId
    asset_type: str = Field(..., min_length=1)
    asset_name: str = Field(..., min_length=1)
    asset_size: int = Field(ge=0, default=None)
    asset_config: dict = Field(default=None)
    asset_push_at: datetime = Field(default=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True

    @classmethod     
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("asset_meeting_id", 1)
                ],
                "name": "asset_meeting_id_index_1",
                "unique": False
            },
            {
                "key":[
                    ("asset_meeting_id", 1)
                    ("asset_name", 1)
                ],
                "name": "asset_meeting_id__name_index_1",
                "unique": True
            },
        ]
    



