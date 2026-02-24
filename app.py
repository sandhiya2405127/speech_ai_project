from firebase_connect import ref
from database import init_db, save_report
from flask import Flask, render_template, request, jsonify, send_file
import whisper
import os
from summarize_text import summarize_text
from generate_pdf import create_pdf
from clean_text import clean_text
from dotenv import load_dotenv
from deep_translator import GoogleTranslator

import smtplib
from email.message import EmailMessage

load_dotenv()

app = Flask(__name__)
init_db()

UPLOAD_FOLDER = "static/recordings"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Increase upload limit to 500MB for long meetings
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024

# Load Whisper model
model = whisper.load_model("tiny")

@app.route("/")
def index():
    return render_template("index.html")

# -------------------- RECORD & PROCESS AUDIO --------------------
@app.route("/record", methods=["POST"])
def record():
    audio = request.files["audio"]
    audio_path = os.path.join(UPLOAD_FOLDER, "recorded.wav")
    audio.save(audio_path)

    try:
        result = model.transcribe(audio_path)
        text = result["text"]

        cleaned_text = clean_text(text)
        summary = summarize_text(cleaned_text)

        print("Saving data to database...")
        save_report(cleaned_text, summary)
        print("Data saved successfully!")

        # Default PDF in English
        create_pdf(summary, "seminar_report.pdf")

        return jsonify({
            "text": cleaned_text,
            "summary": summary
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------- TRANSLATE + GENERATE PDF --------------------
@app.route("/translate", methods=["POST"])
def translate_summary():
    data = request.get_json()

    summary = data.get("summary")
    target_lang = data.get("language")

    if not summary or not target_lang:
        return jsonify({"error": "Summary and language required"}), 400

    try:
        translated_text = GoogleTranslator(
            source="auto",
            target=target_lang
        ).translate(summary)

        # 🔥 Generate PDF in selected language
        create_pdf(translated_text, "seminar_report.pdf")

        return jsonify({
            "translated_summary": translated_text
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------- DOWNLOAD PDF --------------------
@app.route("/download")
def download():
    return send_file("seminar_report.pdf", as_attachment=True)

# -------------------- SEND EMAIL --------------------
@app.route("/send-email", methods=["POST"])
def send_email_route():
    data = request.get_json()

    recipient_email = data.get("email")
    summary_text = data.get("summary", "Please find the attached report.")

    if not recipient_email:
        return jsonify({"error": "Email is required"}), 400

    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")

    if not sender_email or not sender_password:
        return jsonify({"error": "Email credentials not configured"}), 500

    if not os.path.exists("seminar_report.pdf"):
        return jsonify({"error": "PDF not found"}), 400

    try:
        msg = EmailMessage()
        msg["Subject"] = "Your Smart Speech Summary"
        msg["From"] = sender_email
        msg["To"] = recipient_email
        msg.set_content(summary_text)

        with open("seminar_report.pdf", "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename="seminar_report.pdf"
            )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, sender_password)
            smtp.send_message(msg)

        return jsonify({"message": "Email sent successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------- ERROR HANDLERS --------------------
@app.errorhandler(404)
def not_found_error(error):
    return jsonify({"error": "404 Not Found"}), 404

@app.errorhandler(405)
def method_not_allowed_error(error):
    return jsonify({"error": "405 Method Not Allowed"}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "500 Internal Server Error"}), 500

# -------------------- RUN APP --------------------
if __name__ == "__main__":
    app.run(debug=False)
