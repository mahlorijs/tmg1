"""TMG Quality Services website, served with Flask and Jinja templates."""

from __future__ import annotations

import json
import logging
import os
import re
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)
ENQUIRY_FILE = INSTANCE_DIR / "enquiries.jsonl"

log = logging.getLogger(__name__)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "change-me-before-deploying"),
    SEND_FILE_MAX_AGE_DEFAULT=60 * 60 * 24 * 7,
    MAX_CONTENT_LENGTH=64 * 1024,
)

WHATSAPP_NUMBER = "27827117328"

SITE = {
    "name": "TMG Quality Services",
    "full_name": "Training, Management and General Quality Services",
    "email": "tmgqserv@yahoo.com",
    "phone": "082 711 7328",
    "address": (
        "Stoney Ridge Office Park, Unit 7, Block B, Corner Witkoppen and "
        "Waterford Place, Paulshof, Johannesburg, Gauteng, 2021"
    ),
    "whatsapp_url": f"https://wa.me/{WHATSAPP_NUMBER}",
    "accreditation": "ETDPS 1249",
    "registration": "2015/072422/07",
}

NAV = [
    ("index", "Home"),
    ("about", "About"),
    ("services", "Services"),
    ("programmes", "Programmes"),
    ("experience", "Experience"),
    ("gallery", "Gallery"),
    ("contact", "Contact"),
]

SOCIALS = [
    ("Facebook", "https://www.facebook.com/"),
    ("Instagram", "https://www.instagram.com/"),
    ("LinkedIn", "https://www.linkedin.com/"),
    ("YouTube", "https://www.youtube.com/"),
]

ENQUIRY_NEEDS = [
    "A skills programme",
    "A full qualification",
    "A customised programme",
    "Project management of a training programme",
    "Sign Language training",
    "Partnership or other",
]

STATS = [
    {"value": 2006, "suffix": "", "label": "Year founded", "plain": True},
    {"value": 2700, "suffix": "+", "label": "Learners on our client list", "plain": False},
    {"value": 100, "suffix": "%", "label": "Black owned", "plain": False},
]

WHY = [
    {"icon": "award", "title": "Established experience",
     "text": "Operating since 2006, with projects delivered for SETAs, government departments, "
             "municipalities and the private sector."},
    {"icon": "shield", "title": "Accredited and registered",
     "text": "Accredited under ETDPS 1249 and registered as a company under 2015/072422/07."},
    {"icon": "spark", "title": "Customised learning",
     "text": "Learners are profiled before the course and material is adapted to the group. "
             "Unit standards can be packaged to suit individual and organisational needs."},
    {"icon": "target", "title": "Quality-driven delivery",
     "text": "Learners are pre-assessed, and credits are awarded at the end of every phase, "
             "not only at the end of the programme."},
    {"icon": "hand", "title": "Inclusive learning",
     "text": "Sign Language training and inclusive education expertise that widens access to "
             "skills development for the Deaf community."},
    {"icon": "users", "title": "Transformation-focused",
     "text": "A 100% black-owned training provider committed to skills development and lifelong learning."},
]

STEPS = [
    ("Profile", "Learners are profiled and pre-assessed before the programme starts."),
    ("Customise", "Material and unit standard packages are tailored to the group or organisation."),
    ("Deliver", "Training is delivered by experienced, suitably qualified facilitators and project team members."),
    ("Support", "Learners who need extra guidance are identified early and supported."),
    ("Certify", "Credits are awarded per phase, and results are uploaded to the relevant ETQA database."),
]

# (start seconds, text). Each cue ends where the next one starts; the last ends at 30 s.
WELCOME_CUES = [
    (0, "Welcome to TMG Quality Services."),
    (5, "Since 2006, we have designed and delivered accredited learning programmes."),
    (10, "They open doors for learners, communities and organisations."),
    (15, "Whether you are a SETA, a government department, an employer or an individual learner,"),
    (20, "we would welcome the chance to work with you."),
    (25, "Explore our programmes, or contact us to start a conversation."),
]
WELCOME_END = 30

