
import json
import requests

from google_auth_oauthlib.flow import InstalledAppFlow
from core.google_calendar import (
    CREDENTIALS_FILE,
    TOKEN_FILE,
    SCOPES
)

print("Starting fresh Google authorization...")

flow = InstalledAppFlow.from_client_secrets_file(
    str(CREDENTIALS_FILE),
    SCOPES
)

credentials = flow.run_local_server(
    port=0,
    prompt="consent",
    access_type="offline",
    include_granted_scopes="false"
)

TOKEN_FILE.write_text(credentials.to_json())

response = requests.get(
    "https://oauth2.googleapis.com/tokeninfo",
    params={"access_token": credentials.token},
    timeout=15
)

print("\nACTUAL GOOGLE PERMISSIONS")
print("=" * 40)

if response.status_code == 200:
    scopes = response.json().get("scope", "").split()

    for scope in scopes:
        print(scope)
else:
    print("Token verification failed:", response.status_code)

print("\nAuthorization test complete.")
