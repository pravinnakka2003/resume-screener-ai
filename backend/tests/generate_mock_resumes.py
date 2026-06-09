import os
from pathlib import Path
import docx

def create_alice_resume(output_dir: Path):
    """Generates a text resume for Alice (Python/FastAPI Developer)."""
    text_content = """Alice Smith
Email: alice.smith@email.com
Phone: +1-555-014-9988
GitHub: https://github.com/alicesmith-dev
LinkedIn: https://linkedin.com/in/alice-smith-backend
Website: https://alicecodes.dev

SUMMARY
Passionate Senior Backend Engineer with 6+ years of experience building high-performance APIs and microservices. Specialist in Python backend ecosystems, cloud architecture, and database optimization.

EXPERIENCE
Lead Backend Developer | TechFlow Solutions
June 2021 – Present
- Designed and built FastAPI backend pipelines handling 5M daily requests.
- Implemented microservice orchestration using Docker and Kubernetes.
- Optimized PostgreSQL database queries, reducing latency by 40%.
- Led a team of 4 junior developers and established CI/CD protocols.

Python Software Engineer | CloudStack Systems
August 2018 – June 2021
- Created RESTful services using Django and Flask for enterprise users.
- Maintained source control systems using Git and GitHub.
- Configured cloud integrations on AWS (EC2, S3, RDS).

EDUCATION
Bachelor of Science in Computer Science
University of Washington, Seattle (2014 – 2018)

SKILLS
Python, FastAPI, Django, Flask, SQL, PostgreSQL, Docker, Kubernetes, AWS, Git, CI/CD, Agile, Redis
"""
    file_path = output_dir / "alice_dev_resume.txt"
    file_path.write_text(text_content, encoding="utf-8")
    print(f"Created mock resume: {file_path}")

def create_bob_resume(output_dir: Path):
    """Generates a DOCX resume for Bob (Frontend UI Developer)."""
    doc = docx.Document()
    
    doc.add_heading("Bob Johnson", level=0)
    
    p = doc.add_paragraph()
    p.add_run("Email: ").bold = True
    p.add_run("bob.johnson@designmail.net | ")
    p.add_run("Phone: ").bold = True
    p.add_run("415-555-9081 | ")
    p.add_run("LinkedIn: ").bold = True
    p.add_run("https://linkedin.com/in/bob-ui-ux")
    
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph(
        "Interactive Frontend Developer and UI Designer with 3 years of experience crafting beautiful, "
        "user-centered web applications. Dedicated to modern typography, micro-interactions, and semantic HTML structures."
    )
    
    doc.add_heading("Technical Skills", level=1)
    doc.add_paragraph("JavaScript, TypeScript, React, HTML, CSS, Tailwind CSS, Bootstrap, Figma, Webpack, Vite, Git")
    
    doc.add_heading("Work Experience", level=1)
    
    doc.add_heading("Frontend Developer | Creative Studio Digital (2023 - Present)", level=2)
    doc.add_paragraph(
        "Developed responsive web interfaces using React, TypeScript, and Tailwind CSS. "
        "Collaborated with product designers in Figma to build pixel-perfect landing pages. "
        "Improved website loading speeds by 30% through asset bundling optimization with Vite."
    )
    
    doc.add_heading("Junior UI Engineer | AppSphere Corp (2021 - 2023)", level=2)
    doc.add_paragraph(
        "Maintained front-end components using JavaScript, HTML, and CSS. "
        "Integrated backend endpoints and ensured strict state management. "
        "Participated in Agile sprints, scrum planning meetings, and peer code reviews."
    )
    
    doc.add_heading("Education", level=1)
    doc.add_paragraph("Associate Degree in Digital Media - San Francisco Art Institute (2020)")
    
    file_path = output_dir / "bob_designer_resume.docx"
    doc.save(str(file_path))
    print(f"Created mock resume: {file_path}")

def create_charlie_resume(output_dir: Path):
    """Generates a text resume for Charlie (ML / Data Scientist)."""
    text_content = """Charlie Davis
charlie.davis@mlmail.org
+1 650 555 1204
https://github.com/charlie-davis-ml

SUMMARY
Data Scientist and Machine Learning Engineer with 2.5 years of industry experience. Expertise in predictive modeling, NLP pipelines, and neural network development using PyTorch and Scikit-Learn.

WORK HISTORY
Machine Learning Engineer | Apex AI Corp
March 2024 – Present (total experience: 2.5 years)
- Designed NLP text parsing features using SpaCy and transformers.
- Fine-tuned Deep Learning models using PyTorch and TensorFlow.
- Deployed ML pipelines in Docker containers on GCP.
- Collaborated with engineering teams to scale predictive inference models.

Data Analyst | DataMetric Insights
October 2022 – March 2024
- Built interactive dashboards in Tableau and Power BI.
- Cleaned and prepared large datasets using Python, Pandas, and NumPy.
- Executed SQL database queries for executive business analysis reports.

EDUCATION
Master of Science in Data Science | UC Berkeley (2022)
Bachelor of Science in Mathematics | UCLA (2020)

CORE TECH SKILLS
Python, Machine Learning, Deep Learning, NLP, PyTorch, TensorFlow, Scikit-Learn, Pandas, NumPy, SQL, Docker, GCP, Git, NLTK
"""
    file_path = output_dir / "charlie_ml_resume.txt"
    file_path.write_text(text_content, encoding="utf-8")
    print(f"Created mock resume: {file_path}")

def generate_all():
    base_dir = Path(__file__).resolve().parent.parent.parent
    test_dir = base_dir / "data" / "test_resumes"
    test_dir.mkdir(parents=True, exist_ok=True)
    
    create_alice_resume(test_dir)
    create_bob_resume(test_dir)
    create_charlie_resume(test_dir)
    print("=" * 50)
    print(f"Mock resumes successfully generated in: {test_dir}")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()
