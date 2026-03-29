from typing import Dict, Any, List
import re
from backend.core.llm_wrapper import LLMWrapper
from backend.models.resume import Resume, PersonalInfo, Skills
from backend.models.job import JobDescription


class AnalyzerAgent:
    """Agent responsible for parsing and extracting structured data from resumes and job descriptions"""
    
    RESUME_EXTRACTION_PROMPT = """You are an expert resume parser. Extract structured information from the following resume text.

Resume Text:
{resume_text}

Extract and return a JSON object with the following structure:
{{
  "personal_info": {{
    "name": "string or null",
    "email": "string or null",
    "phone": "string or null",
    "location": "string or null"
  }},
  "summary": "string or null",
  "work_experience": [
    {{
      "title": "string",
      "company": "string",
      "duration": "string (e.g., 'Jan 2020 - Present')",
      "bullets": ["array of responsibility/achievement bullets"],
      "skills_used": ["array of skills mentioned in this role"]
    }}
  ],
  "skills": {{
    "technical": ["array of technical skills"],
    "soft": ["array of soft skills"],
    "tools": ["array of tools, frameworks, languages"]
  }},
  "education": [
    {{
      "degree": "string",
      "institution": "string",
      "year": "string or null",
      "gpa": "string or null"
    }}
  ],
  "projects": [
    {{
      "name": "string",
      "description": "string",
      "technologies": ["array of technologies used"],
      "url": "string or null"
    }}
  ],
  "certifications": ["array of certification names"]
}}

Be thorough and extract all available information. If a field is not present, use null or an empty array as appropriate."""

    JOB_EXTRACTION_PROMPT = """You are an expert job description parser. Extract structured information from the following job description.

Job Description:
{job_text}

Extract and return a JSON object with the following structure:
{{
  "title": "string",
  "company": "string or null",
  "seniority": "string or null (e.g., 'Junior', 'Mid-level', 'Senior', 'Lead', 'Principal')",
  "location": "string or null",
  "years_experience": "integer or null (minimum years of experience required)",
  "required_skills": ["array of must-have skills"],
  "preferred_skills": ["array of nice-to-have skills"],
  "responsibilities": ["array of key responsibilities"],
  "keywords": ["array of important keywords and phrases for ATS"],
  "salary_range": "string or null",
  "description": "string or null (brief summary)"
}}

Carefully distinguish between required and preferred skills. Extract all ATS keywords that candidates should include in their resumes. If a field is not present, use null or an empty array as appropriate."""

    KNOWN_SKILLS = [
        "python", "java", "javascript", "typescript", "fastapi", "flask", "django", "react",
        "node", "sql", "postgres", "mysql", "mongodb", "redis", "aws", "azure", "gcp",
        "docker", "kubernetes", "git", "linux", "pandas", "numpy", "spark", "airflow",
        "terraform", "ci/cd", "graphql", "rest", "microservices"
    ]

    @staticmethod
    def _extract_known_skills(text: str) -> List[str]:
        text_lower = text.lower()
        found = []
        for skill in AnalyzerAgent.KNOWN_SKILLS:
            if skill in text_lower:
                found.append(skill)
        return sorted(set(found))

    @staticmethod
    def _fallback_resume(resume_text: str) -> Resume:
        """Best-effort resume extraction when LLM is unavailable."""
        email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", resume_text)
        phone_match = re.search(r"(?:\+?\d[\d\s\-()]{7,}\d)", resume_text)

        lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
        summary = lines[0][:400] if lines else None
        technical_skills = AnalyzerAgent._extract_known_skills(resume_text)

        return Resume(
            personal_info=PersonalInfo(
                name=None,
                email=email_match.group(0) if email_match else None,
                phone=phone_match.group(0) if phone_match else None,
                location=None,
            ),
            summary=summary,
            skills=Skills(technical=technical_skills, soft=[], tools=[]),
            work_experience=[],
            education=[],
            projects=[],
            certifications=[]
        )

    @staticmethod
    def _fallback_job_description(job_text: str) -> JobDescription:
        """Best-effort job extraction when LLM is unavailable."""
        lines = [line.strip() for line in job_text.splitlines() if line.strip()]
        title = lines[0][:120] if lines else "Target Role"

        text_lower = job_text.lower()
        seniority = None
        for level in ["junior", "mid", "mid-level", "senior", "lead", "principal", "staff"]:
            if level in text_lower:
                seniority = level.title()
                break

        years_match = re.search(r"(\d+)\+?\s*(?:years|yrs)", text_lower)
        years_experience = int(years_match.group(1)) if years_match else None

        required_skills = AnalyzerAgent._extract_known_skills(job_text)
        responsibilities = [
            line.lstrip("-* ") for line in lines if line.startswith("-") or line.startswith("*")
        ][:8]

        return JobDescription(
            title=title,
            company=None,
            seniority=seniority,
            location=None,
            years_experience=years_experience,
            required_skills=required_skills,
            preferred_skills=[],
            responsibilities=responsibilities,
            keywords=required_skills[:],
            salary_range=None,
            description=(job_text[:500] if job_text else None),
        )

    @staticmethod
    async def extract_resume(resume_text: str) -> Resume:
        """
        Extract structured data from resume text
        
        Args:
            resume_text: Raw text extracted from resume document
        
        Returns:
            Resume object with structured data
        """
        prompt = AnalyzerAgent.RESUME_EXTRACTION_PROMPT.format(resume_text=resume_text)
        
        messages = [
            {"role": "system", "content": "You are an expert resume parser that extracts structured information and returns valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            result = await LLMWrapper.call_json(
                messages=messages,
                task_type="extraction"
            )
            return Resume(**result)
        except Exception as e:
            print(f"AnalyzerAgent fallback for resume extraction: {e}")
            return AnalyzerAgent._fallback_resume(resume_text)
    
    @staticmethod
    async def extract_job_description(job_text: str) -> JobDescription:
        """
        Extract structured data from job description text
        
        Args:
            job_text: Raw text from job description
        
        Returns:
            JobDescription object with structured data
        """
        prompt = AnalyzerAgent.JOB_EXTRACTION_PROMPT.format(job_text=job_text)
        
        messages = [
            {"role": "system", "content": "You are an expert job description parser that extracts structured information and returns valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            result = await LLMWrapper.call_json(
                messages=messages,
                task_type="extraction"
            )
            return JobDescription(**result)
        except Exception as e:
            print(f"AnalyzerAgent fallback for job extraction: {e}")
            return AnalyzerAgent._fallback_job_description(job_text)
    
    @staticmethod
    async def analyze(resume_text: str, job_text: str) -> Dict[str, Any]:
        """
        Analyze both resume and job description
        
        Args:
            resume_text: Raw resume text
            job_text: Raw job description text
        
        Returns:
            Dictionary containing both structured Resume and JobDescription
        """
        # Extract both in parallel for efficiency
        import asyncio
        resume, job_desc = await asyncio.gather(
            AnalyzerAgent.extract_resume(resume_text),
            AnalyzerAgent.extract_job_description(job_text)
        )
        
        return {
            "resume": resume,
            "job_description": job_desc
        }
