from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.orchestrator import Orchestrator

router = APIRouter()
orchestrator = Orchestrator()


class InterviewPrepRequest(BaseModel):
    session_id: str
    include_star_stories: bool = True


@router.post("/interview-prep")
async def generate_interview_prep(request: InterviewPrepRequest):
    """
    Generate interview preparation materials based on previous analysis
    
    Includes categorized questions and optionally STAR format stories
    """
    try:
        result = await orchestrator.generate_interview_prep(
            session_id=request.session_id,
            include_star_stories=request.include_star_stories
        )
        
        return {
            "success": True,
            "data": result
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
