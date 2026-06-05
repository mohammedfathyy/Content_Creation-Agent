import os
import asyncio
import textwrap
import json
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, vfx
from huggingface_hub import InferenceClient
import numpy as np


client = InferenceClient(
    provider = "nscale",
    api_key  = os.getenv("HUGGINGFACE_API_KEY"),
)

def build_image_prompt(topic: str, text: str, tone: str) -> str:
    """
    Builds a Flux.1 image generation prompt from a dialogue line.
    - topic: the overall podcast topic
    - text: the dialogue line text
    - tone: the tone of the line (curious, explanatory, etc.)
    """
    keywords = " ".join(text.split()[:10])
    prompt = (
        f"Professional photorealistic image about {topic}. "
        f"Scene: {keywords}. "
        f"Mood: {tone}. "
        f"High quality, cinematic lighting, no text, no watermark."
    )
    return prompt


async def generate_image_for_line(
    prompt: str,
    output_path: str,
    width: int = 1280,
    height: int = 720,
) -> str:
    """
    Generates an image from a text prompt using Flux.1 via HuggingFace.
    - Falls back to a dark blank frame if generation fails.
    - Runs in executor to avoid blocking FastAPI event loop.
    """
    try:
        image = await asyncio.get_running_loop().run_in_executor(
            None,
            lambda: client.text_to_image(
                prompt,
                model  = "black-forest-labs/FLUX.1-schnell",
                width  = width,
                height = height,
            )
        )
        image.save(output_path)
        print(f"✅ Image generated: {output_path}")

    except Exception as e:
        print(f"⚠️ Image generation failed: {e} — using blank frame")
        Image.new("RGB", (width, height), (15, 15, 25)).save(output_path)

    return output_path


def add_overlay(
    image_path: str,
    speaker: str,
    text: str,
    output_path: str,
    width: int = 1280,
    height: int = 720,
) -> str:
    """
    Adds a dark gradient + speaker name + dialogue text overlay to an image.
    - gradient: makes text readable over any background
    - speaker name: shown in purple at bottom left
    - dialogue text: shown in white, auto-wrapped
    """
    img = Image.open(image_path).resize((width, height)).convert("RGBA")

    # Dark gradient at bottom
    gradient = Image.new("RGBA", (width, 220), (0, 0, 0, 180))
    img.paste(gradient, (0, height - 220), gradient)
    img = img.convert("RGB")

    draw = ImageDraw.Draw(img)

    try:
        font_speaker = ImageFont.truetype("arial.ttf", size=26)
        font_text    = ImageFont.truetype("arial.ttf", size=32)
    except:
        font_speaker = ImageFont.load_default()
        font_text    = ImageFont.load_default()

    # Speaker name
    draw.text(
        (40, height - 200),
        f"🎙️ {speaker}",
        fill = (150, 150, 255),
        font = font_speaker
    )

    # Dialogue text
    wrapped = textwrap.fill(text[:150], width=55)
    draw.multiline_text(
        (40, height - 165),
        wrapped,
        fill    = (255, 255, 255),
        font    = font_text,
        spacing = 8
    )

    img.save(output_path)
    return output_path


def handheld_clip(image_path: str, duration: float) -> ImageClip:
    clip = ImageClip(image_path, duration=duration)
    clip = clip.resized(1.05)
    w, h = clip.size

    def shake_position(t):
        np.random.seed(int(t * 30))
        dx = np.random.uniform(-4, 4)
        dy = np.random.uniform(-4, 4)
        return (dx, dy)

    clip = clip.with_position(shake_position)
    return clip


