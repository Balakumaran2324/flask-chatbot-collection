import os
import re

from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

COMPANIES = ["Company A", "Company B", "Company C"]
SERVICES = ["Sales", "Enquiry", "Other"]

# store user session (simple version, cleared when the server restarts)
sessions = {}


@app.route("/")
def home():
    return render_template("index.html")


def reply(text, options=None):
    return jsonify({"response": text, "options": options or []})


def pick(message, choices):
    """Match a typed or clicked choice, ignoring upper/lower case."""
    return next((c for c in choices if c.lower() == message.lower()), None)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return reply("Something went wrong. Please refresh the page."), 400

    user_id = str(data.get("user_id", "default"))
    message = str(data.get("message", "")).strip()

    # first visit or restart
    if user_id not in sessions or message.lower() == "restart":
        sessions[user_id] = {"step": "company"}
        return reply("👋 Welcome! Which company do you need?", COMPANIES)

    s = sessions[user_id]
    step = s["step"]

    if step == "company":
        choice = pick(message, COMPANIES)
        if not choice:
            return reply("Please choose one of these companies.", COMPANIES)
        s.update(company=choice, step="service")
        return reply(f"You selected {choice}. What do you need?", SERVICES)

    if step == "service":
        choice = pick(message, SERVICES)
        if not choice:
            return reply("Please choose one of these.", SERVICES)
        s.update(service=choice, step="name")
        return reply("Please enter your name:")

    if step == "name":
        if len(message) < 2:
            return reply("Please enter your full name.")
        s.update(name=message, step="email")
        return reply(f"Thanks, {message}. Enter your email:")

    if step == "email":
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", message):
            return reply("That email doesn't look right. Example: name@gmail.com")
        s.update(email=message, step="phone")
        return reply("Enter your 10-digit phone number:")

    if step == "phone":
        phone = re.sub(r"[\s-]", "", message)
        if not re.fullmatch(r"(\+91)?[0-9]{10}", phone):
            return reply("Please enter a valid 10-digit phone number.")
        s.update(phone=phone, step="done")
        return reply(
            "✅ Thank you! We will contact you soon.\n\n"
            f"Company: {s['company']}\nNeed: {s['service']}\n"
            f"Name: {s['name']}\nEmail: {s['email']}\nPhone: {phone}",
            ["Restart"],
        )

    return reply("This chat is complete. Tap Restart to begin again.", ["Restart"])


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
