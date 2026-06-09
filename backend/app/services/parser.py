import re
import spacy
import spacy.cli
from spacy.matcher import PhraseMatcher
from pathlib import Path
import pdfplumber
import docx
from typing import List, Tuple, Dict, Any, Optional

from backend.app.config import settings
from backend.app.models.schemas import CandidateParserResult, CandidateContact

# Lazy loader for SpaCy model to prevent startup lags and handle auto-installation
_nlp = None

def get_nlp():
    global _nlp
    if _nlp is None:
        model_name = settings.SPACY_MODEL
        try:
            _nlp = spacy.load(model_name)
        except OSError:
            print(f"SpaCy model '{model_name}' not found. Downloading...")
            spacy.cli.download(model_name)
            _nlp = spacy.load(model_name)
    return _nlp

# Comprehensive predefined list of skills across software engineering, data, management, etc.
SKILLS_DICTIONARY = [
    # Programming Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "php", "go", "golang", "rust", "swift", "kotlin", "scala", "r", "shell", "bash", "html", "css", "sql",
    # Frontend frameworks/libraries
    "react", "react.js", "angular", "angularjs", "vue", "vue.js", "next.js", "nuxt.js", "svelte", "tailwind", "bootstrap", "jquery", "sass", "webpack", "vite",
    # Backend frameworks/libraries
    "node.js", "nodejs", "express", "express.js", "django", "flask", "fastapi", "spring", "spring boot", "laravel", "ruby on rails", "rails", "asp.net", "nest.js",
    # Databases & Caching
    "mysql", "postgresql", "postgres", "mongodb", "sqlite", "redis", "elasticsearch", "cassandra", "mariadb", "dynamodb", "firebase", "oracle", "mssql",
    # Cloud & DevOps
    "aws", "amazon web services", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s", "terraform", "ansible", "jenkins", "git", "github", "gitlab", "bitbucket", "ci/cd", "circleci", "travis", "nginx", "apache", "linux", "unix",
    # Data Science & Machine Learning
    "machine learning", "deep learning", "nlp", "natural language processing", "cv", "computer vision", "data science", "pytorch", "tensorflow", "keras", "pandas", "numpy", "scikit-learn", "sklearn", "matplotlib", "seaborn", "tableau", "powerbi", "spark", "hadoop", "databricks",
    # Methodologies & Management
    "agile", "scrum", "kanban", "jira", "confluence", "gitflow", "tdd", "bdd", "project management", "product management", "leadership", "communication", "teamwork", "devops"
]

def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extracts text from a PDF file using pdfplumber."""
    text_content = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text(layout=True)  # layout=True preserves multi-column reading flow
                if page_text:
                    text_content.append(page_text)
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
        # Fallback to simple extraction if layout parsing fails
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
        except Exception as fallback_err:
            raise RuntimeError(f"Failed to read PDF: {fallback_err}")
            
    return "\n".join(text_content)

def extract_text_from_docx(docx_path: Path) -> str:
    """Extracts text from a Word document using python-docx."""
    try:
        doc = docx.Document(docx_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    full_text.append(cell.text)
        return "\n".join(full_text)
    except Exception as e:
        raise RuntimeError(f"Failed to read DOCX: {e}")

def extract_text(file_path: Path) -> str:
    """Routing utility to extract text from supported document types."""
    suffix = file_path.suffix.lower()
    if suffix == '.pdf':
        return extract_text_from_pdf(file_path)
    elif suffix in ['.docx', '.doc']:
        return extract_text_from_docx(file_path)
    elif suffix == '.txt':
        return file_path.read_text(encoding='utf-8', errors='ignore')
    else:
        raise ValueError(f"Unsupported file format: {suffix}")

def parse_contact_info(text: str) -> CandidateContact:
    """Extracts email, phone, LinkedIn, GitHub, and websites using regular expressions."""
    # Email Regex
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    email = emails[0] if emails else None
    
    # Phone Regex (matches +1..., (123) 456..., 123-456-7890, 10-digit formats etc.)
    phone_pattern = r'(?:(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\+?\d{10,12})'
    phones = re.findall(phone_pattern, text)
    phone = phones[0] if phones else None
    
    # URL extraction for portfolio links
    linkedin_pattern = r'(https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+)'
    github_pattern = r'(https?://(?:www\.)?github\.com/[a-zA-Z0-9_-]+)'
    
    # Generic URLs excluding common doc schema links
    url_pattern = r'(https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[a-zA-Z0-9._~:/?#\[\]@!$&\'()*+,;=-]*)?)'
    urls = re.findall(url_pattern, text)
    
    linkedin = None
    github = None
    website = None
    
    for url in urls:
        if "linkedin.com" in url and not linkedin:
            linkedin = url
        elif "github.com" in url and not github:
            github = url
        elif not any(domain in url for domain in ["linkedin.com", "github.com", "schemas.microsoft.com", "w3.org", "openxmlformats.org"]):
            if not website:
                website = url
                
    # Direct search in case regex missed them
    if not linkedin:
        match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if match:
            linkedin = match.group(1)
            
    if not github:
        match = re.search(github_pattern, text, re.IGNORECASE)
        if match:
            github = match.group(1)

    return CandidateContact(
        email=email,
        phone=phone,
        linkedin=linkedin,
        github=github,
        website=website
    )

def parse_name(text: str) -> Optional[str]:
    """Extracts candidate's name based on SpaCy NER and layout rules."""
    nlp = get_nlp()
    
    # Names are almost always in the first few lines of a resume
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    first_few_lines = "\n".join(lines[:5])
    
    doc = nlp(first_few_lines)
    
    # 1. Look for PERSON entities in the top lines
    candidates = []
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text.strip()
            # Clean up newlines or extra spaces inside the name
            name = re.sub(r'\s+', ' ', name)
            # Filter out names that look like titles or too short
            if len(name.split()) >= 2 and len(name) < 40 and not any(kw in name.lower() for kw in ["resume", "curriculum", "page", "cv"]):
                candidates.append(name)
                
    if candidates:
        return candidates[0]
        
    # 2. Fallback heuristic: assume first line might be the name if it's 2-3 capitalized words
    if lines:
        first_line = lines[0]
        words = first_line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() if w[0].isalpha() else True for w in words):
            # Clean from emails, digits, or common headers
            if "@" not in first_line and not re.search(r'\d', first_line) and not any(kw in first_line.lower() for kw in ["resume", "curriculum", "contact", "summary", "profile"]):
                return first_line
                
    return "Candidate Name Not Found"

