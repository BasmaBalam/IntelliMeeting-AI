import os 
from .BaseController import BaseController
from fastapi import UploadFile
from models import ResponseSignal

class MeetingController(BaseController):
    def __init__(self):
        super().__init__()

    def get_meeting_path(self, meeting_id: str):
        meeting_dir = os.path.join(
            self.files_dir,
            meeting_id
        )

        if not os.path.exists(meeting_dir):
            os.makedirs(meeting_dir)

        return meeting_dir
        