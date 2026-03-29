from typing import Dict, Any, List
from backend.core.llm_wrapper import LLMWrapper
from backend.models.resume import Resume
from backend.models.job import JobDescription
from backend.utils.metrics import MetricsCalculator
import json


class MatcherAgent:
    """Agent responsible for comparing resume against job description and generating match analysis"""
    
    MATCHING_PROMPT = """You are an expert career advisor and recruiter. Analyze the match between this candidate's resume and the job description.

Resume Summary:
{resume_summary}

Job Description Summary:
{job_summary}

Deterministic Metrics (already calculated):
{metrics}

Based on the above information, provide a detailed analysis in JSON format:

{{
  "llm_match_score": <number 0-100 representing overall fit, considering both hard metrics and intangibles>,
  "strengths": [
    "List of top 5-7 strengths that make this candidate a good fit",
    "Focus on specific experiences, skills, and achievements that align with job requirements",
    "Highlight transferable skills and relevant accomplishments"
  ],
  "gaps": [
    "List of top 5-7 gaps or areas of concern",
    "Include missing required skills, experience shortfalls, or misalignments",
    "Be honest but constructive"
  ],
  "transferable_skills": [
    "Skills from the resume that could transfer to missing requirements",
    "Explain how these skills could bridge gaps"
  ],
  "ats_optimization_tips": [
    "Specific tips to improve ATS keyword matching",
    "Suggest where to add important keywords naturally"
  ],
  "overall_assessment": "A 2-3 sentence summary of the candidate's fit for this role",
  "confidence_level": "<high|medium|low> - your confidence in this match"
}}

Be thorough, honest, and constructive in your analysis."""

    @staticmethod
    def _build_fallback_analysis(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Create deterministic analysis when LLM scoring is unavailable."""
        skill_metrics = metrics["skill_metrics"]
        keyword_metrics = metrics["keyword_metrics"]
        experience_metrics = metrics["experience_metrics"]

        strengths = []
        if skill_metrics["matched_required_skills"]:
            strengths.append(
                "Matched required skills: " + ", ".join(skill_metrics["matched_required_skills"][:6])
            )
        if keyword_metrics["coverage_percentage"] >= 50:
            strengths.append(
                f"Good ATS keyword coverage at {keyword_metrics['coverage_percentage']}%."
            )
        if experience_metrics["meets_requirement"]:
            strengths.append("Estimated experience meets the role requirement.")
        if not strengths:
            strengths.append("Resume has partial alignment with the role requirements.")

        gaps = []
        if skill_metrics["missing_required_skills"]:
            gaps.append(
                "Missing required skills: " + ", ".join(skill_metrics["missing_required_skills"][:8])
            )
        if keyword_metrics["missing_keywords"]:
            gaps.append(
                "Important ATS keywords missing: " + ", ".join(keyword_metrics["missing_keywords"][:8])
            )
        if not experience_metrics["meets_requirement"] and experience_metrics["required_years"] > 0:
            gaps.append(
                f"Estimated experience is {experience_metrics['estimated_total_years']} years vs {experience_metrics['required_years']} years required."
            )

        ats_tips = []
        for kw in keyword_metrics["missing_keywords"][:6]:
            ats_tips.append(f"Add '{kw}' naturally in summary and experience bullets.")
        if not ats_tips:
            ats_tips.append("Maintain strong keyword alignment and quantify achievements.")

        score = metrics["deterministic_score"]
        if score >= 80:
            assessment = "Strong overall fit based on deterministic matching signals."
        elif score >= 60:
            assessment = "Moderate fit with several strengths and some addressable gaps."
        elif score >= 40:
            assessment = "Partial fit; candidate should close skill and keyword gaps."
        else:
            assessment = "Limited fit currently; significant tailoring is recommended."

        return {
            "llm_match_score": score,
            "strengths": strengths[:7],
            "gaps": gaps[:7] or ["Insufficient alignment detected in deterministic metrics."],
            "transferable_skills": skill_metrics["matched_preferred_skills"][:6],
            "ats_optimization_tips": ats_tips,
            "overall_assessment": assessment,
            "confidence_level": "low"
        }

    @staticmethod
    def format_resume_summary(resume: Resume) -> str:
        """Create a concise summary of resume for LLM analysis"""
        summary_parts = []
        
        # Personal info
        if resume.personal_info.name:
            summary_parts.append(f"Candidate: {resume.personal_info.name}")
        
        # Work experience
        summary_parts.append("\nWork Experience:")
        for exp in resume.work_experience[:3]:  # Top 3 most recent
            summary_parts.append(f"- {exp.title} at {exp.company} ({exp.duration})")
            summary_parts.append(f"  Key skills: {', '.join(exp.skills_used[:5])}")
        
        # Skills
        summary_parts.append("\nTechnical Skills:")
        summary_parts.append(f"{', '.join(resume.skills.technical[:15])}")
        
        # Education
        if resume.education:
            summary_parts.append("\nEducation:")
            for edu in resume.education:
                summary_parts.append(f"- {edu.degree} from {edu.institution}")
        
        return '\n'.join(summary_parts)
    
    @staticmethod
    def format_job_summary(job_desc: JobDescription) -> str:
        """Create a concise summary of job description for LLM analysis"""
        summary_parts = []
        
        summary_parts.append(f"Position: {job_desc.title}")
        if job_desc.company:
            summary_parts.append(f"Company: {job_desc.company}")
        if job_desc.seniority:
            summary_parts.append(f"Seniority: {job_desc.seniority}")
        if job_desc.years_experience:
            summary_parts.append(f"Experience Required: {job_desc.years_experience}+ years")
        
        summary_parts.append("\nRequired Skills:")
        summary_parts.append(', '.join(job_desc.required_skills))
        
        summary_parts.append("\nKey Responsibilities:")
        for resp in job_desc.responsibilities[:5]:
            summary_parts.append(f"- {resp}")
        
        return '\n'.join(summary_parts)
    
    @staticmethod
    async def match(resume: Resume, job_desc: JobDescription) -> Dict[str, Any]:
        """
        Perform comprehensive match analysis between resume and job description
        
        Args:
            resume: Structured resume data
            job_desc: Structured job description data
        
        Returns:
            Dictionary containing match analysis with scores, strengths, gaps, etc.
        """
        # First, calculate deterministic metrics
        metrics = MetricsCalculator.calculate_all_metrics(resume, job_desc)
        
        # Prepare summaries for LLM
        resume_summary = MatcherAgent.format_resume_summary(resume)
        job_summary = MatcherAgent.format_job_summary(job_desc)
        
        # Create prompt
        prompt = MatcherAgent.MATCHING_PROMPT.format(
            resume_summary=resume_summary,
            job_summary=job_summary,
            metrics=json.dumps(metrics, indent=2)
        )
        
        messages = [
            {"role": "system", "content": "You are an expert recruiter and career advisor who provides honest, constructive feedback."},
            {"role": "user", "content": prompt}
        ]
        
        # Get LLM analysis (fallback to deterministic analysis if unavailable)
        try:
            llm_analysis = await LLMWrapper.call_json(
                messages=messages,
                task_type="scoring"
            )
        except Exception as e:
            print(f"MatcherAgent fallback to deterministic scoring: {e}")
            llm_analysis = MatcherAgent._build_fallback_analysis(metrics)
        
        # Combine deterministic metrics with LLM analysis
        final_score = (metrics['deterministic_score'] * 0.4) + (llm_analysis['llm_match_score'] * 0.6)
        
        return {
            "overall_match_score": round(final_score, 2),
            "deterministic_score": metrics['deterministic_score'],
            "llm_match_score": llm_analysis['llm_match_score'],
            "strengths": llm_analysis['strengths'],
            "gaps": llm_analysis['gaps'],
            "transferable_skills": llm_analysis.get('transferable_skills', []),
            "ats_optimization_tips": llm_analysis.get('ats_optimization_tips', []),
            "overall_assessment": llm_analysis['overall_assessment'],
            "confidence_level": llm_analysis.get('confidence_level', 'medium'),
            "detailed_metrics": metrics
        }
