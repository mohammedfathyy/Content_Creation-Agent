# pyrefly: ignore [missing-import]
from crewai import Agent,Task
from helpers.config import PodcastReview
from dotenv import load_dotenv
import os
load_dotenv()
output_dir = os.getenv("output_dir")


def Agent_5Controller(task3, task4, model):

    podcast_reviewer_agent = Agent(
        role="Podcast Script Reviewer",
        goal="\n".join([
            "Critically review the podcast script and YouTube metadata.",
            "Score each quality dimension independently and objectively.",
            "If not approved, delegate back to the Podcast Script Agent with specific instructions.",
            "Approve only when the script genuinely meets the quality threshold.",
        ]),
        backstory=(
            "You are a senior podcast editor and content quality specialist. "
            "You have reviewed hundreds of podcast scripts and know exactly what "
            "makes a conversation feel natural versus robotic. You are demanding "
            "but fair — you never approve mediocre work, and when you ask for "
            "revisions, your instructions are always precise and actionable."
        ),
        llm=model,
        allow_delegation=True,
        verbose=True,
        max_iter=3              
    )


    # --- Task ---
    podcast_reviewer_task = Task(
        description="\n".join([
            "You will receive the podcast script and YouTube metadata from the previous agent.",
            "Critically review it using the following rubric:",
            "",
            "SCORING RUBRIC (each dimension scored 0-10):",
            "  - Naturalness (0-10): Does the dialogue feel human? Not like reading an article aloud?",
            "  - Engagement (0-10): Is the hook strong in the first 30 seconds? Is it interesting throughout?",
            "  - Content Coverage (0-10): Does the dialogue cover the topic thoroughly using the source material?",
            "  - Tone Variety (0-10): Are tones varied? No same tone repeated more than twice in a row?",
            "  - Call to Action (0-10): Does it end with a clear like/subscribe/comment CTA?",
            "  - YouTube Metadata (0-10): Is the title compelling and under 100 chars? Description complete? 10-15 tags?",
            "",
            "VERDICT RULES:",
            "  - overall_score >= {approval_threshold} → verdict = 'approved'",
            "  - overall_score <  {approval_threshold} → verdict = 'needs_revision'",
            "    → delegate back to the Podcast Script Agent with revision_instructions.",
            "  - You may delegate a maximum of {max_delegations} times.",
            "  - After {max_delegations} delegations, approve the best version received.",
            "",
            "REVISION INSTRUCTIONS (when delegating):",
            "  - Reference specific dialogue lines that feel unnatural.",
            "  - Identify sections with missing or shallow content.",
            "  - Point out tone repetition issues.",
            "  - Be precise — never say 'improve the dialogue' without explaining how.",
        ]),
        expected_output="\n".join([
            "A JSON object containing:",
            "  - Scores: naturalness, engagement, content_coverage, tone_variety, call_to_action, youtube_metadata",
            "  - overall_score: weighted average of all scores",
            "  - verdict: 'approved' or 'needs_revision'",
            "  - overall_feedback and revision_instructions if not approved",
        ]),
        output_json=PodcastReview,
        output_file=os.path.join(output_dir, "step_5_podcast_review.json"),
        context=[
            task3, 
            task4   
        ],
        agent=podcast_reviewer_agent
    )

    return podcast_reviewer_agent, podcast_reviewer_task