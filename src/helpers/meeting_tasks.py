from fastapi import status
from models import ResponseSignal
from controllers import NLPController
from models.ChunkModel import ChunkModel
from fastapi.responses import JSONResponse
from models.MeetingModel import MeetingModel

async def process_meeting_task(
    request,
    meeting_id,
    task_name,
    success_signal,
    error_signal
):
    meeting_model = await MeetingModel.create_instance(
        db_client=request.app.db_client
    )

    meeting = await meeting_model.get_meeting_or_create_one(
        meeting_id=meeting_id
    )

    chunk_model = await ChunkModel.create_instance(
        db_client=request.app.db_client
    )

    chunks = await chunk_model.get_meeting_chunks(
        meeting_id=meeting.meeting_id
    )

    nlp_Controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        template_parser=request.app.template_parser
    )

    result = nlp_Controller.generate_meeting_insight_from_chunks(
        meeting=meeting,
        task_name=task_name,
        chunks=chunks
    )

    if not result:
        return JSONResponse(
            status_code= status.HTTP_400_BAD_REQUEST,
            content={
                "signal": error_signal.value
                }
            )
    
    return JSONResponse(
        content={
            "signal": success_signal.value,
            task_name: result,
        }
    )
