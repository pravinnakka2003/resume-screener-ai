from typing import List, Tuple, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from backend.app.models.schemas import ScoreBreakdown, CandidateParserResult, JobDescription

def calculate_skills_score(candidate_skills: List[str], required_skills: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Calculates skill match percentage and returns matched and missing skills.
    Case-insensitive matching.
    """
    if not required_skills:
        return 100.0, [], []
        
    cand_set = {s.lower().strip() for s in candidate_skills}
    req_set = {s.lower().strip() for s in required_skills}
    
    matched_lower = cand_set.intersection(req_set)
    missing_lower = req_set.difference(cand_set)
    
    # Map back to original casing of required skills list for UI cleanliness
    matched_orig = []
    missing_orig = []
    
    for s in required_skills:
        if s.lower().strip() in matched_lower:
            matched_orig.append(s)
        else:
            missing_orig.append(s)
            
    score = (len(matched_orig) / len(required_skills)) * 100.0
    return round(score, 1), matched_orig, missing_orig

def calculate_experience_score(candidate_years: float, required_years: float) -> float:
    """Calculates experience fit. Fits between 0 and 100%."""
    if required_years <= 0:
        return 100.0
        
    if candidate_years >= required_years:
        return 100.0
        
    # Scale score proportionally
    score = (candidate_years / required_years) * 100.0
    return round(max(0.0, min(100.0, score)), 1)

def calculate_semantic_similarity(resume_text: str, jd_text: str) -> float:
    """
    Computes overall cosine similarity using TF-IDF Vectorization.
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0
        
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf = vectorizer.fit_transform([resume_text, jd_text])
        similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        # Normalize and scale to percentage
        return round(float(similarity) * 100.0, 1)
    except Exception as e:
        print(f"Error calculating similarity: {e}")
        return 50.0 # moderate fallback on empty vocabulary or fit error

def score_candidate(
    parsed_data: CandidateParserResult,
    resume_raw_text: str,
    job_desc: JobDescription
) -> Tuple[ScoreBreakdown, List[str], List[str]]:
    """
    Screens the candidate against the Job Description and returns the ScoreBreakdown
    along with lists of matched and missing skills.
    """
    # 1. Skill Score
    skills_score, matched_skills, missing_skills = calculate_skills_score(
        parsed_data.skills,
        job_desc.required_skills
    )
    
    # 2. Experience Score
    exp_score = calculate_experience_score(
        parsed_data.experience_years,
        job_desc.min_experience_years
    )
    
    # 3. Semantic Similarity Score
    semantic_score = calculate_semantic_similarity(
        resume_raw_text,
        job_desc.description
    )
    
    # 4. Overall Weighted Score:
    # 40% Skills, 30% Experience, 30% Semantic Context
    overall = (skills_score * 0.40) + (exp_score * 0.30) + (semantic_score * 0.30)
    
    breakdown = ScoreBreakdown(
        skills_score=skills_score,
        experience_score=exp_score,
        semantic_score=semantic_score,
        overall_score=round(overall, 1)
    )
    
    return breakdown, matched_skills, missing_skills
