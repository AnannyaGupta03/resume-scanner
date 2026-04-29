import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

print("🚀 Starting training process...")

# ---------------- LOAD DATA ----------------
jobs = pd.read_csv("jobs.csv")
print("✅ Dataset loaded successfully")

# ---------------- CLEAN DATA ----------------
jobs["Resume_str"] = jobs["Resume_str"].fillna("")
jobs["Category"] = jobs["Category"].fillna("")

jobs["combined"] = jobs["Resume_str"] + " " + jobs["Category"]

print("🧹 Data preprocessing done")

# ---------------- VECTORIZE ----------------
job_vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)

X = job_vectorizer.fit_transform(jobs["combined"])
y = jobs["Category"]

print("🔢 Text vectorization completed")

# ---------------- TRAIN MODEL ----------------
job_model = MultinomialNB()
job_model.fit(X, y)

print("🤖 Model training completed")

# ---------------- SAVE FILES ----------------
pickle.dump(job_model, open("job_model.pkl", "wb"))
pickle.dump(job_vectorizer, open("job_vectorizer.pkl", "wb"))
pickle.dump(jobs, open("jobs_df.pkl", "wb"))

print("💾 Model files saved successfully!")

# ---------------- FINAL CONFIRMATION ----------------
print("\n🎉 SUCCESS: Job recommendation model trained and saved successfully!")
print("📁 Files generated:")
print("   - job_model.pkl")
print("   - job_vectorizer.pkl")
print("   - jobs_df.pkl")