def parse_skills(text: str) -> List[str]:
    """Matches words in the resume against our dictionary of skills."""
    nlp = get_nlp()
    text_lower = text.lower()
    
    # 1. Match skills using PhraseMatcher for exact multi-word skills
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    patterns = [nlp.make_doc(skill) for skill in SKILLS_DICTIONARY]
    matcher.add("SKILLS", patterns)
    
    doc = nlp(text_lower)
    matches = matcher(doc)
    
    matched_skills = set()
    for match_id, start, end in matches:
        span = doc[start:end]
        matched_skills.add(span.text)
        
    # 2. Additional Regex boundary search for safety (covers punctuation differences like node.js, nest.js etc.)
    for skill in SKILLS_DICTIONARY:
        # Escape special regex chars like ++, .
        escaped_skill = re.escape(skill)
        # Handle boundary check. Allow boundaries or specific characters around the skill
        if skill in ["c++", "c#", ".net"]:
            pattern = rf'(?:^|\s|\b){escaped_skill}(?:$|\s|\b)'
        else:
            pattern = rf'\b{escaped_skill}\b'
            
        if re.search(pattern, text_lower):
            matched_skills.add(skill)
            
    # Normalize skills representation (e.g. React.js -> React)
    normalized = []
    seen = set()
    for s in matched_skills:
        s_clean = s.strip()
        # Merge duplicates or very similar strings
        if s_clean == "react.js" or s_clean == "reactjs":
            s_clean = "react"
        elif s_clean == "node.js" or s_clean == "nodejs":
            s_clean = "node.js"
        elif s_clean == "vue.js" or s_clean == "vuejs":
            s_clean = "vue"
        elif s_clean == "angularjs":
            s_clean = "angular"
        elif s_clean == "golang":
            s_clean = "go"
            
        if s_clean not in seen:
            seen.add(s_clean)
            # Format back to nice casing
            matching_dict_entry = next((item for item in SKILLS_DICTIONARY if item.lower() == s_clean), s_clean)
            # Capitalize standard skills beautifully
            beautiful_names = {
                "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "java": "Java",
                "c++": "C++", "c#": "C#", "ruby": "Ruby", "php": "PHP", "go": "Go", "rust": "Rust",
                "swift": "Swift", "kotlin": "Kotlin", "scala": "Scala", "sql": "SQL", "react": "React",
                "angular": "Angular", "vue": "Vue", "next.js": "Next.js", "svelte": "Svelte",
                "tailwind": "Tailwind CSS", "bootstrap": "Bootstrap", "node.js": "Node.js", "express": "Express",
                "django": "Django", "flask": "Flask", "fastapi": "FastAPI", "spring boot": "Spring Boot",
                "mysql": "MySQL", "postgresql": "PostgreSQL", "mongodb": "MongoDB", "redis": "Redis",
                "elasticsearch": "Elasticsearch", "aws": "AWS", "azure": "Azure", "gcp": "GCP",
                "docker": "Docker", "kubernetes": "Kubernetes", "terraform": "Terraform", "jenkins": "Jenkins",
                "git": "Git", "github": "GitHub", "gitlab": "GitLab", "ci/cd": "CI/CD", "linux": "Linux",
                "machine learning": "Machine Learning", "deep learning": "Deep Learning",
                "nlp": "NLP", "data science": "Data Science", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
                "scikit-learn": "Scikit-Learn", "tableau": "Tableau", "powerbi": "Power BI", "spark": "Apache Spark"
            }
            normalized.append(beautiful_names.get(s_clean.lower(), matching_dict_entry.title()))
            
    return sorted(normalized)

