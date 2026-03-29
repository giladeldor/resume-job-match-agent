from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.api.endpoints import analyze, rewrite, interview_prep
import os

# Create FastAPI app
app = FastAPI(
    title="Resume & Job Match Agent",
    description="AI-powered resume analysis and job matching system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze.router, prefix="/api", tags=["Analysis"])
app.include_router(rewrite.router, prefix="/api", tags=["Resume Rewriting"])
app.include_router(interview_prep.router, prefix="/api", tags=["Interview Prep"])

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "resume-job-match-agent"}


@app.head("/health", include_in_schema=False)
async def health_check_head() -> Response:
    """Handle HEAD health probes from clients and load balancers."""
    return Response(status_code=200)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> Response:
    """Return no-content favicon response to avoid browser 404 noise."""
    return Response(status_code=204)


@app.head("/favicon.ico", include_in_schema=False)
async def favicon_head() -> Response:
    """Handle HEAD requests for favicon to avoid 404s from browser probes."""
    return Response(status_code=204)


# Serve frontend static files (mounted last so API/system routes keep priority)
frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
