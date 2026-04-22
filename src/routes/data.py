import os 
from bson import ObjectId
from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request, Form
from fastapi.responses import JSONResponse
from helpers.config import get_settings, Settings
from controllers import DataController, MeetingController, ProcessController
from models.db_schemes import DataChunk, Asset
from models.MeetingModel import MeetingModel
from models.ChunkModel import ChunkModel
from models.AssetModel import AssetModel
from models.enums.AssetTypeEnum import AssetTypeEnum
import aiofiles
from models import ResponseSignal
import logging
from .schemes.data import ProcessRequest

logger = logging.getLogger(__name__)

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["system"]
)

@data_router.post("/upload/{meeting_id}")
async def upload_data(request: Request, meeting_id: str, file: UploadFile,
                       meeting_title: str = Form(...), meeting_description: str = Form(...), app_settings: Settings = Depends(get_settings)):

    meeting_model = await MeetingModel.create_instance(
        db_client= request.app.db_client
    )
   
    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id=meeting_id,
        meeting_title= meeting_title,
        meeting_description= meeting_description
    )

    # validate the file properties
    data_controller = DataController()
    is_valid, result_signal = data_controller.validate_uploaded_file(file=file)

    if not is_valid:
        return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": result_signal
            }
        )

    meeting_dir_path= MeetingController().get_meeting_path(meeting_id = meeting_id)
    file_path, file_id = data_controller.generate_unique_filepath(
        orig_file_name= file.filename,
        meeting_id= meeting_id
    )

    try:
        async with aiofiles.open(file_path, "wb") as f:
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logger.error(f"Error while uploading file: {e}")
        return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.FILE_UPLOAD_FAILED.value
            }
        )

    # store the assets to db
    asset_model = await AssetModel.create_instance(
        db_client= request.app.db_client
    )

    if (file.content_type.startswith("audio")):
        asset_type = AssetTypeEnum.AUDIO.value
    elif(file.content_type.startswith("image")):
        asset_type = AssetTypeEnum.IMAGE.value
    else:
        asset_type = AssetTypeEnum.FILE.value

    asset_resource = Asset(
        asset_meeting_id= ObjectId(meeting.id),
        asset_type = asset_type,
        asset_name = file_id,
        asset_size = os.path.getsize(file_path),
    )

    asset_record = await asset_model.create_asset(asset=asset_resource)

    return JSONResponse(
            content={
                "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
                "file_id" : str(asset_record.id),
                "meeting_id": str(meeting.id),

            }
        )

@data_router.post("/process/{meeting_id}")
async def process_endpoint(request: Request, meeting_id: str, process_request: ProcessRequest):
    
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset

    meeting_model = await MeetingModel.create_instance(
        db_client= request.app.db_client
    )

    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id=meeting_id
    )
    
    chunk_model = await ChunkModel.create_instance(
        db_client= request.app.db_client
    )

    asset_model = await AssetModel.create_instance(
        db_client= request.app.db_client
    )
    
    meeting_files_ids = {}
    
    if process_request.file_id:

        asset_record = await asset_model.get_asset_record(
            asset_meeting_id=meeting.id,
            asset_name=process_request.file_id
        )

        if asset_record is None:
            return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.FILE_ID_ERROR.value
                }
            )
        

        meeting_files_ids = {
            asset_record.id: asset_record.asset_name
        }
        
    else:
        
        meeting_files = await asset_model.get_all_meeting_assets(
            asset_meeting_id=meeting.id
        )

        meeting_files_ids = {
            record.id : record.asset_name
            for record in meeting_files
        }

    if len(meeting_files_ids) == 0:
        return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.NO_FILES_ERROR.value
            }
        )


    process_controller = ProcessController(meeting_id=meeting_id)
    
    if do_reset == 1:
        _= await chunk_model.delete_chunks_by_meeting_id(
            meeting_id = meeting_id
        )

    num_records = 0
    num_files = 0
    
    for asset_id, file_id in meeting_files_ids.items() :


        # file_content = process_controller.get_file_content(file_id=file_id)

        # if file_content is None:
        #     logger.error(f"Error while processing file: {file_id}")
        #     continue

        # file_chunks = process_controller.process_file_content(
        #     file_content=file_content,
        #     file_id=file_id,
        #     chunk_size=chunk_size,
        #     overlap_size=overlap_size
        # )

        chunks = process_controller.process_file(
            file_id=file_id,
            chunk_size=chunk_size,
            overlap_size=overlap_size
        )

        if chunks is None or len(chunks) == 0:
            return JSONResponse(
                status_code= status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.PROCESSING_FAILED.value
                }
            )
        
        chunks_records = [
            DataChunk(
                    chunk_text=chunk.page_content,
                    chunk_metadata=chunk.metadata,
                    chunk_order=i + 1,
                    chunk_meeting_id=meeting.id,
                    chunk_asset_id= asset_id
                )

            for i, chunk in enumerate(chunks)
        ]
        
        inserted  = await chunk_model.insert_many_chunks(chunks= chunks_records)

        num_records += inserted
        num_files += 1

    return JSONResponse(
        content={
            "signal": ResponseSignal.PROCESSING_SUCCESS.value,
            "inserted_chunks" : num_records,
            "processed_files" : num_files,
        }
    )