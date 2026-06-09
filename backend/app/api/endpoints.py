import uuid
import json
import shutil
from pathlib import Path
from typing import List, Dict
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks

from backend.app.config import settings
from backend.app.models.schemas import (
    JobDescription, JobDescriptionCreate, ResumeScreenResult, 
    CandidateParserResult, ScoreBreakdown, AIInsights, CompareRequest
)
from backend.app.services.parser import parse_resume, extract_text
from backend.app.services.matcher import score_candidate
from backend.app.services.llm import generate_ai_insights

router = APIRouter()

# Local storage files
JD_FILE = settings.BASE_DIR / "data" / "job_descriptions.json"
RESULTS_FILE = settings.BASE_DIR / "data" / "screening_results.json"

# Ensure data directory exists
JD_FILE.parent.mkdir(parents=True, exist_ok=True)

# Helper functions to load/save JSON data
def load_jds() -> Dict[str, Dict]:
    if not JD_FILE.exists():
        # Create default JD for high-fidelity portfolio onboarding
        default_jd = {
            "id": "default-senior-dev",
            "title": "Senior Full Stack Python Developer",
            "description": "We are seeking a Senior Full Stack Python Developer with 5+ years of experience. You will design, build, and maintain high-performance, low-latency web services using FastAPI. Experience with modern Javascript frameworks like React or Vue is required. Candidates must have strong knowledge of SQL databases, Docker, and CI/CD pipelines. Knowledge of machine learning tools or Large Language Models (LLMs) is a strong plus.",
            "required_skills": ["Python", "FastAPI", "React", "Docker", "SQL", "Git"],
            "min_experience_years": 5.0
        }
        with open(JD_FILE, "w", encoding="utf-8") as f:
            json.dump({"default-senior-dev": default_jd}, f, indent=2)
        return {"default-senior-dev": default_jd}
        
    try:
        with open(JD_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_jds(jds: Dict[str, Dict]):
    with open(JD_FILE, "w", encoding="utf-8") as f:
        json.dump(jds, f, indent=2)

def load_results() -> Dict[str, Dict]:
    if not RESULTS_FILE.exists():
        return {}
    try:
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_results(results: Dict[str, Dict]):
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

# --- JOB DESCRIPTION ENDPOINTS ---

@router.get("/job-descriptions", response_model=List[JobDescription])
async def get_job_descriptions():
    jds = load_jds()
    return list(jds.values())

@router.post("/job-descriptions", response_model=JobDescription)
async def create_job_description(jd_in: JobDescriptionCreate):
    jds = load_jds()
    jd_id = str(uuid.uuid4())
    jd_data = jd_in.dict()
    jd_data["id"] = jd_id
    jds[jd_id] = jd_data
    save_jds(jds)
    return jd_data

@router.get("/job-descriptions/{jd_id}", response_model=JobDescription)
async def get_job_description(jd_id: str):
    jds = load_jds()
    if jd_id not in jds:
        raise HTTPException(status_code=404, detail="Job description not found")
    return jds[jd_id]

@router.delete("/job-descriptions/{jd_id}")
async def delete_job_description(jd_id: str):
    jds = load_jds()
    if jd_id not in jds:
        raise HTTPException(status_code=404, detail="Job description not found")
    del jds[jd_id]
    save_jds(jds)
    # Also clean up results associated with this JD
    results = load_results()
    cleaned_results = {rid: r for rid, r in results.items() if r.get("job_description_id") != jd_id}
    save_results(cleaned_results)
    return {"status": "success", "message": f"Job description {jd_id} deleted"}

# --- SCREENING ENDPOINTS ---

@router.get("/results", response_model=List[ResumeScreenResult])
async def get_screening_results(job_description_id: str = None):
    results = load_results()
    all_results = list(results.values())
    if job_description_id:
        return [r for r in all_results if r.get("job_description_id") == job_description_id]
    return all_results

@router.delete("/results/{result_id}")
async def delete_screening_result(result_id: str):
    results = load_results()
    if result_id not in results:
        raise HTTPException(status_code=404, detail="Screening result not found")
        
    # Clean up uploaded file if it exists
    res = results[result_id]
    if "filepath" in res:
        fp = Path(res["filepath"])
        if fp.exists():
            try:
                fp.unlink()
            except Exception as e:
                print(f"Failed to delete file {fp}: {e}")
                
    del results[result_id]
    save_results(results)
    return {"status": "success", "message": f"Result {result_id} deleted"}

@router.post("/screen", response_model=ResumeScreenResult)
async def screen_resume(
    file: UploadFile = File(...),
    job_description_id: str = Form(...)
):
    # Validate job description exists
    jds = load_jds()
    if job_description_id not in jds:
        raise HTTPException(status_code=404, detail="Selected Job Description not found")
    jd_obj = JobDescription(**jds[job_description_id])
    
    # Save file temporarily to disk for parsing
    upload_subdir = settings.UPLOAD_DIR
    upload_subdir.mkdir(parents=True, exist_ok=True)
    
    file_id = str(uuid.uuid4())
    file_suffix = Path(file.filename).suffix
    temp_filename = f"{file_id}{file_suffix}"
    temp_filepath = upload_subdir / temp_filename
    
    try:
        with open(temp_filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {e}")
        
    # Parse and screen the resume
    try:
        # 1. Parse raw structure using our Parser Service
        parsed_data = parse_resume(temp_filepath)
        raw_text = extract_text(temp_filepath)
        
        # 2. Score candidate metrics using Matcher Service
        score_breakdown, matched, missing = score_candidate(parsed_data, raw_text, jd_obj)
        
        # 3. Generate advanced AI insights (Gemini with fallback heuristics)
        ai_insights = generate_ai_insights(parsed_data, raw_text, jd_obj, matched, missing)
        
        # Assemble Result
        result_id = str(uuid.uuid4())
        screen_result = ResumeScreenResult(
            id=result_id,
            filename=file.filename,
            parsed_data=parsed_data,
            score=score_breakdown,
            ai_insights=ai_insights,
            status="success"
        )
        
        # Persist to local JSON database
        results = load_results()
        res_data = screen_result.dict()
        res_data["job_description_id"] = job_description_id
        res_data["filepath"] = str(temp_filepath)
        results[result_id] = res_data
        save_results(results)
        
        return screen_result
        
    except Exception as e:
        # Clean up temp file on failure
        if temp_filepath.exists():
            temp_filepath.unlink()
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")

@router.post("/compare")
async def compare_candidates(req: CompareRequest):
    results = load_results()
    compare_list = []
    
    for cid in req.candidate_ids:
        if cid in results:
            res = results[cid]
            if res.get("job_description_id") == req.job_description_id:
                compare_list.append({
                    "id": res["id"],
                    "name": res["parsed_data"]["name"],
                    "score": res["score"]["overall_score"],
                    "skills_score": res["score"]["skills_score"],
                    "experience_score": res["score"]["experience_score"],
                    "semantic_score": res["score"]["semantic_score"],
                    "skills": res["parsed_data"]["skills"],
                    "experience_years": res["parsed_data"]["experience_years"],
                    "education": res["parsed_data"]["education"],
                    "summary": res["ai_insights"]["summary"]
                })
                
    if not compare_list:
        raise HTTPException(status_code=404, detail="No matching candidates found for comparison")
        
    return compare_list
