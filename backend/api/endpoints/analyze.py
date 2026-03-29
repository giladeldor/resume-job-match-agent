from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
from backend.core.orchestrator import Orchestrator
from backend.core.parsers import DocumentParser

router = APIRouter()
orchestrator = Orchestrator()


@router.post("/analyze")
async def analyze_resume(
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None),
    job_description: str = Form(...),
    target_seniority: Optional[str] = Form(None),
    target_location: Optional[str] = Form(None)
):
    """
    Analyze resume against job description
    
    Accepts either resume_text (plain text) or resume_file (PDF/DOCX/TXT upload)
    """
    try:
        # Get resume text
        if resume_file:
            content = await resume_file.read()
            resume_text = DocumentParser.parse_document(content, resume_file.filename)
            resume_text = DocumentParser.clean_text(resume_text)
        elif not resume_text:
            raise HTTPException(status_code=400, detail="Either resume_text or resume_file must be provided")
        
        # Run analysis
        options = {}
        if target_seniority:
            options['target_seniority'] = target_seniority
        if target_location:
            options['target_location'] = target_location
        
        result = await orchestrator.analyze(
            resume_text=resume_text,
            job_text=job_description,
            options=options
        )
        
        return {
            "success": True,
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Retrieve a complete analysis session by ID"""
    try:
        session_data = orchestrator.get_session(session_id)
        
        if not session_data:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        return {
            "success": True,
            "data": session_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions")
async def list_sessions(limit: int = 50):
    """List recent analysis sessions"""
    try:
        sessions = orchestrator.list_sessions(limit=limit)
        
        return {
            "success": True,
            "data": sessions
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
