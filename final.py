from flask import Flask, request, render_template
import os
import sqlite3
import PyPDF2
from google import genai

# Config Flask
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = "uploads"
app.config['RESUME_FOLDER'] = "resumes"
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESUME_FOLDER'], exist_ok=True)

# Config API Gemini
API_KEY = "AIzaSyA5BP8cFWTwoN-wQ6ynbs16oIYgdv4E7V4"
MODEL_ID = "gemini-2.5-flash" 
client = genai.Client(api_key='AIzaSyA5BP8cFWTwoN-wQ6ynbs16oIYgdv4E7V4')

# Création table SQLite
import sqlite3

conn = sqlite3.connect("resumes.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    resume TEXT,
    summary_file TEXT,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()


@app.route("/", methods=["GET", "POST"])
def index():
    resumee = None
    if request.method == "POST":
        fichier = request.files.get("fichier")

        if not fichier or not fichier.filename.endswith(".pdf"):
            return "Veuillez envoyer un fichier PDF valide."

        # Sauvegarder fichier original
        chemin_fichier = os.path.join(app.config['UPLOAD_FOLDER'], fichier.filename)
        fichier.save(chemin_fichier)

        # Extraire texte du PDF
        contenu = ""
        with open(chemin_fichier, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                contenu += page.extract_text() + "\n"

        # Envoyer à Gemini
        response = client.models.generate_content( model=MODEL_ID, contents=f"faire troi resumé  du ce fichier pdf un resumé court un resumé moyen et un resumé detaillé :\n\n{contenu}" )
        resumee = response.text.strip()

        # Sauvegarder résumé dans un fichier
        chemin_resume = os.path.join(app.config['RESUME_FOLDER'], "resume_" + fichier.filename + ".txt")
        with open(chemin_resume, "w", encoding="utf-8") as f:
            f.write(resumee)

        # Sauvegarder résumé dans SQLite
        conn = sqlite3.connect("resumes.db")
        c = conn.cursor()
        c.execute("INSERT INTO resumes (filename, resume) VALUES (?, ?)", (fichier.filename, resumee))
        c.execute("SELECT * FROM resumes")
        rows = c.fetchall()

        for row in rows:
            print("ID:", row[0])
            print("Fichier:", row[1])
            print("Résumé:", row[2])
            print("---------------")
        conn.commit()
        conn.close()
    

    return render_template("index.html",resumee=resumee)
    

if __name__ == "__main__":
    app.run(debug=True)
