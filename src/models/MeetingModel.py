from .BaseDataModel import BaseDataModel
from .db_schemes import Meeting
from .enums.DataBaseEnum import DataBaseEnum

class MeetingModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_MEETING_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collection = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_MEETING_NAME.value not in all_collection:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_MEETING_NAME.value]
            indexes = Meeting.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name= index["name"],
                    unique= index["unique"],
                )

    async def create_meeting(self, meeting: Meeting):
        result = await self.collection.insert_one(meeting.dict(by_alias=True, exclude_unset=True))
        meeting.id =  result.inserted_id
        return meeting
    
    async def get_meeting_or_create_one(self,  meeting_id: str, meeting_title: str = "",
                                          meeting_description: str = ""):
        
        record = await self.collection.find_one({
            "meeting_id": meeting_id
        })

        if record is None:
            # create new meeting
            meeting = Meeting(
                meeting_id=meeting_id,
                meeting_title=meeting_title,
                meeting_description=meeting_description
            )
            meeting = await self.create_meeting(meeting=meeting)

            return meeting
        
        return Meeting(**record)
    
    async def get_all_meetings(self, page: int= 1, page_size: int= 10):
        # count total number of documents
        total_documents = await self.collection.count_documents({})

        # calculate total number of pages
        total_pages = total_documents // page_size
        if total_documents % page_size > 0:
            total_pages += 1

        cursor = self.collection.find().skip((page - 1) * page_size).limit(page_size)
        meetings = []

        async for document in cursor:
            meetings.append(
                Meeting(**document)
            )

        return meetings, total_pages
    