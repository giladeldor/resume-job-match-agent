from typing import List, Dict, Any
from backend.core.llm_wrapper import LLMWrapper
from backend.models.resume import Resume, WorkExperience
from backend.models.job import JobDescription


class EditorAgent:
    """Agent responsible for rewriting resume content to better match job requirements"""
    
    REWRITE_BULLETS_PROMPT = """You are an expert resume writer specializing in creating ATS-optimized, impactful resume bullets.

Job Context:
- Position: {job_title}
- Key Requirements: {key_requirements}
- Important Keywords: {keywords}

Current Resume Bullets for {role_title} at {company}:
{current_bullets}

Identified Gaps to Address:
{gaps}

Rewrite these bullets following best practices:

1. Use STAR format (Situation, Task, Action, Result) where possible
2. Start with strong action verbs (Led, Developed, Implemented, Optimized, etc.)
3. Include quantifiable metrics and outcomes (%, $, time saved, etc.)
4. Naturally incorporate relevant keywords from the job description
5. Highlight achievements over responsibilities
6. Keep each bullet concise (1-2 lines)
7. Focus on impact and business value

Return a JSON object with this structure:
{{
  "rewritten_bullets": [
    "Array of improved bullets (aim for same number as original or slightly fewer)",
    "Each bullet should be more impactful and keyword-optimized"
  ],
  "explanation": "Brief explanation of key improvements made"
}}

Be strategic about keyword placement - they should feel natural, not forced."""

    REWRITE_SUMMARY_PROMPT = """You are an expert resume writer. Create a compelling professional summary that aligns with this job opportunity.

Job Details:
- Position: {job_title}
- Seniority: {seniority}
- Key Requirements: {key_requirements}

Candidate Background:
- Current/Most Recent Role: {current_role}
- Key Skills: {key_skills}
- Years of Experience: {years_exp}

Current Summary (if any):
{current_summary}

Write a new professional summary (3-4 sentences) that:
1. Positions the candidate as an ideal fit for this role
2. Highlights most relevant experience and skills
3. Incorporates important keywords naturally
4. Demonstrates clear value proposition
5. Matches the seniority level of the position

Return a JSON object:
{{
  "summary": "The new professional summary text",
  "keywords_added": ["list of key terms incorporated"]
}}"""

    @staticmethod
    def _fallback_summary(resume: Resume, job_desc: JobDescription) -> Dict[str, Any]:
        """Create a simple deterministic summary when LLM rewriting is unavailable."""
        current_role = resume.work_experience[0].title if resume.work_experience else "Professional"
        years_exp = len(resume.work_experience) * 2

        key_terms = []
        key_terms.extend(job_desc.required_skills[:5])
        key_terms.extend(resume.skills.technical[:5])

        # Preserve order while de-duplicating
        dedup_terms = []
        for term in key_terms:
            if term and term not in dedup_terms:
                dedup_terms.append(term)

        terms_text = ", ".join(dedup_terms[:6]) if dedup_terms else "relevant technologies"

        summary = (
            f"{current_role} with approximately {years_exp}+ years of experience building and improving software systems. "
            f"Focused on {terms_text}, with hands-on delivery of features that support business goals. "
            f"Targeting the {job_desc.title} role and ready to contribute quickly through practical execution, collaboration, and ownership."
        )

        return {
            "summary": summary,
            "keywords_added": dedup_terms[:8]
        }

    @staticmethod
    def _fallback_rewrite_bullets(
        experience: WorkExperience,
        job_desc: JobDescription,
        gaps: List[str]
    ) -> Dict[str, Any]:
        """Create best-effort improved bullets when LLM rewriting is unavailable."""
        action_verbs = ["Led", "Built", "Implemented", "Optimized", "Improved", "Automated"]
        keywords = [k for k in (job_desc.required_skills + job_desc.keywords) if k][:6]
        keyword_text = ", ".join(keywords[:3]) if keywords else "role-relevant technologies"

        source_bullets = experience.bullets or [
            f"Delivered core responsibilities as {experience.title} at {experience.company}."
        ]

        rewritten = []
        for i, bullet in enumerate(source_bullets[:6]):
            verb = action_verbs[i % len(action_verbs)]
            cleaned = bullet.strip().rstrip(".")
            rewritten.append(f"{verb} {cleaned}, aligning outcomes with {keyword_text} requirements.")

        gap_hint = gaps[0] if gaps else "broader role alignment"
        explanation = (
            "Generated deterministic rewrite due to LLM unavailability: strengthened action verbs, "
            f"added target keywords, and emphasized impact while addressing {gap_hint}."
        )

        return {
            "rewritten_bullets": rewritten,
            "explanation": explanation
        }

    @staticmethod
    async def rewrite_experience_bullets(
        experience: WorkExperience,
        job_desc: JobDescription,
        gaps: List[str]
    ) -> Dict[str, Any]:
        """
        Rewrite work experience bullets to better align with job requirements
        
        Args:
            experience: WorkExperience object with original bullets
            job_desc: Target job description
            gaps: List of identified gaps to address
        
        Returns:
            Dictionary with rewritten bullets and explanation
        """
        # Prepare context
        key_requirements = ", ".join(job_desc.required_skills[:10])
        keywords = ", ".join(job_desc.keywords[:15])
        current_bullets = "\n".join([f"- {bullet}" for bullet in experience.bullets])
        gaps_text = "\n".join([f"- {gap}" for gap in gaps[:5]])
        
        prompt = EditorAgent.REWRITE_BULLETS_PROMPT.format(
            job_title=job_desc.title,
            key_requirements=key_requirements,
            keywords=keywords,
            role_title=experience.title,
            company=experience.company,
            current_bullets=current_bullets,
            gaps=gaps_text
        )
        
        messages = [
            {"role": "system", "content": "You are an expert resume writer who creates impactful, ATS-optimized content."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            result = await LLMWrapper.call_json(
                messages=messages,
                task_type="rewriting"
            )
            return result
        except Exception as e:
            print(f"EditorAgent fallback for bullet rewrite: {e}")
            return EditorAgent._fallback_rewrite_bullets(experience, job_desc, gaps)
    
    @staticmethod
    async def rewrite_summary(
        resume: Resume,
        job_desc: JobDescription
    ) -> Dict[str, Any]:
        """
        Rewrite professional summary to align with job
        
        Args:
            resume: Complete resume object
            job_desc: Target job description
        
        Returns:
            Dictionary with new summary and keywords added
        """
        # Extract candidate info
        current_role = resume.work_experience[0].title if resume.work_experience else "Professional"
        key_skills = ", ".join(resume.skills.technical[:10])
        
        # Estimate years of experience
        years_exp = len(resume.work_experience) * 2  # Rough estimate
        
        prompt = EditorAgent.REWRITE_SUMMARY_PROMPT.format(
            job_title=job_desc.title,
            seniority=job_desc.seniority or "Not specified",
            key_requirements=", ".join(job_desc.required_skills[:8]),
            current_role=current_role,
            key_skills=key_skills,
            years_exp=years_exp,
            current_summary=resume.summary or "None"
        )
        
        messages = [
            {"role": "system", "content": "You are an expert resume writer who creates compelling professional summaries."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            result = await LLMWrapper.call_json(
                messages=messages,
                task_type="rewriting"
            )
            return result
        except Exception as e:
            print(f"EditorAgent fallback for summary rewrite: {e}")
            return EditorAgent._fallback_summary(resume, job_desc)
    
    @staticmethod
    async def rewrite_all_experience(
        resume: Resume,
        job_desc: JobDescription,
        gaps: List[str]
    ) -> Dict[str, Any]:
        """
        Rewrite all work experience entries
        
        Args:
            resume: Complete resume object
            job_desc: Target job description
            gaps: List of identified gaps
        
        Returns:
            Dictionary with all rewritten experience sections
        """
        rewritten_experiences = []
        
        # Rewrite top 3 most recent experiences
        for exp in resume.work_experience[:3]:
            rewritten = await EditorAgent.rewrite_experience_bullets(exp, job_desc, gaps)
            rewritten_experiences.append({
                "title": exp.title,
                "company": exp.company,
                "duration": exp.duration,
                "original_bullets": exp.bullets,
                "rewritten_bullets": rewritten['rewritten_bullets'],
                "explanation": rewritten['explanation']
            })
        
        return {
            "rewritten_experiences": rewritten_experiences
        }
