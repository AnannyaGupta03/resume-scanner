from fastapi import FastAPI, UploadFile, File
import spacy
import io
import re
import pdfplumber
import pickle
import os
from sklearn.metrics.pairwise import cosine_similarity

# ---------------- BASE DIR ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI()

# ---------------- NLP ----------------
nlp = spacy.load("en_core_web_sm")

# ---------------- SAFE LOADER ----------------
def load_pickle(file_name):
    path = os.path.join(BASE_DIR, file_name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing file: {path}")
    with open(path, "rb") as f:
        return pickle.load(f)

# ---------------- RESUME MODEL ----------------
vectorizer = load_pickle("vectorizer.pkl")
model = load_pickle("model.pkl")

# ---------------- JOB MODEL ----------------
job_vectorizer = load_pickle("job_vectorizer.pkl")
job_model = load_pickle("job_model.pkl")
jobs_df = load_pickle("jobs_df.pkl")

print("📊 JOBS DATAFRAME COLUMNS:", jobs_df.columns)

# Precompute job vectors
job_vectors = job_vectorizer.transform(jobs_df["combined"])

# ---------------- TEXT EXTRACTION ----------------
def extract_text(pdf_file):
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text.strip()

# ---------------- EMAIL ----------------
def extract_email(text):
    match = re.findall(r'\S+@\S+', text)
    return match[0] if match else "Not Found"

# ---------------- PHONE ----------------
def extract_phone(text):
    match = re.findall(r'\+91[-\s]?\d{10}|\d{10}', text)
    return match[0] if match else "Not Found"

# ---------------- NAME ----------------
def extract_name(text, doc):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    if lines:
        words = lines[0].split()
        if len(words) >= 2:
            return " ".join(words[:2])

    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text

    return "Not Found"

# ---------------- SKILLS ----------------
skills_db = [
    "python", "java", "c++", "sql", "machine learning",
    "deep learning", "data science", "html", "css",
    "javascript", "react", "flask", "django",
    "pandas", "numpy", "tensorflow", "pytorch"
]

def extract_skills(text):
    text_lower = text.lower()
    return list(set([s for s in skills_db if s in text_lower]))

# ---------------- ROLE PREDICTION ----------------
def predict_role(text):
    vec = vectorizer.transform([text])
    return model.predict(vec)[0]

# ---------------- JOB RECOMMENDATION ----------------
def recommend_jobs(text, top_k=5):
    vec = job_vectorizer.transform([text])

    similarity = cosine_similarity(vec, job_vectors).flatten()

    top_indices = similarity.argsort()[-top_k:][::-1]

    results = []
    for idx in top_indices:
        row = jobs_df.iloc[idx]

        # SAFE COLUMN HANDLING
        job_title = row.get("job_title") or row.get("Job Title") or row.get("title") or "Not Available"
        description = row.get("description") or row.get("Description") or "No description"

        results.append({
            "job_title": row["Category"],
            "description": "This dataset does not contain job descriptions",
            "match_score": round(float(similarity[idx]) * 100, 2)
        })
    return results

# ---------------- ATS SCORE ----------------
def calculate_ats_score(text):
    text_lower = text.lower()
    score = 0

    if "project" in text_lower:
        score += 20
    if "experience" in text_lower:
        score += 20
    if "python" in text_lower:
        score += 20
    if "sql" in text_lower:
        score += 20
    if "machine learning" in text_lower:
        score += 20

    return score

# ---------------- API ----------------
@app.post("/analyze-resume/")
async def analyze_resume(file: UploadFile = File(...)):
    content = await file.read()
    pdf_file = io.BytesIO(content)

    text = extract_text(pdf_file)

    if not text:
        return {"error": "No text found"}

    doc = nlp(text)

    name = extract_name(text, doc)
    email = extract_email(text)
    phone = extract_phone(text)
    skills = extract_skills(text)

    role = predict_role(text)
    ats_score = calculate_ats_score(text)
    jobs = recommend_jobs(text)

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "predicted_role": role,
        "ats_score": ats_score,
        "job_recommendations": jobs
    }