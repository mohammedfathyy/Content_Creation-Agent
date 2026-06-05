from fastapi import APIRouter, HTTPException, Request
from controllers.YoutubeUploadController import upload_to_youtube_async
import json
import os

youtube_router = APIRouter()
output_dir = os.getenv("OUTPUT_DIR", "outputs")


@youtube_router.post("/upload-youtube")
async def upload_youtube(request: Request):
    script_path = os.path.join(output_dir, "step_4_podcast_script.json")
    video_path  = os.path.join(output_dir, "podcast_video.mp4")

    if not os.path.exists(script_path):
        raise HTTPException(status_code=404, detail="Podcast script not found.")

    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video not found. Generate video first.")

    with open(script_path) as f:
        script = json.load(f)

    url = await upload_to_youtube_async(
        video_path  = video_path,
        title       = script["youtube_title"],
        description = script["youtube_description"],
        tags        = script["youtube_tags"],
        privacy     = "private"        # review before making public
    )

    return {"youtube_url": url}