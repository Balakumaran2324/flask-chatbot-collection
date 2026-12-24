import os
import re

from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

MENU = ["Price", "Jobs", "Booking"]

# (keywords, reply, link)
INTENTS = [
    (["price", "prices", "pricing", "cost", "fee", "fees"],
     "Our plans start from ₹999. Want details?", None),
    (["job", "jobs", "career", "careers", "vacancy", "vacancies", "hiring"],
     "We are hiring! See our open roles.", {"text": "View careers", "url": "/careers"}),
    (["ticket", "tickets", "book", "booking"],
     "You can book your tickets online.", {"text": "Book tickets", "url": "/booking"}),
    (["thanks", "thank you"],
     "You're welcome 😊", None),
    (["hello", "hi", "hey", "help", "menu"],
     "Hi 👋 I can help with price, jobs and ticket booking. What do you need?", None),
]


def chatbot_response(user_msg):
    msg = user_msg.lower()

    for words, reply, link in INTENTS:
        # \b matches whole words only, so "this" is not read as "hi"
        if any(re.search(rf"\b{re.escape(w)}\b", msg) for w in words):
            return reply, link

    return "Sorry, I didn't get that. Choose one of the options below.", None


@app.route("/")
def home():
    return render_template("index.html", menu=MENU)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    user_msg = data.get("message") if isinstance(data, dict) else None

    if not isinstance(user_msg, str) or not user_msg.strip():
        return jsonify({"response": "Please type a message.", "link": None}), 400

    reply, link = chatbot_response(user_msg[:500])
    return jsonify({"response": reply, "link": link})


if __name__ == "__main__":
    # Debug mode only when you ask for it: FLASK_DEBUG=1
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
