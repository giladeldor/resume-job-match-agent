from typing import List, Set, Dict, Any
import re
from backend.models.resume import Resume
from backend.models.job import JobDescription


class MetricsCalculator:
    """Calculate deterministic matching metrics between resume and job description"""
    
    @staticmethod
    def normalize_skill(skill: str) -> str:
        """Normalize skill name for comparison"""
        return skill.lower().strip().replace('-', '').replace('.', '')
    
    @staticmethod
    def extract_keywords(text: str) -> Set[str]:
        """Extract meaningful keywords from text"""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters except spaces
        text = re.sub(r'[^a-z0-9\s+#]', ' ', text)
        # Split into words
        words = text.split()
        # Filter out common words and short words
        stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being'}
        keywords = {word for word in words if len(word) > 2 and word not in stop_words}
        return keywords
    
    @staticmethod
    def calculate_skill_match(resume: Resume, job_desc: JobDescription) -> Dict[str, Any]:
        """Calculate skill matching metrics"""
        # Collect all resume skills
        resume_skills = set()
        resume_skills.update([MetricsCalculator.normalize_skill(s) for s in resume.skills.technical])
        resume_skills.update([MetricsCalculator.normalize_skill(s) for s in resume.skills.tools])
        
        # Also extract skills from work experience
        for exp in resume.work_experience:
            resume_skills.update([MetricsCalculator.normalize_skill(s) for s in exp.skills_used])
        
        # Normalize job required and preferred skills
        required_skills = {MetricsCalculator.normalize_skill(s) for s in job_desc.required_skills}
        preferred_skills = {MetricsCalculator.normalize_skill(s) for s in job_desc.preferred_skills}
        
        # Calculate matches
        required_matches = resume_skills.intersection(required_skills)
        preferred_matches = resume_skills.intersection(preferred_skills)
        
        # Calculate missing skills
        missing_required = required_skills - resume_skills
        missing_preferred = preferred_skills - resume_skills
        
        # Calculate percentages
        required_percentage = (len(required_matches) / len(required_skills) * 100) if required_skills else 100
        preferred_percentage = (len(preferred_matches) / len(preferred_skills) * 100) if preferred_skills else 100
        
        return {
            "required_skills_match": len(required_matches),
            "required_skills_total": len(required_skills),
            "required_skills_percentage": round(required_percentage, 2),
            "preferred_skills_match": len(preferred_matches),
            "preferred_skills_total": len(preferred_skills),
            "preferred_skills_percentage": round(preferred_percentage, 2),
            "missing_required_skills": list(missing_required),
            "missing_preferred_skills": list(missing_preferred),
            "matched_required_skills": list(required_matches),
            "matched_preferred_skills": list(preferred_matches)
        }
    
    @staticmethod
    def calculate_keyword_coverage(resume: Resume, job_desc: JobDescription) -> Dict[str, Any]:
        """Calculate ATS keyword coverage"""
        # Extract all text from resume
        resume_text_parts = []
        
        # Add summary
        if resume.summary:
            resume_text_parts.append(resume.summary)
        
        # Add work experience bullets
        for exp in resume.work_experience:
            resume_text_parts.extend(exp.bullets)
        
        # Add project descriptions
        for project in resume.projects:
            resume_text_parts.append(project.description)
        
        resume_text = ' '.join(resume_text_parts)
        resume_keywords = MetricsCalculator.extract_keywords(resume_text)
        
        # Extract keywords from job description
        job_keywords = set()
        job_keywords.update(MetricsCalculator.extract_keywords(' '.join(job_desc.responsibilities)))
        job_keywords.update([MetricsCalculator.normalize_skill(k) for k in job_desc.keywords])
        job_keywords.update([MetricsCalculator.normalize_skill(s) for s in job_desc.required_skills])
        
        # Calculate coverage
        matched_keywords = resume_keywords.intersection(job_keywords)
        missing_keywords = job_keywords - resume_keywords
        
        coverage_percentage = (len(matched_keywords) / len(job_keywords) * 100) if job_keywords else 100
        
        return {
            "keyword_matches": len(matched_keywords),
            "total_job_keywords": len(job_keywords),
            "coverage_percentage": round(coverage_percentage, 2),
            "missing_keywords": list(missing_keywords)[:20],  # Limit to top 20
            "matched_keywords": list(matched_keywords)
        }
    
    @staticmethod
    def estimate_experience_match(resume: Resume, job_desc: JobDescription) -> Dict[str, Any]:
        """Estimate years of experience match"""
        # Count total years from work experience (rough estimate)
        total_years = 0
        for exp in resume.work_experience:
            # Try to extract years from duration strings
            duration = exp.duration.lower()
            
            # Look for year patterns
            year_match = re.findall(r'\d{4}', duration)
            if len(year_match) >= 2:
                start_year = int(year_match[0])
                end_year = int(year_match[-1])
                years = end_year - start_year
                total_years += max(0, years)
            elif 'present' in duration or 'current' in duration:
                if year_match:
                    import datetime
                    start_year = int(year_match[0])
                    current_year = datetime.datetime.now().year
                    years = current_year - start_year
                    total_years += max(0, years)
        
        required_years = job_desc.years_experience or 0
        
        return {
            "estimated_total_years": total_years,
            "required_years": required_years,
            "meets_requirement": total_years >= required_years,
            "years_difference": total_years - required_years
        }
    
    @staticmethod
    def calculate_all_metrics(resume: Resume, job_desc: JobDescription) -> Dict[str, Any]:
        """Calculate all deterministic metrics"""
        skill_metrics = MetricsCalculator.calculate_skill_match(resume, job_desc)
        keyword_metrics = MetricsCalculator.calculate_keyword_coverage(resume, job_desc)
        experience_metrics = MetricsCalculator.estimate_experience_match(resume, job_desc)
        
        # Calculate overall deterministic score (0-100)
        # Weighted: 50% required skills, 25% keyword coverage, 15% preferred skills, 10% experience
        required_years = experience_metrics['required_years']
        score = (
            (skill_metrics['required_skills_percentage'] * 0.50) +
            (keyword_metrics['coverage_percentage'] * 0.25) +
            (skill_metrics['preferred_skills_percentage'] * 0.15) +
            (min(experience_metrics['years_difference'] + required_years, required_years) / max(required_years, 1) * 100 * 0.10 if experience_metrics['meets_requirement'] and required_years > 0 else 0)
        )
        
        return {
            "deterministic_score": round(score, 2),
            "skill_metrics": skill_metrics,
            "keyword_metrics": keyword_metrics,
            "experience_metrics": experience_metrics
        }
