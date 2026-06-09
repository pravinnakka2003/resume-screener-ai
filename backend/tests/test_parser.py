import pytest
from backend.app.services.parser import parse_contact_info, parse_skills, parse_experience_years, parse_education

def test_parse_contact_info():
    test_text = """
    John Doe
    Email: john.doe@example.com
    Phone: +1 (555) 019-2834
    LinkedIn: https://linkedin.com/in/johndoe-dev
    GitHub: https://github.com/johndoe
    Portfolio: https://johndoe.me
    """
    contact = parse_contact_info(test_text)
    
    assert contact.email == "john.doe@example.com"
    assert "+1" in contact.phone and "555" in contact.phone
    assert contact.linkedin == "https://linkedin.com/in/johndoe-dev"
    assert contact.github == "https://github.com/johndoe"
    assert contact.website == "https://johndoe.me"

def test_parse_skills():
    test_text = "Experienced in Python, JavaScript, nodejs, react.js, and Docker containers. Familiar with aws."
    skills = parse_skills(test_text)
    
    # Check case normalization and presence
    assert "Python" in skills
    assert "JavaScript" in skills
    assert "Node.js" in skills
    assert "React" in skills
    assert "Docker" in skills
    assert "AWS" in skills

def test_parse_experience_years_explicit():
    test_text = "Experienced Software Developer with 6+ years of experience in technical leadership roles."
    years, snippets = parse_experience_years(test_text)
    
    assert years == 6.0
    assert "6+ years of experience" in snippets[0]

def test_parse_experience_years_ranges():
    # From 2018 to 2023 is 5 years
    test_text = "Software Engineer at Google (2018 - 2023). Intern at Startup (2016 - 2017)."
    years, snippets = parse_experience_years(test_text)
    
    # 2023 - 2018 = 5, 2017 - 2016 = 1. Total = 6 years
    assert years == 6.0
    assert len(snippets) >= 2

def test_parse_education():
    test_text = """
    Education:
    Bachelor of Science in Computer Science - Stanford University (2015)
    Master of Business Administration (MBA) - MIT (2018)
    """
    edu = parse_education(test_text)
    
    assert any("Bachelor" in line for line in edu)
    assert any("MBA" in line or "Master" in line for line in edu)