HIGHLIGHTS = [
    ("2007", "ABET programme for 400 learners for the City of Johannesburg and the ETDP SETA."),
    ("2008", "ABET programme for 1,000 learners for the Department of Labour (NSF project)."),
    ("2014", "Sign Language training for the Department of Education (Mpumalanga)."),
    ("2018", "Sign Language training for 264 learners for SASSETA."),
    ("2021", "ECD practitioner certification and a further 200 SASL learners."),
]

MILESTONES = [
    ("2006", "TMG Quality Services is established."),
    ("2007", "ABET programme for 400 learners for the City of Johannesburg and the ETDP SETA."),
    ("2008", "ABET programme for 1,000 learners for the Department of Labour (NSF project)."),
    ("2014", "Sign Language training for the Department of Education (Mpumalanga)."),
    ("2018", "Sign Language training for 264 learners for SASSETA."),
    ("2021", "ECD practitioner certification and a further 200 SASL learners."),
]

SERVICE_AREAS = [
    ("ABET (Levels 1 and 2)", 2, 1400),
    ("Sign Language training", 4, 840),
    ("Facilitation, mentoring and coaching", 1, 239),
    ("Customer care", 1, 200),
    ("Assessment and certification of ECD practitioners", 1, 200),
    ("Assessor and moderator training", 2, 73),
    ("National Certificate: ODETDP (NQF 5)", 2, 60),
    ("Higher Education and Training Certificate: Development Practice", 1, 40),
]

PARTNERS = [
    "SASSETA",
    "Services SETA",
    "Local Government SETA",
    "ETDP SETA",
    "Department of Education (Mpumalanga)",
    "Department of Health",
    "Department of Social Development",
    "Department of Labour",
    "South African Police Service",
    "City of Johannesburg",
    "British American Tobacco",
]

SKILLS_PROGRAMMES = [
    ("Local Economic Development: Fundamental", "5 days", 20),
    ("Local Economic Development: Advanced", "6 days", 26),
    ("HIV/AIDS Training", "3 days", 12),
    ("Project Management", "5 days", 19),
    ("Ethical Training", "1 day", 4),
    ("Conflict Management", "1 day", 8),
    ("Basic Human Resources", "3 days", 16),
]

QUALIFICATIONS = [
    ("Further Education and Training Certificate: Early Childhood Development", 4, 140, "12 months"),
    ("National Diploma: Early Childhood Development", 5, 240, "14 months"),
    ("Higher Education and Training Certificate: Development Practice (Community Development)", 5, 120, "12 months"),
    ("National Certificate: Occupationally Directed Education, Training and Development Practices", 5, 120, "12 months"),
    ("National Diploma: Occupationally Directed Education, Training and Development Practices", 5, 240, "24 months"),
    ("National Certificate: Inclusive Education", 5, 140, "12 months"),
    ("National Certificate: Occupationally Directed Education, Training and Development Practices", 6, 145, "12 months"),
    ("Further Education and Training Certificate: Community Development", 4, 125, "12 months"),
    ("Further Education and Training Certificate: Youth Development", 4, 146, "12 months"),
]

SERVICE_CARDS = [
    {"icon": "book", "title": "Implementation of training programmes",
     "front": "Credit-bearing skills programmes built on registered unit standards.",
     "back": ["Programmes aligned to registered unit standards",
              "Full qualifications planned for employed and unemployed learners",
              "Learner profiling and customised learning material",
              "Pre-assessment and extra support where learners need it"]},
    {"icon": "clipboard", "title": "Project management of training programmes",
     "front": "Planned, delivered and reported on from start to finish.",
     "back": ["Project plans for full roll-out",
              "Quality measures that reduce the risks common to qualification delivery",
              "Reporting and upload of learner results to the relevant ETQA database"]},
    {"icon": "spark", "title": "Customised training",
     "front": "Unit standards packaged to suit your organisation.",
     "back": ["Learners are profiled before the course starts",
              "Material is adapted to the group",
              "Programme length follows the credits awarded"]},
    {"icon": "hand", "title": "Sign Language training",
     "front": "SASL training and inclusive education expertise.",
     "back": ["TMG has delivered Sign Language training for SASSETA, the South African Police Service "
              "and the Department of Education (Mpumalanga)",
              "SASL is recognised as South Africa's twelfth official language"]},
]

