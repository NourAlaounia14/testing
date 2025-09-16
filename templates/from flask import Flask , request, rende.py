from flask import Flask , request, render_template
from flask_sqlalchemy import SQLAlchemy
import os
from google import genai
import sqlite3

app = Flask(__name__)
app.config['UPLOAD_FOLDER']="uploads"
app.config['RESUME_FOLDER']="resumes"
API_KEY = "TON_API_KEY_ICI"  # Mets ta clé API ici
MODEL_ID = "gemini-2.5-flash"
client = genai.Client(api_key='AIzaSyA5BP8cFWTwoN-wQ6ynbs16oIYgdv4E7V4')

# Chemin vers la base de données SQLite
#app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ma_base.db'
#app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESUME_FOLDER'], exist_ok=True)

# Initialiser la base de données
#db = SQLAlchemy(app)
#class texteo (db.Model) :
# fichierorig=db.column(db.string(255),nullable=True)
#  fichieroresumé=db.column(db.string(255),nullable=True)
conn = sqlite3.connect("resumes.db")
c = conn.cursor()
c.execute("""CREATE TABLE IF NOT EXISTS resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    resume TEXT
)""")
conn.commit()
conn.close()
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Récupérer le fichier
        fichier = request.files["fichier"]
        
        if fichier and fichier.filename.endswith(".txt"):
            chemin_fichier = os.path.join(app.config['UPLOAD_FOLDER'], fichier.filename)
            fichier.save(chemin_fichier)

            # Lire le contenu
            with open(chemin_fichier, "r", encoding="utf-8") as f:
                contenu = f.read()

            # Envoyer à Gemini pour résumé
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=f"Résume ce texte de façon claire et concise :\n\n{contenu}"
            )

            resume = response.text.strip()

            # Sauvegarder le résumé dans un fichier
            chemin_resume = os.path.join(app.config['RESUME_FOLDER'], "resume_" + fichier.filename)
            with open(chemin_resume, "w", encoding="utf-8") as f:
                f.write(resume)

            return f"Résumé créé et sauvegardé dans {chemin_resume}"

        else:
            return "Veuillez envoyer un fichier .txt valide."
    
    return render_template("index.html")

# -----------------------
# 4. Lancer l'app
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)
