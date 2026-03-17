from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from gmail_client import get_inbox_emails

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",  # some browsers use this
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/emails")
def fetch_emails():
    emails = get_inbox_emails(max_results=50)
    return {"emails": emails}
