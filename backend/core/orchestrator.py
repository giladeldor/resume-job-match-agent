from typing import Dict, Any, Optional
from backend.agents.analyzer import AnalyzerAgent
from backend.agents.matcher import MatcherAgent
from backend.agents.editor import EditorAgent
from backend.agents.coach import CoachAgent
from backend.storage.json_store import JSONStorage
from backend.core.parsers import DocumentParser


class Orchestrator:
    """
    Orchestrates the workflow of analyzing resumes against job descriptions
    Coordinates all agents and manages data flow
    """
    
    def __init__(self, storage: Optional[JSONStorage] = None):
        self.storage = storage or JSONStorage()
    
    async def analyze(
        self,
        resume_text: str,
        job_text: str,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Complete analysis workflow: parse, match, and store results
        
        Args:
            resume_text: Resume text content
            job_text: Job description text content
            options: Optional configuration (e.g., target_seniority, location)
        
        Returns:
            Complete analysis results with session_id
        """
        options = options or {}
        
        # Step 1: Parse and extract structured data
        print("Step 1/3: Extracting structured data from resume and job description...")
        analysis_data = await AnalyzerAgent.analyze(resume_text, job_text)
        resume = analysis_data['resume']
        job_desc = analysis_data['job_description']
        
        # Step 2: Perform matching analysis
        print("Step 2/3: Analyzing match between resume and job requirements...")
        match_results = await MatcherAgent.match(resume, job_desc)
        
        # Step 3: Store results
        print("Step 3/3: Saving analysis results...")
        session_data = {
            'resume': resume.dict(),
            'job_description': job_desc.dict(),
            'match_analysis': match_results,
            'options': options
        }
        
        session_id = self.storage.create_session(session_data)
        
        return {
            'session_id': session_id,
            'match_score': match_results['overall_match_score'],
            'strengths': match_results['strengths'],
            'gaps': match_results['gaps'],
            'ats_tips': match_results['ats_optimization_tips'],
            'assessment': match_results['overall_assessment'],
            'detailed_metrics': match_results['detailed_metrics']
        }
    
    async def rewrite_resume(
        self,
        session_id: str,
        sections: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Generate rewritten resume content based on previous analysis
        
        Args:
            session_id: ID of previous analysis session
            sections: Optional list of sections to rewrite ['summary', 'experience']
        
        Returns:
            Rewritten resume sections
        """
        # Retrieve session data
        session_data = self.storage.get_session(session_id)
        if not session_data:
            raise ValueError(f"Session {session_id} not found")
        
        # Reconstruct objects from stored data
        from backend.models.resume import Resume
        from backend.models.job import JobDescription
        
        resume = Resume(**session_data['resume'])
        job_desc = JobDescription(**session_data['job_description'])
        gaps = session_data['match_analysis']['gaps']
        
        sections = sections or ['summary', 'experience']
        results = {}
        
        # Rewrite summary
        if 'summary' in sections:
            print("Rewriting professional summary...")
            summary_result = await EditorAgent.rewrite_summary(resume, job_desc)
            results['summary'] = summary_result
        
        # Rewrite experience
        if 'experience' in sections:
            print("Rewriting work experience bullets...")
            experience_result = await EditorAgent.rewrite_all_experience(resume, job_desc, gaps)
            results['experience'] = experience_result
        
        # Update session with rewritten content
        self.storage.update_session(session_id, {'rewritten_content': results})
        
        return results
    
    async def generate_interview_prep(
        self,
        session_id: str,
        include_star_stories: bool = True
    ) -> Dict[str, Any]:
        """
        Generate interview preparation materials based on previous analysis
        
        Args:
            session_id: ID of previous analysis session
            include_star_stories: Whether to generate STAR format stories
        
        Returns:
            Interview preparation questions and guidance
        """
        # Retrieve session data
        session_data = self.storage.get_session(session_id)
        if not session_data:
            raise ValueError(f"Session {session_id} not found")
        
        # Reconstruct objects
        from backend.models.resume import Resume
        from backend.models.job import JobDescription
        
        resume = Resume(**session_data['resume'])
        job_desc = JobDescription(**session_data['job_description'])
        strengths = session_data['match_analysis']['strengths']
        gaps = session_data['match_analysis']['gaps']
        
        print("Generating interview preparation questions...")
        prep_results = await CoachAgent.generate_interview_prep(
            resume, job_desc, strengths, gaps
        )
        
        if include_star_stories:
            print("Generating STAR format stories...")
            star_stories = await CoachAgent.generate_star_examples(resume, job_desc)
            prep_results['star_stories'] = star_stories.get('stories', [])
        
        # Update session with interview prep
        self.storage.update_session(session_id, {'interview_prep': prep_results})
        
        return prep_results
    
    async def full_workflow(
        self,
        resume_text: str,
        job_text: str,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run complete workflow: analyze, rewrite, and generate interview prep
        
        Args:
            resume_text: Resume text content
            job_text: Job description text content
            options: Optional configuration
        
        Returns:
            Complete results including all analysis, rewrites, and interview prep
        """
        # Step 1: Analyze
        analysis_results = await self.analyze(resume_text, job_text, options)
        session_id = analysis_results['session_id']
        
        # Step 2: Rewrite
        rewrite_results = await self.rewrite_resume(session_id)
        
        # Step 3: Interview prep
        interview_prep = await self.generate_interview_prep(session_id)
        
        return {
            'session_id': session_id,
            'analysis': analysis_results,
            'rewritten_resume': rewrite_results,
            'interview_prep': interview_prep
        }
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve complete session data"""
        return self.storage.get_session(session_id)
    
    def list_sessions(self, limit: int = 50) -> list:
        """List recent sessions"""
        return self.storage.list_sessions(limit)
