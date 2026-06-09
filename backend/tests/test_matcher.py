import pytest
from backend.app.services.matcher import calculate_skills_score, calculate_experience_score, calculate_semantic_similarity

def test_calculate_skills_score():
    candidate_skills = ["Python", "FastAPI", "React", "Docker", "Git"]
    required_skills = ["python", "docker", "Kubernetes", "Git"]
    
    score, matched, missing = calculate_skills_score(candidate_skills, required_skills)
    
    # Python, Docker, Git match (3 out of 4) -> 75%
    assert score == 75.0
    assert "python" in matched
    assert "docker" in matched
    assert "Git" in matched
    assert "Kubernetes" in missing

def test_calculate_experience_score():
    # Candidate matches/exceeds requirement -> 100%
    assert calculate_experience_score(candidate_years=5.0, required_years=3.0) == 100.0
    assert calculate_experience_score(candidate_years=3.0, required_years=3.0) == 100.0
    
    # Candidate lacks experience -> scaled
    assert calculate_experience_score(candidate_years=1.5, required_years=3.0) == 50.0
    assert calculate_experience_score(candidate_years=0.0, required_years=5.0) == 0.0

def test_calculate_semantic_similarity():
    doc_a = "Senior Backend Engineer with extensive Python, Django, AWS, SQL database experience."
    doc_b = "Looking for a Senior backend developer with strong Python, SQL, and AWS cloud background."
    doc_c = "Visual designer working with Photoshop, Figma, Adobe Illustrator, and creative UI layouts."
    
    sim_ab = calculate_semantic_similarity(doc_a, doc_b)
    sim_ac = calculate_semantic_similarity(doc_a, doc_c)
    
    # doc_a and doc_b are highly related, doc_a and doc_c are unrelated
    assert sim_ab > sim_ac
    assert 0.0 <= sim_ab <= 100.0