def parse_experience_years(text: str) -> Tuple[float, List[str]]:
    """Heuristic extraction of experience years and relevant date/work patterns."""
    text_lower = text.lower()
    snippets = []
    
    # 1. Look for explicit statements like "X+ years of experience"
    exp_patterns = [
        r'(\d+(?:\.\d+)?)\s*(?:\+)?\s*years?(?:\s+of)?\s+experience',
        r'(\d+(?:\.\d+)?)\s*(?:\+)?\s*yrs?(?:\s+of)?\s+experience',
        r'experience\s*:\s*(\d+(?:\.\d+)?)\s*years?',
        r'(\d+(?:\.\d+)?)\s*\+?\s*years?\s+in\s+(?:software|development|industry|field|role)',
        r'total\s+experience\s*:\s*(\d+(?:\.\d+)?)\s*years?'
    ]
    
    explicit_years = []
    for pattern in exp_patterns:
        matches = re.finditer(pattern, text_lower)
        for m in matches:
            explicit_years.append(float(m.group(1)))
            snippets.append(m.group(0).strip())
            
    if explicit_years:
        return max(explicit_years), snippets
        
    # 2. Date ranges extraction: e.g. "2018 - 2021", "June 2019 to Present", "08/2020 - 05/2024"
    # Match years like 1999 or 2000-2029
    year_range_pattern = r'\b(19\d{2}|20[0-2]\d)\s*[-–—to]+\s*(19\d{2}|20[0-2]\d|present|current|now)\b'
    date_matches = re.finditer(year_range_pattern, text_lower)
    
    total_years_from_ranges = 0.0
    for match in date_matches:
        start_year = int(match.group(1))
        end_val = match.group(2)
        
        if end_val in ["present", "current", "now"]:
            # Hardcoded current year check (based on 2026 local time)
            end_year = 2026
        else:
            end_year = int(end_val)
            
        duration = end_year - start_year
        if 0 < duration <= 40: # filter out outliers or typos
            total_years_from_ranges += duration
            snippets.append(match.group(0).strip())
            
    if total_years_from_ranges > 0:
        return min(total_years_from_ranges, 40.0), snippets
        
    return 0.0, []

def parse_education(text: str) -> List[str]:
    """Extract education degree milestones (B.S., MS, PhD, etc.)."""
    nlp = get_nlp()
    degrees = []
    
    edu_keywords = [
        r'\b(?:bachelor|b\.s\.|bs|b\.tech|btech|b\.e\.|be|b\.a\.|ba)\b(?:\s+of\s+\w+)?',
        r'\b(?:master|m\.s\.|ms|m\.tech|mtech|m\.b\.a\.|mba|m\.s\.c\.|msc)\b(?:\s+of\s+\w+)?',
        r'\b(?:phd|p\.h\.d\.|doctor\s+of\s+philosophy)\b',
        r'\b(?:diploma|associate\s+degree)\b'
    ]
    
    lines = text.split('\n')
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        # If the line mentions any degree keyword and looks education-related (e.g. contains University, Institute, College)
        for pattern in edu_keywords:
            if re.search(pattern, line_clean, re.IGNORECASE):
                # Clean line length and append
                if len(line_clean) < 120:
                    degrees.append(line_clean)
                    break # move to next line
                    
    # Limit to unique entries and maximum 4 degrees
    seen = set()
    unique_degrees = []
    for d in degrees:
        # Strip bullets or extra chars
        d_clean = re.sub(r'^[-•*+\d.\s]+', '', d).strip()
        if d_clean.lower() not in seen:
            seen.add(d_clean.lower())
            unique_degrees.append(d_clean)
            
    return unique_degrees[:4]

def parse_resume(file_path: Path) -> CandidateParserResult:
    """Entry point of the parser. Parses raw text into structured schema."""
    text = extract_text(file_path)
    
    name = parse_name(text)
    contact = parse_contact_info(text)
    skills = parse_skills(text)
    exp_years, exp_snippets = parse_experience_years(text)
    education = parse_education(text)
    
    return CandidateParserResult(
        name=name,
        contact=contact,
        skills=skills,
        experience_years=exp_years,
        experience_text_snippets=exp_snippets,
        education=education
    )
