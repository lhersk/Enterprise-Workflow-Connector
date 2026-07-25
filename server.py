"""
Enterprise Workflow Connector

Receives a form submission webhook, creates a Trello card, and posts a
Slack notification summarizing the new request.

Run with: python server.py
"""

import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

TRELLO_API_KEY = os.getenv("TRELLO_API_KEY")
TRELLO_TOKEN = os.getenv("TRELLO_TOKEN")
TRELLO_LIST_ID = os.getenv("TRELLO_LIST_ID")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")


def create_trello_card(title, description):
    url = "https://api.trello.com/1/cards"
    params = {
        "key": TRELLO_API_KEY,
        "token": TRELLO_TOKEN,
        "idList": TRELLO_LIST_ID,
        "name": title,
        "desc": description,
    }
    response = requests.post(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def post_slack_message(text):
    if not SLACK_WEBHOOK_URL:
        print("No SLACK_WEBHOOK_URL set, skipping Slack notification.")
        return
    response = requests.post(SLACK_WEBHOOK_URL, json={"text": text}, timeout=10)
    response.raise_for_status()


@app.route("/webhook/form-submit", methods=["POST"])
def handle_form_submit():
    payload = request.get_json(force=True)

    # Expecting something like: {"name": "...", "request_type": "...", "details": "..."}
    name = payload.get("name", "Unknown submitter")
    request_type = payload.get("request_type", "General request")
    details = payload.get("details", "")

    title = f"{request_type} — {name}"
    description = f"Submitted by: {name}\nType: {request_type}\nDetails: {details}"

    try:
        card = create_trello_card(title, description)
        card_url = card.get("shortUrl", "")
    except requests.HTTPError as e:
        return jsonify({"status": "error", "step": "trello", "message": str(e)}), 500

    try:
        post_slack_message(f"New intake request: *{title}*\n{card_url}")
    except requests.HTTPError as e:
        return jsonify({"status": "partial", "step": "slack", "message": str(e),
                         "trello_card": card_url}), 207

    return jsonify({"status": "ok", "trello_card": card_url})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
