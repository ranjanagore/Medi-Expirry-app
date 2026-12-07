from flask import Flask, render_template, request, redirect, url_for, flash
from PIL import Image, ImageStat, UnidentifiedImageError
from pathlib import Path
from datetime import date, datetime
import sqlite3, json, uuid, os, re

BASE = Path(__file__).resolve().parent
UPLOAD_DIR = BASE / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
DB_PATH = BASE / "medicheck.db"
MAX_BYTES = 5 * 1024 * 1024
ALLOWED = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "development-key-change-before-deployment")
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES
MEDICINES = json.loads((BASE / "medicines.json").read_text(encoding="utf-8"))

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL, medicine_name TEXT, batch_number TEXT,
            reason TEXT NOT NULL, contact TEXT)""")

def lookup_medicine(query):
    q = re.sub(r"\\s+", " ", (query or "").strip()).lower()
    if not q:
        return None
    exact = next((m for m in MEDICINES if q in (m["name"].lower(), m["generic"].lower())), None)
    if exact:
        return exact
    return next((m for m in MEDICINES if q in m["name"].lower() or q in m["generic"].lower()), None)

def check_expiry(value):
    if not value:
        return "Not checked", "Enter the expiry date printed on the package."
    try:
        exp = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return "Date not recognised", "Use the date picker and verify the printed date."
    days = (exp - date.today()).days
    if days < 0:
        return "EXPIRED", f"The entered expiry date passed {abs(days)} day(s) ago. Do not use; ask a pharmacist about safe disposal."
    if days <= 30:
        return "EXPIRING SOON", f"The entered expiry date is {days} day(s) away. Ask a pharmacist before use."
    return "Date not near", f"The entered date is {days} day(s) away. Verify the printed date and storage conditions."

def inspect_image(path):
    """Basic image properties only; these cannot determine medicine authenticity."""
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            width, height = im.size
            im.thumbnail((400, 400))
            stats = ImageStat.Stat(im.convert("RGB"))
            return {"valid": True, "width": width, "height": height,
                    "brightness": round(sum(stats.mean)/3, 1),
                    "contrast": round(sum(stats.stddev)/3, 1),
                    "note": "Image received. Ensure medicine name, batch and expiry text are sharply visible."}
    except (UnidentifiedImageError, OSError, ValueError):
        return {"valid": False, "note": "The uploaded file could not be read as an image."}

@app.route("/")
def index():
    return render_template("index.html", medicine_count=len(MEDICINES))

@app.route("/check", methods=["POST"])
def check():
    name = request.form.get("medicine_name", "").strip()
    batch = request.form.get("batch_number", "").strip()
    expiry_status, expiry_message = check_expiry(request.form.get("expiry_date", ""))
    medicine = lookup_medicine(name) or {
        "name": name or "Not provided", "generic": "No catalogue match",
        "category": "Unverified",
        "common_use": "No matching entry in this demonstration catalogue.",
        "safety": "Do not identify or use a medicine based on this result. Ask a registered pharmacist."
    }
    image_result = None
    upload = request.files.get("medicine_image")
    if upload and upload.filename:
        ext = upload.filename.rsplit(".", 1)[-1].lower() if "." in upload.filename else ""
        if ext not in ALLOWED:
            flash("Please upload a JPG, PNG or WEBP image.", "error")
            return redirect(url_for("index"))
        path = UPLOAD_DIR / f"{uuid.uuid4().hex}.{ext}"
        upload.save(path)
        image_result = inspect_image(path)
    return render_template("result.html", medicine=medicine, batch=batch,
        expiry_status=expiry_status, expiry_message=expiry_message,
        image_result=image_result,
        verification="AUTHENTICITY NOT VERIFIED",
        verification_message="A photo or catalogue match cannot establish that a medicine is genuine. Ask a pharmacist to verify the batch with the manufacturer or authorised distributor.")

@app.route("/report", methods=["POST"])
def report():
    reason = request.form.get("reason", "").strip()[:1000]
    if not reason:
        flash("Please describe your concern.", "error")
        return redirect(url_for("index"))
    with connect_db() as conn:
        conn.execute("INSERT INTO reports(created_at,medicine_name,batch_number,reason,contact) VALUES(?,?,?,?,?)",
            (datetime.now().isoformat(timespec="seconds"),
             request.form.get("medicine_name","")[:120],
             request.form.get("batch_number","")[:80],
             reason, request.form.get("contact","")[:120]))
    flash("Demo report saved in the local database. No regulator or manufacturer was notified.", "success")
    return redirect(url_for("index"))

@app.route("/health")
def health():
    return {"status": "ok", "app": "MediCheck demo"}

@app.errorhandler(413)
def too_large(_):
    flash("Image exceeds the 5 MB upload limit.", "error")
    return redirect(url_for("index"))

init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
