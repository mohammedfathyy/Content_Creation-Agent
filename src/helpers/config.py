from pydantic import BaseModel, Field
from typing import List, Optional
from dotenv import load_dotenv
import os
load_dotenv()
num_keywords = int(os.getenv("num_keywords"))

##--------------------------- Agent 1 Output Schema ---------------------------##
class SuggestedSearchQuery(BaseModel):
    query: str = Field(
        ...,
        title="A specific search query to be passed to the search engine"
    )
    rationale: str = Field(
        ...,
        title="Why this query is useful for finding relevant articles"
    )

class SuggestedSearchQueries(BaseModel):
    suggested_search_queries: List[SuggestedSearchQuery] = Field(
        ...,
        title="List of suggested search queries",
        min_length=1,
        max_length=num_keywords
    )

##--------------------------- Agent 2 Output Schema ---------------------------##

class SingleSearchResult(BaseModel):
    title: str = Field(..., title="Title of the article or page")
    url: str = Field(..., title="Full URL of the page")
    content: str = Field(..., title="Short snippet or summary of the page content")
    rank: int = Field(..., title="Result rank returned by the search engine", ge=1)
    relevance_score: float = Field(
        ...,
        title="Relevance score estimated by the agent based on title and snippet",
        ge=0.0,
        le=1.0
    )
    search_query: str = Field(..., title="The query that produced this result")

class AllSearchResults(BaseModel):
    results: List[SingleSearchResult] = Field(
        ...,
        title="List of all unique, filtered search results across all queries"
    )



##--------------------------- Agent 3 Output Schema ---------------------------##

class ScrapedArticle(BaseModel):
    url: str = Field(..., title="The URL that was scraped")
    website_name:str = Field(..., title="The name of the website that was scraped")
    title: str = Field(..., title="Title of the article")
    content: str = Field(..., title="Full cleaned text content of the article")
    word_count: int = Field(..., title="Approximate word count of the content", ge=0)
    scrape_status: str = Field(
        ...,
        title="Status of the scrape",
        description="One of: 'success', 'failed', 'skipped'"
    )
    failure_reason: Optional[str] = Field(
        None,
        title="If scrape_status is not 'success', explain why"
    )
    search_query: str = Field(..., title="The original search query that led to this URL")

class AllScrapedArticles(BaseModel):
    scraped_articles: List[ScrapedArticle] = Field(
        ...,
        title="List of all scraping results, including failed ones"
    )
    total_successful: int = Field(..., title="Count of successfully scraped articles", ge=0)
    total_failed: int = Field(..., title="Count of failed or skipped articles", ge=0)



##--------------------------- Agent 4 Output Schema ---------------------------##

class DialogueLine(BaseModel):
    speaker: str = Field(
        ...,
        title="Speaker name",
        description="Must be exactly host_1_name or host_2_name value"
    )
    text: str = Field(..., title="What the speaker says")
    tone: str = Field(
        ...,
        title="Tone of delivery",
        description="One of: 'curious', 'explanatory', 'enthusiastic', 'thoughtful', 'humorous'"
    )

class PodcastOutput(BaseModel):
    # --- Podcast Script ---
    host_1_name: str = Field(..., title="Name of the first host")
    host_2_name: str = Field(..., title="Name of the second host")
    dialogue: List[DialogueLine] = Field(
        ...,
        title="Full podcast dialogue between the two hosts"
    )
    estimated_duration_minutes: float = Field(..., ge=1.0)

    # --- YouTube Metadata ---
    youtube_title: str = Field(..., title="Optimized YouTube title", max_length=100)
    youtube_description: str = Field(..., title="YouTube video description")
    youtube_tags: List[str] = Field(
        ...,
        title="SEO tags for YouTube",
        min_length=10,
        max_length=15
    )



##--------------------------- Agent 4 Output Schema ---------------------------##

class DialogueLineReview(BaseModel):
    score: float = Field(..., ge=0.0, le=10.0)
    feedback: str = Field(..., title="Specific feedback on this aspect")

class PodcastReview(BaseModel):
    # --- Podcast Quality Scores ---
    naturalness_review: DialogueLineReview = Field(
        ...,
        title="Does the dialogue feel human, not like reading an article aloud?"
    )
    engagement_review: DialogueLineReview = Field(
        ...,
        title="Is the dialogue engaging? Does the hook work?"
    )
    content_coverage_review: DialogueLineReview = Field(
        ...,
        title="Does the dialogue cover the topic thoroughly from the scraped sources?"
    )
    tone_variety_review: DialogueLineReview = Field(
        ...,
        title="Are tones varied? No same tone repeated more than twice in a row?"
    )
    call_to_action_review: DialogueLineReview = Field(
        ...,
        title="Does it end with a clear call to action?"
    )

    # --- YouTube Metadata Scores ---
    youtube_metadata_review: DialogueLineReview = Field(
        ...,
        title="Is the title compelling? Description complete? Tags relevant?"
    )

    # --- Final Verdict ---
    overall_score: float = Field(..., ge=0.0, le=10.0)
    verdict: str = Field(
        ...,
        description="One of: 'approved', 'needs_revision'"
    )
    overall_feedback: str = Field(
        ...,
        title="Summary of what needs to change if not approved"
    )
    revision_instructions: Optional[str] = Field(
        None,
        title="Specific instructions for the Podcast Script Agent if revision needed"
    )