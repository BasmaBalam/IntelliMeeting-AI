from fastapi import FastAPI, APIRouter, status, Request
from fastapi.responses import JSONResponse
from routes.schemes.nlp import PushRequest, SearchRequest
from models.MeetingModel import MeetingModel
from models.ChunkModel import ChunkModel
from helpers.config import get_settings, Settings
from controllers import NLPController
import logging
from models import ResponseSignal
from helpers.meeting_tasks import process_meeting_task


logger = logging.getLogger(__name__)

nlp_router = APIRouter(
    prefix="/api/v1/data",
    tags=["system", "nlp"]
)

@nlp_router.post("/index/push/{meeting_id}")
async def index_meeting(request: Request, meeting_id: str, push_request: PushRequest):
    meeting_model = await MeetingModel.create_instance(
        db_client= request.app.db_client
    )

    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id= meeting_id
    )
    chunk_model = await ChunkModel.create_instance(
        db_client= request.app.db_client
    )
    if not meeting:
        return JSONResponse(
        status_code= status.HTTP_400_BAD_REQUEST,
        content={
            "signal": ResponseSignal.MEETING_NOT_FOUND_ERROR.value
            }
        )
    
    nlp_Controller = NLPController(
        vectordb_client= request.app.vectordb_client,
        generation_client= request.app.generation_client,
        embedding_client= request.app.embedding_client,
        template_parser=request.app.template_parser,
    )

    has_records = True
    page_no = 1
    inserted_item_count = 0
    ids = 0

    while has_records:
        page_chunks = await chunk_model.get_meeting_chunks(meeting_id= meeting.meeting_id, page_no= page_no)
        if len(page_chunks):
            page_no += 1

        if len(page_chunks) == 0:
            has_records = False
            break

        chunks_ids = list(range(ids, ids + len(page_chunks)))
        ids += len(page_chunks) 

        is_inserted = nlp_Controller.index_into_vector_db(
            meeting= meeting, chunks= page_chunks, 
            do_reset= push_request.do_reset,
            chunks_ids = chunks_ids
        )

        if not is_inserted:
            return JSONResponse(
                status_code= status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.INSERT_INTO_VECTORDB_ERROR.value
                    }
                )

        inserted_item_count+= len(page_chunks)

    return JSONResponse(
        content={
            "signal": ResponseSignal.INSERT_INTO_VECTORDB_SUCCESS.value,
            "inserted_item_count": inserted_item_count
        }
    )

@nlp_router.get("/index/info/{meeting_id}")
async def get_meeting_index_info(request: Request, meeting_id: str):

    meeting_model = await MeetingModel.create_instance(
        db_client= request.app.db_client
    )

    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id= meeting_id
    )

    nlp_Controller = NLPController(
        vectordb_client= request.app.vectordb_client,
        generation_client= request.app.generation_client,
        embedding_client= request.app.embedding_client,
        template_parser=request.app.template_parser,
    )

    collection_info = nlp_Controller.get_vector_db_collection_info(meeting= meeting)

    return JSONResponse(
        content={
            "signal": ResponseSignal.VECTORDB_COLLECTION_RETRIEVED.value,
            "collection_info": collection_info
        }
    )

@nlp_router.post("/index/search/{meeting_id}")
async def search_index(request: Request, meeting_id: str, search_request: SearchRequest):
    meeting_model = await MeetingModel.create_instance(
        db_client= request.app.db_client
    )

    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id= meeting_id
    )

    nlp_Controller = NLPController(
        vectordb_client= request.app.vectordb_client,
        generation_client= request.app.generation_client,
        embedding_client= request.app.embedding_client,
        template_parser = request.app.template_parser
    )

    results = nlp_Controller.search_vector_db_collection(meeting= meeting, text= search_request.text, 
                                                        limit= search_request.limit)
    
    if not results:
        return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.VECTORDB_SEARCH_ERROR.value
                }
            )
    
    return JSONResponse(
        content={
            "signal": ResponseSignal.VECTORDB_SEARCH_SUCCESS.value,
            "result": [result.dict() for result in results]
        }
    )

@nlp_router.post("/index/answer/{meeting_id}")
async def answer_rag(request: Request, meeting_id: str, search_request: SearchRequest):
    meeting_model = await MeetingModel.create_instance(
        db_client= request.app.db_client
    )

    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id= meeting_id
    )

    nlp_Controller = NLPController(
        vectordb_client= request.app.vectordb_client,
        generation_client= request.app.generation_client,
        embedding_client= request.app.embedding_client,
        template_parser = request.app.template_parser
    )
    
    answer , full_prompt, chat_history = nlp_Controller.answer_rag_question(
        meeting= meeting,
        query= search_request.text, 
        limit= search_request.limit)
    
    if not answer:
        return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.RAG_ANSWER_ERROR.value
                }
            )
    
    return JSONResponse(
        content={
            "signal": ResponseSignal.RAG_ANSWER_SUCCESS.value,
            "answer": answer,
            "full prompt": full_prompt,
            "chat history": chat_history,
        }
    )

@nlp_router.post("/meetings/{meeting_id}/summary")
async def generate_meeting_summary(request: Request, meeting_id: str):

    return await process_meeting_task(
        request=request,
        meeting_id=meeting_id,
        task_name="summary",
        success_signal=ResponseSignal.SUMMARY_SUCCESS,
        error_signal=ResponseSignal.SUMMARY_ERROR
    )

@nlp_router.post("/meetings/{meeting_id}/action-items")
async def extract_meeting_action_items(request: Request, meeting_id: str):
    
    return await process_meeting_task(
        request,
        meeting_id,
        "action_items",
        ResponseSignal.ACTION_ITEMS_SUCCESS,
        ResponseSignal.ACTION_ITEMS_ERROR,
    )

@nlp_router.post("/meetings/{meeting_id}/report")
async def generate_meeting_report(request: Request, meeting_id: str):
    return await process_meeting_task(
        request,
        meeting_id,
        "report",
        ResponseSignal.REPORT_SUCCESS,
        ResponseSignal.REPORT_ERROR,
    )
