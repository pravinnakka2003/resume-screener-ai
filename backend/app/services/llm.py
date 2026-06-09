import os
import json
import re
from typing import Dict, Any, List
from backend.app.config import settings
from backend.app.models.schemas import AIInsights, CandidateParserResult, JobDescription

# Dynamic import helper for Gemini API
_genai_initialized = False

def init_gemini():
    global _genai_initialized
    if not _genai_initialized:
        api_key = settings.GEMINI_API_KEY
        if api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                _genai_initialized = True
                print("Gemini API configured successfully.")
            except ImportError:
                print("google-generativeai library not installed.")
            except Exception as e:
                print(f"Failed to configure Gemini: {e}")
    return _genai_initialized

def generate_heuristic_insights(parsed_data: CandidateParserResult, job_desc: JobDescription, matched_skills: List[str], missing_skills: List[str]) -> AIInsights:
    """
    Generates rule-based heuristic insights when the Gemini API key is missing.
    Ensures the UI is fully populated and functional out-of-the-box.
    """
    name = parsed_data.name or "The candidate"
    skills_list = ", ".join(parsed_data.skills[:5])
    
    # Executive Summary Heuristic
    if parsed_data.experience_years > 0:
        summary = f"{name} is a professional with {parsed_data.experience_years} years of experience. They display core competencies in {skills_list or 'general industry technologies'}."
    else:
        summary = f"{name} is a candidate showcasing knowledge in {skills_list or 'various technologies'}. They are looking to align their education and skills with this role."
        
    # Strengths Heuristics
    strengths = []
    if matched_skills:
        strengths.append(f"Demonstrated alignment in core requested skills: {', '.join(matched_skills[:3])}.")
    if parsed_data.experience_years >= job_desc.min_experience_years and job_desc.min_experience_years > 0:
        strengths.append(f"Exceeds or meets the minimum experience requirement of {job_desc.min_experience_years} years (has {parsed_data.experience_years} years).")
    elif parsed_data.experience_years > 0:
        strengths.append(f"Possesses relevant practical industry experience of {parsed_data.experience_years} years.")
    if parsed_data.education:
        strengths.append(f"Educational foundation in relevant field: {parsed_data.education[0]}.")
    else:
        strengths.append("Demonstrated self-directed technical skill acquisition.")
        
    # Fill up strengths to 3 items
    while len(strengths) < 3:
        if len(parsed_data.skills) > len(matched_skills):
            extra_skill = [s for s in parsed_data.skills if s not in matched_skills][0]
            strengths.append(f"Brings additional valuable skills in {extra_skill}.")
        else:
            strengths.append("Shows interest and active alignment with modern technical methodologies.")
            
    # Gaps Heuristics
    gaps = []
    if missing_skills:
        gaps.append(f"Lacks explicit skills listed in the job description: {', '.join(missing_skills[:3])}.")
    if parsed_data.experience_years < job_desc.min_experience_years:
        gaps.append(f"Experience level ({parsed_data.experience_years} years) is below the requested {job_desc.min_experience_years} years.")
    if not parsed_data.education:
        gaps.append("No explicit university degree structure parsed in resume text.")
        
    if not gaps:
        gaps.append("No significant skill gaps identified relative to the job requirements.")
        
    # Interview Questions Heuristics
    questions = []
    if matched_skills:
        questions.append(f"Can you explain a complex project where you successfully implemented {matched_skills[0]} and describe the technical challenges faced?")
    else:
        questions.append("Can you describe a challenging technical project you built recently and outline the engineering decisions you made?")
        
    if missing_skills:
        questions.append(f"The position requests experience with {missing_skills[0]}. Have you worked with similar tech, or how would you quickly upskill in it?")
    else:
        questions.append("How do you typically structure your developmental environment and approach writing clean, maintainable code?")
        
    if parsed_data.experience_years > 0:
        questions.append("As an experienced developer, how do you handle codebase refactoring and conflict resolution within engineering teams?")
    else:
        questions.append("How do you stay updated with the latest software development patterns, tools, and industry frameworks?")
        
    return AIInsights(
        summary=summary,
        strengths=strengths[:3],
        gaps=gaps[:3],
        interview_questions=questions[:4]
    )

