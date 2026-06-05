import asyncio

from fastapi import APIRouter, HTTPException, Request
import json
from fastapi.responses import FileResponse
import os
from controllers.TexttoSpeechController import generate_audio_segments, merge_audio_segments
from dotenv import load_dotenv
load_dotenv()
output_dir = os.getenv("output_dir")


Audio_router = APIRouter()

@Audio_router.post("/generate-audio")
async def generate_audio(request: Request):
    output_dir  = os.getenv("OUTPUT_DIR", "outputs")
    script_path = os.path.join(output_dir, "step_4_podcast_script.json")

    if not os.path.exists(script_path):
        raise HTTPException(status_code=404, detail="Podcast script not found.")

    with open(script_path) as f:
        script = json.load(f)

    # Step 1 — Generate segments
    segments = await generate_audio_segments(
        script_path = script_path,
        output_dir  = output_dir,
        host_1_name = script["host_1_name"],
        host_2_name = script["host_2_name"]
    )

    # Step 2 — Merge segments
    final_audio = await merge_audio_segments(
        audio_segments  = segments,
        output_dir      = output_dir,
        output_filename = "final_audio.mp3"
    )

    return FileResponse(
        path         = final_audio,
        media_type   = "audio/mpeg",
        filename     = "podcast_audio.mp3"
    )