def create_clip_by_tone(
    image_path: str,
    duration: float,
    tone: str
) -> ImageClip:
    """
    Picks the best effect based on the dialogue tone.
    - curious      → zoom in  (discovery feeling)
    - explanatory  → pan left to right (steady, clear)
    - enthusiastic → zoom in fast (energy)
    - thoughtful   → zoom out (reflective, pulling back)
    - humorous     → handheld shake (playful)
    """
    if tone == "curious":
        clip = ImageClip(image_path, duration=duration)
        return clip.resized(lambda t: 1 + 0.04 * t)

    elif tone == "explanatory":
        clip = ImageClip(image_path, duration=duration)
        w, h = clip.size
        clip = clip.resized(1.2)
        clip = clip.with_position(lambda t: (-(w * 0.1) * (t / duration), "center"))
        return clip.cropped(x1=0, y1=0, width=w, height=h)

    elif tone == "enthusiastic":
        clip = ImageClip(image_path, duration=duration)
        clip = clip.resized(lambda t: 1 + 0.06 * t)   # faster zoom
        return clip.with_effects([vfx.FadeIn(0.3)])

    elif tone == "thoughtful":
        clip = ImageClip(image_path, duration=duration)
        return clip.resized(lambda t: 1.3 - 0.03 * t) # zoom out

    elif tone == "humorous":
        return handheld_clip(image_path, duration)

    else:
        # Default — gentle Ken Burns
        clip = ImageClip(image_path, duration=duration)
        return clip.resized(lambda t: 1 + 0.02 * t)
    

async def create_video_from_audio(
    script_path: str,
    audio_segments: list,
    output_dir: str,
    topic: str,
    output_filename: str = "podcast_video.mp4",
    width: int = 1280,
    height: int = 720,
) -> str:
    """
    Orchestrates the full video creation pipeline:
    1. Loops through each dialogue line + its matching audio segment
    2. Builds a Flux.1 prompt from the dialogue line
    3. Generates an AI image
    4. Adds speaker + text overlay
    5. Applies Ken Burns zoom effect
    6. Concatenates all clips
    7. Attaches the merged final_audio.mp3
    8. Exports the final .mp4 video
    """
    with open(script_path) as f:
        script = json.load(f)

    dialogue   = script["dialogue"]
    images_dir = os.path.join(output_dir, "frame_images")
    os.makedirs(images_dir, exist_ok=True)

    video_clips = []

    for i, (line, seg_path) in enumerate(zip(dialogue, audio_segments)):
        speaker = line["speaker"]
        text    = line["text"]
        tone    = line.get("tone", "informative")

        print(f"🎨 Processing frame {i+1}/{len(dialogue)}...")

        # Step 1 — Build prompt
        prompt = build_image_prompt(topic, text, tone)

        # Step 2 — Generate image
        raw_path     = os.path.join(images_dir, f"raw_{i:03d}.png")
        overlay_path = os.path.join(images_dir, f"frame_{i:03d}.png")

        await generate_image_for_line(
            prompt      = prompt,
            output_path = raw_path,
            width       = width,
            height      = height
        )

        # Step 3 — Add overlay
        add_overlay(
            image_path  = raw_path,
            speaker     = speaker,
            text        = text,
            output_path = overlay_path,
            width       = width,
            height      = height
        )

        # Step 4 — Get audio duration
        audio_clip = AudioFileClip(seg_path)
        duration   = audio_clip.duration
        audio_clip.close()

        # Step 5 — Create Ken Burns clip
        clip = create_clip_by_tone(overlay_path, duration, tone)
        video_clips.append(clip)

        print(f"✅ Frame {i+1}/{len(dialogue)} ready — {duration:.1f}s")

    # Step 6 — Concatenate all clips
    print("🎬 Concatenating clips...")
    final_video = concatenate_videoclips(video_clips, method="compose")

    # Step 7 — Attach merged audio
    final_audio_clip = AudioFileClip(os.path.join(output_dir, "final_audio.mp3"))
    final_video      = final_video.with_audio(final_audio_clip)

    # Step 8 — Export
    output_path = os.path.join(output_dir, output_filename)
    final_video.write_videofile(
        output_path,
        fps         = 24,
        codec       = "libx264",
        audio_codec = "aac",
        logger      = None
    )

    print(f"✅ Video saved: {output_path}")
    return output_path


async def create_video_async(
    script_path: str,
    audio_segments: list,
    output_dir: str,
    topic: str,
    output_filename: str = "podcast_video.mp4"
) -> str:
    """
    Wraps create_video_from_audio() for FastAPI.
    - Video creation is CPU/IO heavy
    - Running it directly in an async route would block the event loop
    - run_in_executor runs it in a background thread instead
    - asyncio.run() creates a fresh event loop inside the thread
      because create_video_from_audio() is async
    """
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: asyncio.run(create_video_from_audio(
            script_path     = script_path,
            audio_segments  = audio_segments,
            output_dir      = output_dir,
            topic           = topic,
            output_filename = output_filename
        ))
    )

