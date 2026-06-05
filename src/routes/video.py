from fastapi import APIRouter, HTTPException, Request
from controllers.VideoGenerationController import create_video_async
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import json
import os

load_dotenv()

video_router = APIRouter()
output_dir = os.getenv("OUTPUT_DIR", "outputs")


@video_router.post("/generate-video")
async def generate_video(request: Request):

    # --- Check script exists ---
    script_path = os.path.join(output_dir, "step_4_podcast_script.json")
    if not os.path.exists(script_path):
        raise HTTPException(
            status_code = 404,
            detail      = "Podcast script not found. Run /create-script first."
        )

    # --- Load script ---
    with open(script_path) as f:
        script = json.load(f)

    # --- Check audio segments exist ---
    segments_dir = os.path.join(output_dir, "audio_segments")
    if not os.path.exists(segments_dir):
        raise HTTPException(
            status_code = 404,
            detail      = "Audio segments not found. Run /generate-audio first."
        )

    audio_segments = sorted([
        os.path.join(segments_dir, f)
        for f in os.listdir(segments_dir)
        if f.endswith(".mp3")
    ])

    if not audio_segments:
        raise HTTPException(
            status_code = 404,
            detail      = "No audio segments found. Run /generate-audio first."
        )

    # --- Check final audio exists ---
    final_audio_path = os.path.join(output_dir, "final_audio.mp3")
    if not os.path.exists(final_audio_path):
        raise HTTPException(
            status_code = 404,
            detail      = "Final audio not found. Run /generate-audio first."
        )

    # --- Generate video ---
    video_path = await create_video_async(
        script_path     = script_path,
        audio_segments  = audio_segments,
        output_dir      = output_dir,
        topic           = script.get("youtube_title", "podcast"),
        output_filename = "podcast_video.mp4"
    )

    return FileResponse(
        path       = video_path,
        media_type = "video/mp4",
        filename   = "podcast_video.mp4"
    )