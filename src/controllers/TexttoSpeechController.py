import os
import json
import asyncio
import aiofiles
import edge_tts


# --- Function 1: Generate segments ---
async def generate_audio_segments(
    script_path: str,
    output_dir: str,
    host_1_name: str,
    host_2_name: str,
    host_1_voice: str = "en-US-GuyNeural",
    host_2_voice: str = "en-US-JennyNeural",
) -> list:

    with open(script_path, "r") as f:
        script = json.load(f)

    voices = {
        host_1_name: host_1_voice,
        host_2_name: host_2_voice
    }

    segments_dir = os.path.join(output_dir, "audio_segments")
    os.makedirs(segments_dir, exist_ok=True)

    audio_segments = []

    for i, line in enumerate(script["dialogue"]):
        speaker = line["speaker"]
        text    = line["text"]
        voice   = voices.get(speaker, host_1_voice)

        output_file = os.path.join(
            segments_dir,
            f"segment_{i:03d}_{speaker}.mp3"
        )

        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
        audio_segments.append(output_file)
        print(f"✅ Segment {i+1}/{len(script['dialogue'])} — {speaker}")

    print(f"✅ All {len(audio_segments)} segments saved to {segments_dir}")
    return audio_segments


# --- Function 2: Merge segments ---
async def merge_audio_segments(
    audio_segments: list,
    output_dir: str,
    output_filename: str = "final_audio.mp3"
) -> str:

    if not audio_segments:
        raise ValueError("No audio segments to merge.")

    output_path = os.path.join(output_dir, output_filename)

    async with aiofiles.open(output_path, "wb") as final:
        for seg_path in audio_segments:
            async with aiofiles.open(seg_path, "rb") as seg:
                await final.write(await seg.read())

    print(f"✅ Final audio saved: {output_path}")
    return output_path