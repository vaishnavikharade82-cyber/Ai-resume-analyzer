from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient

app = Flask(__name__)
CORS(app)
from db import collection
from flask import Flask, request, jsonify
import os
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Extract text from PDF
def extract_text(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


@app.route("/analyze", methods=["POST"])
def analyze_resume():
    # Check file
    if "resume" not in request.files or request.files["resume"].filename == "":
        return jsonify({"error": "No file uploaded"})

    file = request.files["resume"]
    job_desc = request.form.get("job_description", "")

    # Save file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    # Extract resume text
    resume_text = extract_text(file_path)

    # Skills list
    skills = ["python", "java", "sql", "machine learning", "data analysis"]

    # Found + Missing skills
    found_skills = [skill for skill in skills if skill in resume_text.lower()]
    missing_skills = [skill for skill in skills if skill not in found_skills]

    # AI Matching (TF-IDF + Cosine Similarity)
    if job_desc:
        documents = [resume_text, job_desc]
        tfidf = TfidfVectorizer()
        tfidf_matrix = tfidf.fit_transform(documents)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        score = round(similarity * 100, 2)
    else:
        score = 0

    # Suggestions
    suggestions = []

    if "python" not in found_skills:
        suggestions.append("Add Python skills or projects")

    if "machine learning" not in found_skills:
        suggestions.append("Include Machine Learning projects")

    if score < 50:
        suggestions.append("Improve resume based on job description keywords")

    collection.insert_one({
       "resume": file.filename,
       "score": match_score,
       "skills": skills_found
})
    # Final response
    return jsonify({
        "skills_found": found_skills,
        "missing_skills": missing_skills,
        "match_score": score,
        "suggestions": suggestions,
        "message": "Analysis complete"
    })
@app.route("/history", methods=["GET"])
def history():
    data = list(collection.find({}, {"_id": 0}))
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True)