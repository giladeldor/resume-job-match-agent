from typing import List, Dict, Any
from backend.core.llm_wrapper import LLMWrapper
from backend.models.resume import Resume
from backend.models.job import JobDescription


class CoachAgent:
    """Agent responsible for generating interview preparation questions and guidance"""
    
    INTERVIEW_PREP_PROMPT = """You are an expert interview coach and recruiter. Generate comprehensive interview preparation questions for this candidate.

Job Details:
- Position: {job_title}
- Company: {company}
- Seniority: {seniority}
- Key Responsibilities: {responsibilities}

Candidate Background:
- Current/Recent Role: {current_role}
- Key Skills: {skills}
- Work Experience: {experience_summary}

Identified Gaps:
{gaps}

Identified Strengths:
{strengths}

Generate interview preparation content in JSON format:

{{
  "technical_questions": [
    {{
      "question": "Specific technical question related to required skills",
      "topic": "Skill/technology name",
      "difficulty": "easy|medium|hard",
      "prep_notes": "Tips on how to prepare for this question"
    }}
  ],
  "behavioral_questions": [
    {{
      "question": "STAR-format behavioral question",
      "category": "leadership|teamwork|problem-solving|communication|conflict-resolution",
      "prep_notes": "How to structure the answer using STAR method"
    }}
  ],
  "scenario_questions": [
    {{
      "question": "Hypothetical scenario or case study question",
      "related_to": "Which job responsibility this relates to",
      "prep_notes": "Framework for approaching this scenario"
    }}
  ],
  "gap_focused_questions": [
    {{
      "question": "Question about identified gap or missing skill",
      "gap": "The specific gap being addressed",
      "suggested_response": "How to frame transferable skills or willingness to learn"
    }}
  ],
  "questions_to_ask_interviewer": [
    "Thoughtful questions candidate should ask the interviewer",
    "Focus on role clarity, team dynamics, and growth opportunities"
  ],
  "preparation_tips": [
    "General tips for succeeding in this interview",
    "Company research pointers",
    "Areas to emphasize based on strengths"
  ]
}}

Generate 4-6 questions in each category. Make questions realistic and specific to this role."""

    @staticmethod
    async def generate_interview_prep(
        resume: Resume,
        job_desc: JobDescription,
        strengths: List[str],
        gaps: List[str]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive interview preparation materials
        
        Args:
            resume: Structured resume data
            job_desc: Target job description
            strengths: List of candidate strengths from matching
            gaps: List of identified gaps from matching
        
        Returns:
            Dictionary with categorized interview questions and prep tips
        """
        # Prepare context
        current_role = resume.work_experience[0].title if resume.work_experience else "Professional"
        skills = ", ".join(resume.skills.technical[:10])
        
        # Create experience summary
        experience_summary = []
        for exp in resume.work_experience[:3]:
            experience_summary.append(f"{exp.title} at {exp.company} ({exp.duration})")
        
        responsibilities = "\n".join([f"- {resp}" for resp in job_desc.responsibilities[:6]])
        gaps_text = "\n".join([f"- {gap}" for gap in gaps[:5]])
        strengths_text = "\n".join([f"- {strength}" for strength in strengths[:5]])
        
        prompt = CoachAgent.INTERVIEW_PREP_PROMPT.format(
            job_title=job_desc.title,
            company=job_desc.company or "The company",
            seniority=job_desc.seniority or "Not specified",
            responsibilities=responsibilities,
            current_role=current_role,
            skills=skills,
            experience_summary="\n".join(experience_summary),
            gaps=gaps_text,
            strengths=strengths_text
        )
        
        messages = [
            {"role": "system", "content": "You are an expert interview coach who helps candidates prepare thoroughly for job interviews."},
            {"role": "user", "content": prompt}
        ]
        
        result = await LLMWrapper.call_json(
            messages=messages,
            task_type="coaching"
        )
        
        return result
    
    @staticmethod
    async def generate_star_examples(
        resume: Resume,
        job_desc: JobDescription
    ) -> Dict[str, Any]:
        """
        Generate STAR format example stories from resume
        
        Args:
            resume: Structured resume data
            job_desc: Target job description
        
        Returns:
            Dictionary with STAR stories mapped to common behavioral questions
        """
        prompt = f"""Based on this candidate's work experience, create 5-6 STAR format stories that can be used in behavioral interviews.

Work Experience:
{chr(10).join([f"- {exp.title} at {exp.company}: {chr(10).join(exp.bullets[:3])}" for exp in resume.work_experience[:3]])}

Job Requirements:
{', '.join(job_desc.required_skills[:8])}

For each story, provide:
{{
  "stories": [
    {{
      "title": "Brief title for the story",
      "situation": "Context and background",
      "task": "The challenge or objective",
      "action": "Specific actions taken",
      "result": "Measurable outcomes and impact",
      "applicable_questions": ["Types of questions this story can answer"],
      "skills_demonstrated": ["Skills showcased in this story"]
    }}
  ]
}}

Return as JSON."""

        messages = [
            {"role": "system", "content": "You are an interview coach helping candidates structure their experiences into STAR stories."},
            {"role": "user", "content": prompt}
        ]
        
        result = await LLMWrapper.call_json(
            messages=messages,
            task_type="coaching"
        )
        
        return result
