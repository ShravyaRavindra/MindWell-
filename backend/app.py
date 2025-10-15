from flask import Flask, request, jsonify, render_template, url_for
from flask_cors import CORS
import pandas as pd
import io
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
import json
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import goslate
import pandas as pd

# Initialize VADER sentiment analyzer and goslate translator
analyzer = SentimentIntensityAnalyzer()
gs = goslate.Goslate()

app = Flask(__name__)
CORS(app)

# Database setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    mood_history = db.Column(db.Text, default='[]')
    wearable_history = db.Column(db.Text, default='[]')
    stress_history = db.Column(db.Text, default='[]')

with app.app_context():
    db.create_all()
    print("Database and tables are ready!")

# Helper functions for saving data
def save_mood(username, mood_data):
    user = User.query.filter_by(username=username).first()
    if user:
        history = json.loads(user.mood_history)
        history.append(mood_data)
        user.mood_history = json.dumps(history)
        db.session.commit()

def save_wearable(username, wearable_data):
    user = User.query.filter_by(username=username).first()
    if user:
        history = json.loads(user.wearable_history or "[]")
        wearable_data['date'] = pd.to_datetime('today').strftime('%Y-%m-%d')
        history.append(wearable_data)
        user.wearable_history = json.dumps(history)
        db.session.commit()

def save_stress(username, stress_score):
    user = User.query.filter_by(username=username).first()
    if user:
        history = json.loads(user.stress_history or "[]")
        history.append(stress_score)
        user.stress_history = json.dumps(history)
        db.session.commit()

# --- ROUTES ---
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/journal")
def journal():
    return render_template("journal.html")

@app.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")

@app.route("/counselors")
def counselors():
    return render_template("counselor.html")

@app.route("/profile")
def profile():
    return render_template("profile.html")

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"success": False, "message": "Username and password required."})
    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "message": "Username already exists."})
    hashed_pw = generate_password_hash(password)
    new_user = User(username=username, password_hash=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"success": True, "message": "User registered successfully."})

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"success": False, "message": "Invalid credentials."})
    return jsonify({"success": True, "message": "Login successful.", "user": {"username": user.username}})

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    entry = data.get("entry")
    username = data.get("username")
    if not entry or not username:
        return jsonify({"error": "No text or username provided."}), 400
    sentiment = analyzer.polarity_scores(entry)
    compound_score = sentiment['compound']
    if compound_score >= 0.05:
        mood = "Positive 😊"
        advice = "That's fantastic! Keep this positive energy going."
    elif compound_score <= -0.05:
        mood = "Negative 😔"
        advice = "It sounds like you're going through a tough time. Remember to be kind to yourself."
    else:
        mood = "Neutral 😐"
        advice = "It's good to reflect on your day. Sometimes a calm mind is what you need most."
    mood_score = (compound_score + 1) * 5
    mood_data = {"date": pd.to_datetime('today').strftime('%Y-%m-%d'), "entry": entry, "mood": mood, "score": mood_score}
    save_mood(username, mood_data)
    return jsonify({
        "mood": mood,
        "mood_score": round(mood_score, 2),
        "advice": advice
    })

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    msg = data.get("message", "").lower()
    context = data.get("context", "")
    lang = data.get("lang", "en")
    if not msg:
        return jsonify({"response": "Please type a message.", "context": ""})
    sentiment = analyzer.polarity_scores(msg)
    compound_score = sentiment['compound']
    response_text = ""
    context_out = ""
    if any(word in msg for word in ["yes", "yeah", "ok", "sure"]) and context == "suggest_activity":
        response_text = "Awesome! Here's a guided breathing routine you can try: ✨ 4-7-8 Breathing: Inhale for 4 seconds, hold for 7, and exhale for 8. Repeat this 4 times."
        context_out = ""
    elif compound_score >= 0.5:
        response_text = "That's wonderful to hear! I'm so happy for you. What's making you feel this way?"
    elif compound_score <= -0.5:
        response_text = "I'm so sorry you're feeling that way. It's okay to not be okay. I'm here to listen, or I can suggest a calming activity."
        context_out = "suggest_activity"
    elif any(word in msg for word in ["breathing exercise", "breathing routine", "breathing"]):
        response_text = "Here's a simple one you can try:\n✨ Box Breathing: Inhale for 4 seconds, hold for 4, exhale for 4, and hold for 4. Repeat a few times to calm your nerves."
    elif any(word in msg for word in ["suggest", "what can i do", "advice"]):
        if any(word in msg for word in ["stress", "anxious", "pressure"]):
            response_text = "Stress can be tough. Try taking a short walk outside or listening to some calming music. Would you like a guided meditation?"
            context_out = "suggest_activity"
        elif any(word in msg for word in ["depress", "sad", "down"]):
            response_text = "When you're feeling down, sometimes a little self-care helps. How about journaling your thoughts or calling a friend? I'm here to listen too."
            context_out = "suggest_activity"
        else:
            response_text = "I can suggest some things. Are you looking for ways to relax, destress, or stay motivated?"
            context_out = "suggest_activity"
    elif compound_score < 0:
        response_text = "I hear you. Sometimes talking about it can help. I'm here to listen."
    elif any(word in msg for word in ["pressure", "tired", "work"]):
        response_text = "I understand that feeling. It's important to take breaks. Have you considered taking a few minutes just for yourself?"
    else:
        response_text = "I'm here to listen. Tell me more about what's on your mind."
    if lang != 'en' and lang != 'en-IN':
        try:
            translated_text = gs.translate(response_text, lang[:2])
            response_text = translated_text
        except Exception as e:
            print(f"Translation failed: {e}")
            pass
    return jsonify({"response": response_text, "context": context_out})

