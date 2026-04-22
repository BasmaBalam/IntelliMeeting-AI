from .BaseDataModel import BaseDataModel
from .db_schemes import Asset
from .enums.DataBaseEnum import DataBaseEnum
from bson.objectid import ObjectId
from pymongo import InsertOne

class AssetModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collection = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_MEETING_NAME.value not in all_collection:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_MEETING_NAME.value]
            indexes = Asset.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name= index["name"],
                    unique= index["unique"],
                )

    async def create_asset(self, asset: Asset):
        result = await self.collection.insert_one(asset.dict(by_alias=True, exclude_unset=True))
        asset.id =  result.inserted_id
        return asset
    
    async def get_all_meeting_assets(self, asset_meeting_id: str, asset_type: str| None = None):

        query = {
            "asset_meeting_id": ObjectId(asset_meeting_id) 
            if isinstance(asset_meeting_id, str) 
            else asset_meeting_id,
        }

        if asset_type:
            query["asset_type"] = asset_type

        records = await self.collection.find(query).to_list(length= None)

        if records is None:
            return None
        
        return [
            Asset(**record)
               for record in records 
            ]

    async def get_asset_record(self, asset_meeting_id: str, asset_name: str):

        record = await self.collection.find_one({
            "asset_meeting_id": ObjectId(asset_meeting_id) if isinstance(asset_meeting_id, str) else asset_meeting_id,
            "asset_name": asset_name,
        })

        if record:
            return Asset(**record)
        
        return None