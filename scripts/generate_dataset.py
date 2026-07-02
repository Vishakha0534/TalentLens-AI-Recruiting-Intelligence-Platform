#!/usr/bin/env python3
"""Generate the India Runs dataset files for TalentLens."""
import json, csv, random, os
from docx import Document

random.seed(42)
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

TITLES = ["ML Engineer","Senior AI Engineer","Data Scientist","Backend Developer","Full Stack Developer",
    "Platform Engineer","DevOps Engineer","Staff Engineer","Lead Engineer","Software Architect",
    "NLP Researcher","Computer Vision Engineer","Data Engineer","Cloud Architect","SRE"]
COMPANIES = ["Razorpay","Flipkart","Swiggy","Zomato","PhonePe","Ola","Meesho","Freshworks","Postman",
    "BrowserStack","Zerodha","CRED","Groww","Myntra","Paytm","Amazon India","Google India",
    "Microsoft India","Infosys","TCS","Wipro","HCL","Accenture India","IBM India","Oracle India"]
SKILLS_POOL = ["Python","PyTorch","TensorFlow","FastAPI","Django","React","TypeScript","Go","Rust",
    "Kubernetes","Docker","AWS","GCP","Azure","PostgreSQL","MongoDB","Redis","Kafka","Spark",
    "LLM Fine-tuning","RAG","LangChain","Transformers","NLP","Computer Vision","MLOps",
    "CI/CD","gRPC","GraphQL","Node.js","Java","Scala","Airflow","dbt","Snowflake",
    "Prompt Engineering","Vector Databases","ChromaDB","Pinecone","OpenAI API","HuggingFace"]
CITIES = ["Bengaluru","Mumbai","Hyderabad","Pune","Delhi NCR","Chennai","Gurugram","Noida","Kolkata","Ahmedabad"]
INDUSTRIES = ["Technology","FinTech","E-Commerce","SaaS","Healthcare Tech","EdTech","Logistics","AI/ML"]
DEGREES = ["B.Tech","M.Tech","B.E.","M.S.","Ph.D.","BCA","MCA","B.Sc","M.Sc"]
FIELDS = ["Computer Science","Information Technology","Electrical Engineering","Data Science",
    "Artificial Intelligence","Mathematics","Electronics","Software Engineering"]
INSTITUTIONS = ["IIT Bombay","IIT Delhi","IIT Madras","IIT Kanpur","IIT Kharagpur","IIIT Hyderabad",
    "BITS Pilani","NIT Trichy","NIT Warangal","NIT Surathkal","DTU Delhi","NSUT Delhi",
    "VIT Vellore","SRM Chennai","COEP Pune","PES University","RVCE Bengaluru",
    "Jadavpur University","Anna University","Manipal IT"]
SIZES = ["1-50","51-200","201-500","501-1000","1001-5000","5000+"]

