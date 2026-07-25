# Enterprise Workflow Connector

A small webhook server that connects three tools that normally don't talk
to each other: a form submission triggers a task card creation, which
triggers a team notification. Integration in miniature.

**Flow:** Google Form submission -> this server -> creates a Trello card ->
posts a Slack notification.

## Why this project

This is the smallest possible version of what "enterprise technology
integration" actually means day to day: reducing a manual handoff between
systems that don't natively connect. This one happens to use Google Forms,
Trello, and Slack because they're free to set up, but the same pattern
(receive an event, transform it, push it to another system) is what most
real integration work looks like.

## How it works

1. A Google Form (e.g. an intake request form) is set up with a linked
   Google Sheet.
2. A short Google Apps Script (included below) fires on form submit and
   sends the response as JSON to this server's webhook endpoint.
3. `server.py` receives the POST request, creates a Trello card with the
   form details, and posts a summary message to a Slack channel via an
   incoming webhook.

## Setup

1. Create a `.env` file from `.env.example` and fill in:
   - `TRELLO_API_KEY`, `TRELLO_TOKEN`, `TRELLO_LIST_ID`
   - `SLACK_WEBHOOK_URL`
2. Install dependencies and run the server:
   ```bash
   pip install -r requirements.txt
   python server.py
   ```
3. In your Google Form's linked Sheet, go to Extensions > Apps Script and
   paste in `apps_script.js`, updating `WEBHOOK_URL` to point at your
   server (use a tool like ngrok to expose localhost while testing).
4. Set the Apps Script trigger to run `onFormSubmit` on form submission.

## Files

- `server.py` — Flask webhook receiver
- `apps_script.js` — Google Apps Script snippet for the form side
- `.env.example` — required environment variables
- `requirements.txt`

## Possible extensions

- Add retry logic if the Trello or Slack call fails
- Log every event to a simple SQLite database for an audit trail
- Swap Trello for Asana, Jira, or Notion depending on what you actually use
