# pyrefly: ignore [missing-import]
from crewai import Agent,Task
from helpers.config import AllScrapedArticles
from dotenv import load_dotenv
import os
load_dotenv()
output_dir = os.getenv("output_dir")





def Agent_3Controller(task2,ScrapeWeb_tool, model):

    scraping_agent = Agent(
    role="Web Scraping Agent",
    goal="\n".join([
        "Scrape the full text content of each URL provided from the search results.",
        "Clean the content by removing ads, navigation menus, footers, and irrelevant boilerplate.",
        "Flag and report any URLs that could not be scraped instead of silently skipping them.",
        "Preserve the original meaning and structure of the article text."
    ]),
    backstory=(
        "You are an expert web scraping specialist with deep knowledge of "
        "extracting clean, meaningful content from web pages. You know how to "
        "identify and strip boilerplate content like navigation bars, cookie banners, "
        "ads, and footers. You always report failures transparently rather than "
        "skipping them silently, so the pipeline can handle them gracefully."
    ),
    llm=model,
    verbose=True,
    tools=[ScrapeWeb_tool]
)

    scraping_task = Task(
        description="\n".join([
            "You will receive a list of search result URLs from the previous agent.",
            "For each URL, scrape the full article content using your scraping tool.",
            "",
            "Follow these rules strictly:",
            "  - Scrape ONLY article content: title, body text, author (if present).",
            "  - Remove all boilerplate: ads, menus, footers, cookie banners, social buttons.",
            "  - If a URL is unreachable, paywalled, or returns no content, mark it as 'failed' or 'skipped' and state why.",
            "  - Do NOT skip any URL silently — every URL must appear in the output with a status.",
            "  - Compute an approximate word count for each successfully scraped article.",
            "  - If word count is less than {min_word_count}, mark the article as 'skipped' (too short to be useful).",
            "  - Preserve the article language as-is — do not translate at this stage.",
            "",
            "The scraped content will be passed to a summarization agent in the next stage.",
        ]),
        expected_output="\n".join([
            "A JSON object containing:",
            "  - A list of all scraping results (success, failed, or skipped) with url, title, content, word_count, scrape_status, failure_reason, and search_query.",
            "  - A total count of successful and failed/skipped scrapes.",
        ]),
        output_json=AllScrapedArticles,
        output_file=os.path.join(output_dir, "step_3_scraped_articles.json"),
        context=[task2],
        agent=scraping_agent
)
    
    return scraping_agent, scraping_task