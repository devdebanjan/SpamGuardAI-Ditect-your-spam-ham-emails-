import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def get_credentials():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return creds

def get_inbox_emails(max_results: int = 20):
    creds = get_credentials()
    emails = []

    try:
        service = build("gmail", "v1", credentials=creds)
        results = service.users().messages().list(
            userId="me",
            labelIds=["INBOX"],
            maxResults=max_results
        ).execute()

        messages = results.get("messages", [])

        for message in messages:
            msg = service.users().messages().get(
                userId="me",
                id=message["id"],
                format="metadata",                              # faster than full
                metadataHeaders=["Subject", "From", "Date"]    # only fetch what you need
            ).execute()

            headers = msg.get("payload", {}).get("headers", [])
            header_map = {h["name"]: h["value"] for h in headers}

            emails.append({
                "id": message["id"],
                "subject": header_map.get("Subject", "(no subject)"),
                "from": header_map.get("From", "Unknown"),
                "date": header_map.get("Date", ""),
                "snippet": msg.get("snippet", "")
            })

    except HttpError as error:
        print(f"Gmail API error: {error}")

    return emails