from pydantic import BaseModel, Field
from typing import List, Optional

class JobDescriptionCreate(BaseModel):
    title: str = Field(..., description="Title of the job role")
    description: str = Field(..., description="Full description text of the job")
    required_skills: List[str] = Field(default_factory=list, description="Key skills requested")
    min_experience_years: float = Field(0.0, description="Minimum experience required in years")

class JobDescription(JobDescriptionCreate):
    id: str = Field(..., description="Unique ID for the job description")

class CandidateContact(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    website: Optional[str] = None

class CandidateParserResult(BaseModel):
    name: Optional[str] = None
    contact: CandidateContact = Field(default_factory=CandidateContact)
    skills: List[str] = Field(default_factory=list)
    experience_years: float = 0.0
    experience_text_snippets: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)

class ScoreBreakdown(BaseModel):
    skills_score: float = 0.0
    experience_score: float = 0.0
    semantic_score: float = 0.0
    overall_score: float = 0.0

class AIInsights(BaseModel):
    summary: str = Field(..., description="2-sentence executive summary of the candidate's background")
    strengths: List[str] = Field(default_factory=list, description="List of 3 key strengths aligned to the JD")
    gaps: List[str] = Field(default_factory=list, description="List of potential gaps or areas where candidate lacks matching skills")
    interview_questions: List[str] = Field(default_factory=list, description="3-5 tailormade, advanced interview questions")

class ResumeScreenResult(BaseModel):
    id: str = Field(..., description="Unique result ID")
    filename: str = Field(..., description="Name of the processed file")
    parsed_data: CandidateParserResult
    score: ScoreBreakdown
    ai_insights: AIInsights
    status: str = "success"
    error_message: Optional[str] = None

class CompareRequest(BaseModel):
    candidate_ids: List[str]
    job_description_id: str
