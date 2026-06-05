# pyrefly: ignore [missing-import]
from crewai import Agent,Task
from helpers.config import PodcastOutput
from dotenv import load_dotenv
import os
load_dotenv()
output_dir = os.getenv("output_dir")


def Agent_4Controller(task1, task3, model):

    podcast_script_agent = Agent(
        role="Podcast Producer and YouTube SEO Specialist",
        goal="\n".join([
            "Convert the scraped articles into a natural podcast dialogue between two hosts.",
            "Generate optimized YouTube metadata for the podcast video.",
            "Never make dialogue sound like reading an article aloud.",
            "Always produce human-feeling conversations with questions, reactions, and transitions.",
        ]),
        backstory=(
            "You are an experienced podcast producer and YouTube SEO specialist. "
            "You transform written content into natural human conversations — "
            "with genuine questions, reactions, humor, and smooth transitions. "
            "You craft YouTube titles, descriptions, and tags that maximize reach and discoverability."
        ),
        llm=model,
        allow_delegation=False,  
        verbose=True
    )


    # --- Task ---
    podcast_script_task = Task(
        description="\n".join([
            "You will receive scraped articles from the previous agent.",
            "Your job has three parts:",
            "",
            "PART 1 — PODCAST DIALOGUE:",
            "  - Create a natural conversation between two hosts:",
            "      * {host_1_name}: leads, explains concepts clearly and confidently.",
            "      * {host_2_name}: asks questions, reacts with curiosity, adds insights.",
            "  - The dialogue must feel human — NOT like reading an article aloud.",
            "  - Target duration: {target_duration_minutes} minutes of speaking.",
            "  - Open with a hook that grabs attention in the first 30 seconds.",
            "  - Close with a summary and a call to action (like, subscribe, comment).",
            "  - Each line must have a tone: 'curious', 'explanatory', 'enthusiastic', 'thoughtful', or 'humorous'.",
            "  - Vary the tones — avoid repeating the same tone more than twice in a row.",
            "  - speaker field must be the EXACT name — either {host_1_name} or {host_2_name}.",
            "",
            "PART 2 — YOUTUBE METADATA:",
            "  - Title: max 100 characters, compelling, keyword-rich, includes {topic}.",
            "  - Description: summarize what the episode covers + reference sources used.",
            "  - Tags: generate between 10 and 15 SEO tags relevant to {topic}.",
            "",
            "PART 3 — ESTIMATED DURATION:",
            "  - Estimate total speaking duration in minutes based on dialogue length.",
            "  - Average speaking pace is 130 words per minute.",
        ]),
        expected_output="\n".join([
            "A single JSON object containing:",
            "  PODCAST:  host_1_name, host_2_name, dialogue (list of speaker/text/tone), estimated_duration_minutes",
            "  YOUTUBE:  youtube_title, youtube_description, youtube_tags (10-15 tags)",
        ]),
        output_json=PodcastOutput,
        output_file=os.path.join(output_dir, "step_4_podcast_script.json"),
        context=[
            task1,   
            task3                         
        ],
        agent=podcast_script_agent
    )

    return podcast_script_agent, podcast_script_task