def gen_career(yoe, is_honeypot=False):
    n = random.randint(1, min(4, max(1, yoe // 2)))
    if is_honeypot:
        n = random.randint(1, 2)
    entries = []
    year = 2026
    for i in range(n):
        dur = random.randint(6, 36) if not is_honeypot else random.randint(1, 6)
        sy = year - (dur // 12)
        sm = random.randint(1, 12)
        entries.append({
            "title": random.choice(TITLES),
            "company": random.choice(COMPANIES),
            "description": f"Worked on {random.choice(['building','scaling','designing','optimizing'])} "
                           f"{random.choice(['ML pipelines','microservices','data platforms','AI systems','APIs'])}.",
            "duration_months": dur,
            "is_current": i == 0,
            "industry": random.choice(INDUSTRIES),
            "company_size": random.choice(SIZES),
            "start_date": f"{sy}-{sm:02d}-01",
            "end_date": None if i == 0 else f"{year}-{random.randint(1,12):02d}-01"
        })
        year = sy
    return entries

def gen_education(is_honeypot=False):
    n = random.randint(1, 2)
    edu = []
    for i in range(n):
        gy = random.randint(2010, 2024) if not is_honeypot else random.randint(2025, 2030)
        e = {"degree": random.choice(DEGREES), "field_of_study": random.choice(FIELDS),
             "institution": random.choice(INSTITUTIONS), "graduation_year": gy}
        if random.random() > 0.3:
            e["gpa"] = round(random.uniform(6.0, 9.8), 1) if not is_honeypot else round(random.uniform(9.9, 10.0), 1)
        else:
            e["gpa"] = None
        edu.append(e)
    return edu

def gen_signals(is_honeypot=False):
    s = {
        "recruiter_response_rate": round(random.uniform(0.1, 0.95), 2),
        "open_to_work_flag": random.choice([True, False]),
        "notice_period_days": random.choice([0, 15, 30, 60, 90]),
        "github_activity_score": random.randint(0, 100),
        "willing_to_relocate": random.choice([True, False])
    }
    if is_honeypot:
        s["github_activity_score"] = random.randint(95, 100)
        s["recruiter_response_rate"] = round(random.uniform(0.95, 1.0), 2)
    return s

def gen_candidate(idx, is_honeypot=False):
    yoe = random.randint(2, 15) if not is_honeypot else random.randint(1, 2)
    nskills = random.randint(3, 8) if not is_honeypot else random.randint(15, 25)
    c = {
        "candidate_id": f"CAND_{idx:07d}",
        "profile": {
            "current_title": random.choice(TITLES),
            "years_of_experience": yoe if not is_honeypot else random.randint(15, 25),
            "location": random.choice(CITIES),
            "country": "India",
            "headline": f"{random.choice(TITLES)} with {yoe}+ years of experience"
        },
        "career_history": gen_career(yoe, is_honeypot),
        "education": gen_education(is_honeypot),
        "skills": random.sample(SKILLS_POOL, min(nskills, len(SKILLS_POOL))),
        "redrob_signals": gen_signals(is_honeypot)
    }
    # Introduce missing values in ~20% of normal candidates
    if not is_honeypot and random.random() < 0.2:
        field = random.choice(["headline", "location"])
        c["profile"][field] = None
    if not is_honeypot and random.random() < 0.15:
        c["education"] = []
    if not is_honeypot and random.random() < 0.1:
        c["redrob_signals"] = {}
    return c

# Generate 50 candidates: 47 normal + 3 honeypots
candidates = []
honeypot_ids = {5, 23, 41}
for i in range(1, 51):
    candidates.append(gen_candidate(i, is_honeypot=(i in honeypot_ids)))

# Write candidates.jsonl
with open(os.path.join(DATA_DIR, "candidates.jsonl"), "w") as f:
    for c in candidates:
        f.write(json.dumps(c) + "\n")
print(f"Written {len(candidates)} candidates to candidates.jsonl")

# Write sample_submission.csv
with open(os.path.join(DATA_DIR, "sample_submission.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["candidate_id", "rank", "score", "reasoning"])
    for i, c in enumerate(candidates[:10], 1):
        w.writerow([c["candidate_id"], i, round(random.uniform(0.5, 0.99), 4),
                     f"Strong alignment with JD requirements based on career trajectory and skill match."])
print("Written sample_submission.csv")

# Write job_description.docx
doc = Document()
doc.add_heading("Senior AI Engineer — Job Description", level=1)
doc.add_heading("Company", level=2)
doc.add_paragraph("TalentLens AI, a cutting-edge recruitment intelligence startup based in Bengaluru, India. "
    "We build multi-agent AI systems that transform how enterprises discover and evaluate technical talent.")
doc.add_heading("Role Overview", level=2)
doc.add_paragraph("We are looking for a Senior AI Engineer to design, build, and deploy production-grade "
    "machine learning systems that power our intelligent candidate ranking platform. You will work across "
    "the full ML lifecycle — from data ingestion and feature engineering to model training, evaluation, "
    "and real-time serving.")
doc.add_heading("Key Responsibilities", level=2)
for r in ["Design and implement end-to-end ML pipelines for candidate-job matching using semantic similarity and NLP",
    "Build and maintain RAG (Retrieval-Augmented Generation) systems using vector databases (ChromaDB, Pinecone)",
    "Develop multi-agent orchestration systems using LangChain and custom agent frameworks",
    "Fine-tune large language models for domain-specific tasks (resume parsing, JD understanding)",
    "Own the MLOps lifecycle: experiment tracking, model versioning, A/B testing, and monitoring",
    "Build FastAPI-based microservices for real-time model inference",
    "Collaborate with product and engineering teams to translate business requirements into ML solutions",
    "Mentor junior engineers and establish ML engineering best practices"]:
    doc.add_paragraph(r, style="List Bullet")
doc.add_heading("Required Qualifications", level=2)
for q in ["5+ years of professional software engineering experience, with 3+ years focused on ML/AI",
    "Strong proficiency in Python, PyTorch or TensorFlow",
    "Production experience with LLMs (OpenAI, Anthropic, or open-source models)",
    "Experience with vector databases and embedding models",
    "Solid understanding of NLP: transformers, attention mechanisms, fine-tuning strategies",
    "Experience with cloud platforms (AWS/GCP) and containerization (Docker, Kubernetes)",
    "Strong software engineering fundamentals: testing, CI/CD, code review",
    "B.Tech/M.Tech/Ph.D. in Computer Science, AI, or related field from a reputed institution"]:
    doc.add_paragraph(q, style="List Bullet")
doc.add_heading("Preferred Qualifications", level=2)
for p in ["Experience with multi-agent systems and tool-augmented LLMs",
    "Contributions to open-source ML projects",
    "Published research in NLP, IR, or RecSys",
    "Experience in the HR-tech or recruitment domain",
    "Proficiency in Go or Rust for high-performance services"]:
    doc.add_paragraph(p, style="List Bullet")
doc.add_heading("Location & Compensation", level=2)
doc.add_paragraph("Location: Bengaluru, India (Hybrid — 3 days in-office)")
doc.add_paragraph("Compensation: ₹35L–₹65L per annum + ESOPs")
doc.add_paragraph("Notice Period Preference: Immediate to 30 days")
doc.save(os.path.join(DATA_DIR, "job_description.docx"))
print("Written job_description.docx")

# Write submission_spec.docx
doc2 = Document()
doc2.add_heading("Submission Specification", level=1)
doc2.add_heading("Output Format", level=2)
doc2.add_paragraph("Your submission must be a CSV file with the following columns:")
t = doc2.add_table(rows=5, cols=3)
t.style = "Table Grid"
for i, (f, tp, d) in enumerate([("Column","Type","Description"),
    ("candidate_id","string","The unique CAND_XXXXXXX identifier"),
    ("rank","integer","1-based rank (1 = best match)"),
    ("score","float","Confidence score between 0.0 and 1.0"),
    ("reasoning","string","Natural language explanation for the ranking")]):
    t.rows[i].cells[0].text, t.rows[i].cells[1].text, t.rows[i].cells[2].text = f, tp, d
doc2.add_heading("Ranking Rules", level=2)
for rule in ["Candidates must be ranked by descending score",
    "Ties are broken alphabetically by candidate_id",
    "All candidates in the dataset must appear in the output",
    "Honeypot profiles should receive low scores but must not be excluded",
    "Reasoning must reference specific candidate attributes"]:
    doc2.add_paragraph(rule, style="List Bullet")
doc2.add_heading("Constraints", level=2)
for c in ["Solution must run on CPU-only environments",
    "No network access during ranking execution",
    "Maximum execution time: 5 minutes for full dataset",
    "Python 3.10+ required"]:
    doc2.add_paragraph(c, style="List Bullet")
doc2.save(os.path.join(DATA_DIR, "submission_spec.docx"))
print("Written submission_spec.docx")

# Write redrob_signals_doc.docx
doc3 = Document()
doc3.add_heading("Redrob Behavioral Signals Documentation", level=1)
doc3.add_paragraph("This document describes the behavioral signals collected by the Redrob platform. "
    "These signals complement traditional resume data and provide real-time indicators of candidate engagement and availability.")
doc3.add_heading("Signal Definitions", level=2)
signals = [
    ("recruiter_response_rate","float (0.0–1.0)","Fraction of recruiter messages the candidate has responded to in the past 90 days. Higher values indicate active engagement. Weight: 0.15"),
    ("open_to_work_flag","boolean","Whether the candidate has explicitly marked themselves as open to new opportunities. Weight: 0.10"),
    ("notice_period_days","integer (0–90)","Current notice period in days. Lower values indicate faster availability. Weight: 0.20"),
    ("github_activity_score","integer (0–100)","Composite score based on recent GitHub commits, PRs, and contributions. Weight: 0.10"),
    ("willing_to_relocate","boolean","Whether the candidate is open to relocating for the role. Weight: 0.05")
]
for name, dtype, desc in signals:
    doc3.add_heading(name, level=3)
    doc3.add_paragraph(f"Type: {dtype}")
    doc3.add_paragraph(desc)
doc3.add_heading("Scoring Guidelines", level=2)
doc3.add_paragraph("Signal weights should be combined with semantic match scores to produce a final ranking. "
    "The total weight of all behavioral signals is 0.60, with the remaining 0.40 allocated to "
    "career narrative semantic similarity against the job description.")
doc3.add_heading("Anomaly Indicators", level=2)
doc3.add_paragraph("Profiles with ALL of the following characteristics should be flagged as potential honeypots:")
for ind in ["github_activity_score > 95 AND years_of_experience < 2",
    "recruiter_response_rate > 0.95 AND career_history contains fewer than 2 entries",
    "Self-reported years_of_experience exceeds computed career span by more than 5 years",
    "Education graduation_year is in the future"]:
    doc3.add_paragraph(ind, style="List Bullet")
doc3.save(os.path.join(DATA_DIR, "redrob_signals_doc.docx"))
print("Written redrob_signals_doc.docx")
print("\n✅ All 6 dataset files generated successfully!")
