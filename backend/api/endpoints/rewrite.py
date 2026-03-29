from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from backend.core.orchestrator import Orchestrator

router = APIRouter()
orchestrator = Orchestrator()


class RewriteRequest(BaseModel):
    session_id: str
    sections: Optional[List[str]] = None  # ['summary', 'experience']


@router.post("/rewrite")
async def rewrite_resume(request: RewriteRequest):
    """
    Rewrite resume sections based on previous analysis
    
    Sections can include: 'summary', 'experience'
    """
    try:
        result = await orchestrator.rewrite_resume(
            session_id=request.session_id,
            sections=request.sections
        )
        
        return {
            "success": True,
            "data": result
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