EXPERTISE = [
    "Local Economic Development", "HIV/AIDS awareness", "Project management", "Ethics",
    "Conflict management", "Human resources", "Early Childhood Development", "Community development",
    "ODETDP", "Inclusive education", "South African Sign Language (SASL)",
    "Facilitation, mentoring and coaching", "Assessor and moderator training", "Customer care",
]

VALUES = [
    "Professionalism in management", "Adherence to government principles",
    "Protection of client information", "Protection of staff information",
    "High-quality service delivery", "Transparency and fairness", "Zero tolerance for corruption",
]

OBJECTIVES = [
    "Create an environment with minimal barriers to learning.",
    "Use highly experienced and skilled human resources.",
    "Initiate and maintain strategic partnerships for effective and efficient delivery of projects of any size.",
    "Equip learners with skills and knowledge to access quality jobs and employment opportunities.",
    "Enable learners to progress and access further learning at any stage of their lives.",
    "Recognise the diverse life experiences of all our learners.",
    "Prioritise quality training through regular and detailed research and analysis.",
    "Manage projects successfully with suitably qualified project team members.",
    "Provide customised programmes and services for individuals and communities.",
]

# Gallery: photos are not shown yet. Each tile is a branded placeholder until approved photos arrive.
GALLERY_TILES = [
    {"cat": "classes", "tone": "a", "icon": "book", "label": "Classroom training"},
    {"cat": "classes", "tone": "b", "icon": "users", "label": "Facilitation session"},
    {"cat": "learners", "tone": "c", "icon": "award", "label": "Learner graduation"},
    {"cat": "learners", "tone": "d", "icon": "hand", "label": "Sign Language session"},
    {"cat": "events", "tone": "e", "icon": "globe", "label": "Community learning"},
    {"cat": "events", "tone": "f", "icon": "target", "label": "Assessment day"},
    {"cat": "partners", "tone": "a", "icon": "shield", "label": "Partner projects"},
    {"cat": "office", "tone": "b", "icon": "pin", "label": "Our office"},
]
GALLERY_FILTERS = [("all", "All"), ("classes", "Classes"), ("learners", "Learners"),
                   ("events", "Events"), ("partners", "Partners"), ("office", "Office")]

ENQUIRY_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+ ()\-]{7,20}$")


def page(title: str, description: str, body_class: str = "") -> dict:
    return {"title": title, "description": description, "body_class": body_class}


@app.context_processor
def inject_globals():
    return {
        "nav": NAV,
        "site": SITE,
        "socials": SOCIALS,
        "current": request.endpoint,
        "current_year": datetime.now().year,
    }


@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    return response


@app.route("/")
def index():
    return render_template(
        "index.html",
        page=page("Accredited training since 2006",
                  "TMG Quality Services designs and delivers accredited learning programmes for SETAs, "
                  "government, municipalities, employers and communities."),
        stats=STATS, why=WHY, steps=STEPS, cues=WELCOME_CUES, cue_end=WELCOME_END,
        highlights=HIGHLIGHTS[:3], partners=PARTNERS[:6],
    )


@app.route("/about")
def about():
    return render_template(
        "about.html",
        page=page("About us", "About TMG Quality Services: founded in 2006, 100% black owned, "
                  "with our vision, mission, values and strategic objectives."),
        values=VALUES, objectives=OBJECTIVES,
    )


@app.route("/services")
def services():
    return render_template(
        "services.html",
        page=page("Services", "Training delivery and project management, customised training and "
                  "Sign Language training from TMG Quality Services."),
        cards=SERVICE_CARDS, expertise=EXPERTISE,
    )


