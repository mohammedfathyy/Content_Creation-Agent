# pyrefly: ignore [missing-import]
from crewai import Agent, Task
from helpers.config import AllSearchResults
from dotenv import load_dotenv
import os
load_dotenv()
output_dir = os.getenv("output_dir")

def Agent_2Controller(model, search_tool, task1):
    search_engine_agent = Agent(
        role="Search Engine Agent",
        goal="\n".join([
            "Search the web using each provided query and collect the most relevant article URLs.",
            "Filter out low-quality, irrelevant, or suspicious results.",
            "Return a deduplicated list of high-confidence results ready for scraping."
        ]),
        backstory=(
            "You are an expert web researcher with deep experience in evaluating "
            "source credibility and relevance. Given a list of search queries, you "
            "systematically search for each one, assess the quality of results, "
            "discard duplicates and suspicious links, and return only the most "
            "trustworthy and relevant articles for further processing."
        ),
        llm=model,
        verbose=True,
        tools=[search_tool]
    )

    search_engine_task = Task(
        description="\n".join([
            "You will receive a list of suggested search queries from the previous agent.",
            "For each query, search the web and collect results.",
            "Apply the following filters strictly:",
            "  - Estimate a relevance_score (0.0 to 1.0) for each result based on "
            "  - how well the title and snippet match the original topic.",
            "  - Discard results with relevance_score below {score_th}.",
            "  - Ignore suspicious, spammy, or paywalled URLs.",
            "  - Ignore non-article pages (e.g. homepages, login pages, social media profiles).",
            "  - Remove duplicate URLs — each URL must appear only once in the final output.",
            "  - Keep at most {max_results_per_query} results per query.",
            "For each result, record: title, url, content snippet, score, and the query that found it.",
            "The output will be used to scrape and summarize articles in the next stage.",
        ]),
        expected_output=(
            f"A JSON object containing a deduplicated list of high-quality search results, "
            "each with title, url, content snippet, relevance score, and originating query."
        ),
        output_json=AllSearchResults,
        output_file=os.path.join(output_dir, "step_2_search_results.json"),
        context=[task1],
        agent=search_engine_agent
    )

    return search_engine_agent, search_engine_task