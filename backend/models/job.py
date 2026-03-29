from pydantic import BaseModel, Field
from typing import List, Optional


class JobDescription(BaseModel):
    title: str
    company: Optional[str] = None
    seniority: Optional[str] = None
    location: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    years_experience: Optional[int] = None
    salary_range: Optional[str] = None
    description: Optional[str] = None