@app.route("/upload_wearable_csv", methods=["POST"])
def upload_wearable_csv():
    file = request.files.get("file")
    username = request.form.get("username")
    if not file or not username:
        return jsonify({"error": "No file or username provided"}), 400
    try:
        df = pd.read_csv(io.StringIO(file.stream.read().decode('utf-8')))
        df.columns = df.columns.str.strip()
        steps = df["Step count"].sum()
        avg_heart_rate = df["Average heart rate (bpm)"].mean(skipna=True)
        sleep_hours = len(df[df["Average heart rate (bpm)"].isna()]) * 0.25
        if avg_heart_rate > 100:
            stress_level = "High 😟"
        elif avg_heart_rate > 80:
            stress_level = "Moderate 😐"
        else:
            stress_level = "Low 😊"
        wearable_data = {
            "steps": int(steps),
            "avg_heart_rate": round(avg_heart_rate, 2) if not pd.isna(avg_heart_rate) else "N/A",
            "sleep_hours": round(sleep_hours, 1),
            "stress_level": stress_level
        }
        save_wearable(username, wearable_data)
        return jsonify(wearable_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/counselors_data", methods=["GET"])
def get_counselors():
    counselors_data = [
        {
            "id": 1,
            "name": "Dr. Emily Carter",
            "specialty": "Stress & Anxiety",
            "bio": "A compassionate psychologist with 10+ years of experience in cognitive behavioral therapy (CBT).",
            "patients": 185,
            "rating": 4.8,
            "reviews": [
                {"user": "Alex", "text": "Dr. Carter helped me manage my work stress. Highly recommended!"},
                {"user": "Sarah", "text": "Her sessions are so calming and insightful. I feel much better."},
            ]
        },
        {
            "id": 2,
            "name": "Mr. David Chen",
            "specialty": "Depression & Life Transitions",
            "bio": "Specializing in helping individuals navigate life's challenges with a focus on mindfulness.",
            "patients": 92,
            "rating": 4.5,
            "reviews": [
                {"user": "Mike", "text": "Mr. Chen is an excellent listener. He provided me with practical tools."},
                {"user": "Jessica", "text": "He helped me through a tough period. Very empathetic."},
            ]
        },
        {
            "id": 3,
            "name": "Ms. Linda Ramirez",
            "specialty": "Grief & Trauma",
            "bio": "Dedicated to creating a safe space for healing from past traumas and loss.",
            "patients": 210,
            "rating": 4.9,
            "reviews": [
                {"user": "Chris", "text": "I can't thank Ms. Ramirez enough. She guided me through my grief journey."},
                {"user": "Megan", "text": "Kind, patient, and incredibly supportive. A true professional."},
            ]
        }
    ]
    return jsonify(counselors_data)

@app.route("/profile/<username>", methods=["GET"])
def get_user_profile(username):
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({"error": "User not found"}), 404
    mood_history = json.loads(user.mood_history or "[]")
    wearable_history = json.loads(user.wearable_history or "[]")
    stress_data_for_graph = {}
    for entry in wearable_history:
        date = entry.get("date", pd.to_datetime('today').strftime('%Y-%m-%d'))
        stress_score = 0
        if "High" in entry.get("stress_level", ""):
            stress_score = 3
        elif "Moderate" in entry.get("stress_level", ""):
            stress_score = 2
        elif "Low" in entry.get("stress_level", ""):
            stress_score = 1
        stress_data_for_graph[date] = stress_score
    return jsonify({
        "username": user.username,
        "mood_history": mood_history,
        "wearable_history": wearable_history,
        "stress_graph_data": stress_data_for_graph
    })

if __name__ == "__main__":
    app.run(debug=True)