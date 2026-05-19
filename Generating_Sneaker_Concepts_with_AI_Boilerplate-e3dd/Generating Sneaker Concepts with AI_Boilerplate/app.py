"""
╔══════════════════════════════════════════════════════════════╗
║  LESSON 2 — Generating Sneaker Concepts with AI              ║
╚══════════════════════════════════════════════════════════════╝

GOAL: Connect Groq LLaMA 3 to generate a full sneaker concept
      JSON when the form is submitted. No captcha yet.

YOUR TASKS (app.py):
  1. Import Groq, create the client using GROQ_API_KEY from env
  2. Write DESIGN_PROMPT — a multi-line string with the JSON schema,
     using {style}, {primary_color}, {accent_color}, {material},
     {occasion}, {inspiration} placeholders
  3. Write generate_concept(prefs) — calls Groq, strips markdown
     fences, returns json.loads(raw)
  4. Add /generate POST route — calls get_prefs(), generate_concept(),
     returns jsonify({"success": True, "concept": ..., "prefs": ...})

YOUR TASKS (static/js/studio.js):
  5. Write collectPrefs() — returns object with all form values
  6. Write renderConcept(c) — populates result panel with concept data
  7. Wire Generate button — POST to /generate, call renderConcept on success

Run:  python app.py  →  http://localhost:5000/studio
"""

import os, json
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq
load_dotenv()
app = Flask(__name__)
app.secret_key = "sneaker-studio-dev-key"

HCAPTCHA_SITE_KEY = os.environ.get("HCAPTCHA_SITE_KEY", "")


# ── TODO 1: Import Groq and set up the client ─────────────────
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
HCAPTCHA_SITE_KEY = os.environ.get("HCAPTCHA_SITE_KEY","")
groq_client = Groq(api_key = GROQ_API_KEY) if GROQ_API_KEY else None

# ── TODO 2: Write DESIGN_PROMPT ───────────────────────────────
DESIGN_PROMPT = """You are an expert sneaker designer. Generate a detailed concept based on: Style: {style}, Primary Color: {primary_color}, Accent Color {accent_color}, Material: {material}, Occassion: {occasion}, Inspiration: {inspiration}

Respond with raw JSON only - no markdown, no explanation. {{name":" "2-4 word creative name, "tagline":"punchy tagline max 10 words","description":"2-3 scentence design description","materials":["mat1","mat2","mat3"], "colorways":[{{"name":"colorwayname","sole":"#hex","upper": "#hex", "accent":"#hex","lace":"#hex","toungue":"#hex"}}],"features":["feat1","feat2","feat3","feat4"],"solo_type":"sole tech description","target_audience":"who this is for", retail_price":"$XXX", "style_tags":["tag1","tag2","tag3"]}} Generate exactly 3 colorways: user colors first, then 2 creative variations. All hex codes must be valid #RRGGBB"""

# ── TODO 3: Write generate_concept(prefs) ─────────────────────


def get_prefs(data):
    fields = [("style","casual"),("primary_color","white"),("accent_color","black"),
              ("material","leather"),("occasion","everyday"),("inspiration","")]
    return {k: data.get(k, d) for k, d in fields}

def generate_concept(prefs):
    if not groq_client:
        raise RuntimeError("GROQ_API_KEY not set.")
    chat = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content":"Sneaker design expert. Pure JSON only."},{"role":"user", "content": DESIGN_PROMPT.format(**prefs)},
        ],
        temperature= 0.85, max_tokens = 1200,
    )
    raw = chat.choices{0}.message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"): raw = raw[4:]
    return json.loads(raw.strip().rstrip("```").strip())

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/studio")
def studio():
    return render_template("studio.html", hcaptcha_site_key=HCAPTCHA_SITE_KEY)

@app.route("/history")
def history():
    return render_template("history.html", designs=[])


# ── TODO 4: Add /generate POST route ─────────────────────────
@app.route("/generate", methods = ["POST"])
def generate():
    data = request.get_json(silent=True) or request.form
    prefs = get_prefs(data)
    try:
        concept = generate_concept(prefs)
    except json.JSONDecodeError as e:
        return jsonify({"error: fMalformed AI response: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"Concept generation failed:{e}"}), 500
    return jsonify({"sucess": True, "concept": concept,"prefs": prefs})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