def query_gemini(prompt: str) -> str:
    """Queries Gemini model with the provided prompt and returns raw response."""
    import google.generativeai as genai
    # Use standard gemini-1.5-flash as the fast, cost-effective model
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content(prompt)
    return response.text

def generate_ai_insights(
    parsed_data: CandidateParserResult,
    resume_raw_text: str,
    job_desc: JobDescription,
    matched_skills: List[str],
    missing_skills: List[str]
) -> AIInsights:
    """
    Main entrypoint for AI Insights generation.
    Checks if API key is present and calls Gemini, falling back to heuristics if necessary.
    """
    if not init_gemini():
        print("Gemini API not configured. Falling back to heuristic insights engine.")
        return generate_heuristic_insights(parsed_data, job_desc, matched_skills, missing_skills)
        
    # Build Prompt
    prompt = f"""
    You are an expert senior HR tech screener and engineering interviewer.
    Analyze the Candidate's Resume details and match them against the Job Description requirements.
    
    Candidate Details:
    - Name: {parsed_data.name or 'Unknown'}
    - Extracted Skills: {', '.join(parsed_data.skills)}
    - Experience Years: {parsed_data.experience_years}
    - Education: {', '.join(parsed_data.education)}
    
    Job Description:
    - Role: {job_desc.title}
    - Details: {job_desc.description}
    - Required Skills: {', '.join(job_desc.required_skills)}
    - Minimum Experience Years: {job_desc.min_experience_years}
    
    Specific Skill Match Audit:
    - Matched Skills: {', '.join(matched_skills)}
    - Missing Skills: {', '.join(missing_skills)}
    
    Resume Full Raw Text:
    ---
    {resume_raw_text[:6000]}
    ---
    
    Provide your analysis response STRICTLY in the following JSON format.
    Do not add any markdown formatting (like ```json), introduction, or conclusion. Just return the raw JSON object.
    
    {{
      "summary": "2-sentence executive summary of who this candidate is, their key background, and overall suitability.",
      "strengths": [
        "First key strength aligned to the job description (maximum 12 words)",
        "Second key strength aligned to the job description (maximum 12 words)",
        "Third key strength aligned to the job description (maximum 12 words)"
      ],
      "gaps": [
        "First primary technical skill or experience gap (maximum 12 words)",
        "Second primary technical skill or experience gap (maximum 12 words)",
        "Third primary technical skill or experience gap (maximum 12 words)"
      ],
      "interview_questions": [
        "1st highly targeted, technical question addressing a parsed gap or project on their resume",
        "2nd highly targeted, technical question addressing a parsed gap or project on their resume",
        "3rd behavioral question assessing candidate fit for this role",
        "4th question checking candidate experience with missing required technologies"
      ]
    }}
    """
    
    try:
        raw_response = query_gemini(prompt)
        
        # Clean JSON from LLM formatting if it added markdown wrappers
        clean_json = raw_response.strip()
        if clean_json.startswith("```"):
            # Strip leading ```json or ```
            clean_json = re.sub(r'^```(?:json)?\n', '', clean_json)
            # Strip trailing ```
            clean_json = re.sub(r'\n```$', '', clean_json)
            clean_json = clean_json.strip()
            
        data = json.loads(clean_json)
        
        # Validate data matches AIInsights fields
        return AIInsights(
            summary=data.get("summary", ""),
            strengths=data.get("strengths", [])[:3],
            gaps=data.get("gaps", [])[:3],
            interview_questions=data.get("interview_questions", [])[:4]
        )
    except Exception as e:
        print(f"Error calling or parsing Gemini response: {e}. Raw response: {raw_response if 'raw_response' in locals() else 'None'}. Falling back to heuristics.")
        return generate_heuristic_insights(parsed_data, job_desc, matched_skills, missing_skills)