@app.route("/programmes")
def programmes():
    return render_template(
        "programmes.html",
        page=page("Programmes", "Accredited skills programmes and full qualifications from TMG Quality "
                  "Services, aligned to registered unit standards."),
        skills=SKILLS_PROGRAMMES, quals=QUALIFICATIONS,
    )


@app.route("/experience")
def experience():
    return render_template(
        "experience.html",
        page=page("Experience", "Our track record: milestones, learners served and the organisations "
                  "TMG has trained."),
        milestones=MILESTONES, areas=SERVICE_AREAS, partners=PARTNERS, highlights=HIGHLIGHTS,
    )


@app.route("/gallery")
def gallery():
    return render_template(
        "gallery.html",
        page=page("Gallery", "Learning in focus at TMG Quality Services."),
        tiles=GALLERY_TILES, filters=GALLERY_FILTERS,
    )


@app.route("/privacy")
def privacy():
    return render_template(
        "privacy.html",
        page=page("Privacy notice", "How TMG Quality Services handles personal information under POPIA."),
    )


def validate_enquiry(values: dict, consent: bool) -> dict:
    errors = {}
    if not values["name"] or len(values["name"]) > 120:
        errors["name"] = "Enter your full name (up to 120 characters)."
    if len(values["organisation"]) > 120:
        errors["organisation"] = "Keep the organisation name under 120 characters."
    if not ENQUIRY_EMAIL_RE.match(values["email"]) or len(values["email"]) > 254:
        errors["email"] = "Enter a valid email address."
    if values["phone"] and not PHONE_RE.match(values["phone"]):
        errors["phone"] = "Enter a valid phone number."
    if values["need"] not in ENQUIRY_NEEDS:
        errors["need"] = "Choose what you need."
    if not 10 <= len(values["details"]) <= 2000:
        errors["details"] = "Give us a few details (10 to 2,000 characters)."
    if not consent:
        errors["consent"] = "Please agree before sending."
    return errors


def save_enquiry(values: dict) -> None:
    record = {"received": datetime.now(timezone.utc).isoformat(timespec="seconds"), **values}
    with ENQUIRY_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    send_enquiry_email(record)


def send_enquiry_email(record: dict) -> None:
    """Send the enquiry by email when SMTP settings are present; otherwise it is only saved."""
    host = os.environ.get("SMTP_HOST")
    if not host:
        return
    msg = EmailMessage()
    msg["Subject"] = f"New TMG website enquiry from {record['name']}"
    msg["From"] = os.environ.get("SMTP_FROM", SITE["email"])
    msg["To"] = os.environ.get("ENQUIRY_TO", SITE["email"])
    msg["Reply-To"] = record["email"]
    body = "\n".join(f"{k}: {v}" for k, v in record.items() if k != "received")
    msg.set_content(body)
    try:
        with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=15) as smtp:
            smtp.starttls()
            if os.environ.get("SMTP_USER"):
                smtp.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASSWORD", ""))
            smtp.send_message(msg)
    except (OSError, smtplib.SMTPException):
        log.exception("Could not send enquiry email; it is saved in %s", ENQUIRY_FILE)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    values = {"name": "", "organisation": "", "email": "", "phone": "", "need": "", "details": ""}
    errors: dict = {}
    consent = False
    if request.method == "POST":
        # Honeypot: real visitors never fill this hidden field.
        if request.form.get("website"):
            return redirect(url_for("contact"))
        values = {k: request.form.get(k, "").strip() for k in values}
        consent = request.form.get("consent") == "yes"
        errors = validate_enquiry(values, consent)
        if not errors:
            save_enquiry(values)
            flash("Thank you. We have received your enquiry and will respond soon.", "success")
            return redirect(url_for("contact"))
        flash("Please correct the highlighted fields and try again.", "error")
    status = 400 if errors else 200
    return render_template(
        "contact.html",
        page=page("Contact", "Contact TMG Quality Services in Paulshof, Johannesburg, to discuss training "
                  "and skills development."),
        values=values, errors=errors, needs=ENQUIRY_NEEDS, consent=consent,
    ), status


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", page=page("Page not found", "This page could not be found.")), 404


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", "5000")))
