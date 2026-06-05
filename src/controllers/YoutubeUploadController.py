import os
import asyncio
import pickle
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_PATH          = "token.pickle"      
CLIENT_SECRETS_PATH = "client_secrets.json"


# --- Step 1: Authenticate and save credentials ---
def get_credentials():
    credentials = None

    # Load saved credentials if they exist
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "rb") as token:
            credentials = pickle.load(token)

    # Refresh if expired
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    # First time — run OAuth flow
    if not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            CLIENT_SECRETS_PATH, SCOPES
        )
        credentials = flow.run_local_server(port=0)

        # Save for next time
        with open(TOKEN_PATH, "wb") as token:
            pickle.dump(credentials, token)
        print("✅ Credentials saved to token.pickle")

    return credentials


# --- Step 2: Upload video ---
def upload_to_youtube(
    video_path: str,
    title: str,
    description: str,
    tags: list,
    privacy: str = "private"        # 👈 start private, review before publishing
) -> str:

    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    credentials = get_credentials()
    youtube     = build("youtube", "v3", credentials=credentials)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title"      : title[:100],     # YouTube title limit
                "description": description,
                "tags"       : tags[:15],        # YouTube tag limit
                "categoryId" : "27"              # 27 = Education
            },
            "status": {
                "privacyStatus": privacy
            }
        },
        media_body=MediaFileUpload(
            video_path,
            chunksize  = -1,
            resumable  = True
        )
    )

    response = request.execute()
    video_id = response.get("id")
    url      = f"https://www.youtube.com/watch?v={video_id}"
    print(f"✅ Video uploaded: {url}")
    return url


# --- Async wrapper for FastAPI ---
async def upload_to_youtube_async(
    video_path: str,
    title: str,
    description: str,
    tags: list,
    privacy: str = "private"
) -> str:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: upload_to_youtube(
            video_path  = video_path,
            title       = title,
            description = description,
            tags        = tags,
            privacy     = privacy
        )
    )