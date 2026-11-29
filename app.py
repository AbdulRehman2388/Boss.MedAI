import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import html
import webbrowser
import threading

DISEASES = {
    "Common Cold": ["sneezing", "runny nose", "sore throat", "cough"],
    "Flu": ["fever", "cough", "body pain", "headache", "fatigue"],
    "Malaria": ["fever", "chills", "sweating", "headache", "body pain"],
    "Dengue": ["fever", "headache", "body pain", "joint pain", "rash"],
    "Pneumonia": ["fever", "cough", "chest pain", "breathlessness"]
}

def analyze(symptoms):
    entered = [s.strip().lower() for s in symptoms.split(",") if s.strip()]
    results = []

    for disease, disease_symptoms in DISEASES.items():
        matched = [
            s for s in disease_symptoms
            if any(s in entered_s or entered_s in s for entered_s in entered)
        ]

        score = round(len(matched) / len(disease_symptoms) * 100)

        if score:
            results.append((disease, score, matched))

    return sorted(results, key=lambda x: x[1], reverse=True)[:3]


def dashboard(content=""):
    return f"""
<!DOCTYPE html>
<html>
<head>
<title>Boss.MedAI Dashboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* {{box-sizing:border-box}}
body {{
    margin:0;
    font-family:Arial,sans-serif;
    background:#f3f6fb;
    color:#243047;
}}
.layout {{display:flex;min-height:100vh}}
.sidebar {{
    width:235px;
    background:#123b56;
    color:white;
    padding:25px 18px;
}}
.logo {{font-size:25px;font-weight:bold;margin-bottom:35px}}
.sidebar a {{
    display:block;
    color:#d9e9f2;
    text-decoration:none;
    padding:14px;
    margin:8px 0;
    border-radius:8px;
}}
.sidebar a:hover {{background:#23617d}}
.main {{flex:1;padding:30px;min-width:0}}
.topbar {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:12px;
    flex-wrap:wrap;
    margin-bottom:25px;
}}
.topbar h1 {{margin:0;font-size:27px}}
.cards {{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
    gap:18px;
}}
.card {{
    background:white;
    padding:22px;
    border-radius:12px;
    box-shadow:0 3px 12px #0000000a;
}}
.card h3 {{color:#718096;font-size:14px}}
.number {{font-size:27px;font-weight:bold;color:#087e8b}}
.panel {{
    background:white;
    margin-top:25px;
    padding:25px;
    border-radius:12px;
    box-shadow:0 3px 12px #0000000a;
}}
label {{display:block;margin:15px 0 7px;font-weight:bold}}
input,textarea {{
    width:100%;
    padding:13px;
    border:1px solid #d6deea;
    border-radius:7px;
    font-size:15px;
}}
button {{
    background:#087e8b;
    color:white;
    border:0;
    padding:13px 22px;
    margin-top:18px;
    border-radius:7px;
    cursor:pointer;
    font-size:15px;
}}
button:hover {{background:#05616b}}
.result {{
    background:#eef8f9;
    padding:15px;
    margin:12px 0;
    border-radius:8px;
}}
.warning {{
    background:#ffe8e8;
    padding:15px;
    border-radius:8px;
    color:#a00000;
}}
.small {{color:#718096;font-size:13px}}
@media(max-width:700px) {{
    .layout {{display:block}}
    .sidebar {{width:100%;padding:15px}}
    .logo {{margin-bottom:10px}}
    .main {{padding:18px}}
}}
</style>
</head>
<body>
<div class="layout">
    <aside class="sidebar">
        <div class="logo">✚ Boss.MedAI</div>
        <a href="/">🏠 Dashboard</a>
        <a href="#patient">👤 Patient Analysis</a>
        <a href="#results">📋 Reports</a>
        <a href="#about">ℹ About</a>
    </aside>

    <main class="main">
        <div class="topbar">
            <h1>Medical Dashboard</h1>
            <span>AI Medical Assistant</span>
        </div>

        <div class="cards">
            <div class="card">
                <h3>System Status</h3>
                <div class="number">Active</div>
            </div>
            <div class="card">
                <h3>Available Conditions</h3>
                <div class="number">05</div>
            </div>
            <div class="card">
                <h3>Analysis Engine</h3>
                <div class="number">Ready</div>
            </div>
        </div>

        <section class="panel" id="patient">
            <h2>Patient Symptom Analysis</h2>
            <p class="small">Enter patient information below.</p>

            <form method="POST" action="/analyze">
                <label>Patient Name</label>
                <input name="name" placeholder="Enter patient name">

                <label>Patient Age</label>
                <input name="age" type="number" min="1" max="120"
                       required placeholder="Enter age">

                <label>Symptoms</label>
                <textarea name="symptoms" rows="4" required
                placeholder="Example: fever, headache, cough"></textarea>

                <button type="submit">Analyze Symptoms</button>
            </form>
        </section>

        <section class="panel" id="results">
            <h2>Analysis Report</h2>
            {content if content else '<p class="small">Your analysis results will appear here.</p>'}
        </section>

        <section class="panel" id="about">
            <h3>About MedAI</h3>
            <p class="small">
            Educational prototype for symptom matching.
            It does not provide a diagnosis or treatment.
            </p>
        </section>

        <p class="small">
        Important: Match scores are not disease probabilities.
        Consult a qualified doctor. Seek emergency care for serious symptoms.
        </p>
    </main>
</div>
</body>
</html>
"""


class MedicalAssistant(BaseHTTPRequestHandler):

    def do_GET(self):
        response = dashboard()
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(response.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(length).decode("utf-8"))

        name = data.get("name", ["Not provided"])[0]
        age = data.get("age", [""])[0]
        symptoms = data.get("symptoms", [""])[0]

        results = analyze(symptoms)

        report = f"""
        <p><b>Patient:</b> {html.escape(name)}</p>
        <p><b>Age:</b> {html.escape(age)}</p>
        <p><b>Symptoms:</b> {html.escape(symptoms)}</p>
        """

        if any(flag in symptoms.lower() for flag in [
            "chest pain", "breathlessness", "difficulty breathing",
            "unconscious", "severe bleeding", "seizure"
        ]):
            report += """
            <div class="warning">
            <b>Urgent warning:</b> Seek immediate medical attention.
            Do not rely on this website.
            </div>
            """

        if results:
            for disease, score, matched in results:
                report += f"""
                <div class="result">
                    <h3>{html.escape(disease)}</h3>
                    <p>Symptom match score: <b>{score}%</b></p>
                    <p>Matched symptoms:
                    {html.escape(", ".join(matched))}</p>
                </div>
                """
        else:
            report += "<p>No matches found.</p>"

        report += """
        <p class="small">
        These matches are not a diagnosis or probability.
        Please consult a qualified healthcare professional.
        </p>
        <a href="/">Back to Dashboard</a>
        """

        response = dashboard(report)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(response.encode("utf-8"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))

    server = HTTPServer(
        ("0.0.0.0", port),
        MedicalAssistant
    )

    print(f"MedAI is running on port {port}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
        print("Server stopped.")