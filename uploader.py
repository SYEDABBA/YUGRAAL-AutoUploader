import os
import random
import requests
from groq import Groq
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials

# ================= CREDENTIALS FROM ENVIRONMENT =================
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
YT_REFRESH_TOKEN = os.environ.get("YT_REFRESH_TOKEN")
YT_CLIENT_ID = os.environ.get("YT_CLIENT_ID")
YT_CLIENT_SECRET = os.environ.get("YT_CLIENT_SECRET")
GD_REFRESH_TOKEN = os.environ.get("GD_REFRESH_TOKEN")

# Google Drive Folders IDs (Jo tumhare screenshot me hain, unka Drive Folder ID yahan dalo)
FOLDER_IDS = [
    "DRIVE_FOLDER_ID_1",  # Troll face Reels
    "DRIVE_FOLDER_ID_2",  # AI Reels
    "DRIVE_FOLDER_ID_3"   # Cartoon Story
]

# Initialize Groq
groq_client = Groq(api_key=GROQ_API_KEY)

# ================= 1. GET RANDOM VIDEO FROM GOOGLE DRIVE =================
def get_video_from_drive():
    creds = Credentials(None, refresh_token=GD_REFRESH_TOKEN, token_uri="https://oauth2.googleapis.com/token", client_id=YT_CLIENT_ID, client_secret=YT_CLIENT_SECRET)
    drive_service = build('drive', 'v3', credentials=creds)
    
    # Pick a random folder
    selected_folder = random.choice(FOLDER_IDS)
    
    # List files in that folder
    results = drive_service.files().list(
        q=f"'{selected_folder}' in parents and mimeType contains 'video/'",
        fields="files(id, name)"
    ).execute()
    
    items = results.get('files', [])
    if not items:
        return None, None
        
    random_video = random.choice(items)
    video_id = random_video['id']
    video_name = random_video['name']
    
    # Download file locally on GitHub server
    request = drive_service.files().get_media(fileId=video_id)
    video_path = "temp_video.mp4"
    with open(video_path, "wb") as f:
        f.write(request.execute())
        
    return video_path, video_name

# ================= 2. GENERATE SEO WITH GROQ =================
def generate_seo(video_name):
    prompt = f"Generate a trending YouTube Shorts SEO pack for a video named '{video_name}'. Format: TITLE: [title with #shorts] DESCRIPTION: [desc with hashtags] TAGS: [comma separated]"
    completion = groq_client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[{"role": "user", "content": prompt}]
    )
    return completion.choices[0].message.content

# ================= 3. UPLOAD TO YOUTUBE =================
def upload_to_youtube(video_path, seo_data):
    creds = Credentials(None, refresh_token=YT_REFRESH_TOKEN, token_uri="https://oauth2.googleapis.com/token", client_id=YT_CLIENT_ID, client_secret=YT_CLIENT_SECRET)
    youtube = build('youtube', 'v3', credentials=creds)
    
    # Parse SEO (Simple placeholder split)
    lines = seo_data.split('\n')
    title, description, tags = "Trending Short #shorts", "Auto Uploaded", ["shorts"]
    for line in lines:
        if "TITLE:" in line: title = line.replace("TITLE:", "").strip()
        if "DESCRIPTION:" in line: description = line.replace("DESCRIPTION:", "").strip()
        if "TAGS:" in line: tags = line.replace("TAGS:", "").strip().split(",")

    body = {
        'snippet': {'title': title[:100], 'description': description, 'tags': tags, 'categoryId': '24'},
        'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False}
    }
    
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
    request = youtube.videos().insert(part=','.join(body.keys()), body=body, media_body=media)
    request.execute()
    print("✅ Successfully Uploaded via GitHub Actions!")

def main():
    video_path, video_name = get_video_from_drive()
    if video_path:
        seo = generate_seo(video_name)
        upload_to_youtube(video_path, seo)
        os.remove(video_path) # Clean server space

if __name__ == "__main__":
    main()
