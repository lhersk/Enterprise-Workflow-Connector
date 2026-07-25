// Paste this into Extensions > Apps Script on the Google Sheet linked to
// your Google Form. Set a trigger so onFormSubmit runs on form submission.

const WEBHOOK_URL = "https://your-server-url.example.com/webhook/form-submit";

function onFormSubmit(e) {
  const responses = e.namedValues;

  // Adjust these keys to match your actual form question titles.
  const payload = {
    name: getValue(responses, "Name"),
    request_type: getValue(responses, "Request Type"),
    details: getValue(responses, "Details"),
  };

  const options = {
    method: "post",
    contentType: "application/json",
    payload: JSON.stringify(payload),
    muteHttpExceptions: true,
  };

  UrlFetchApp.fetch(WEBHOOK_URL, options);
}

function getValue(namedValues, key) {
  return namedValues[key] ? namedValues[key][0] : "";
}
