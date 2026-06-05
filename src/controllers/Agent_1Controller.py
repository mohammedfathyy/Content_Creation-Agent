# pyrefly: ignore [missing-import]
from crewai import Agent, Task
from helpers.config import SuggestedSearchQueries
from dotenv import load_dotenv
import os
load_dotenv()

output_dir = os.getenv("output_dir")
num_keywords = int(os.getenv("num_keywords"))
#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def Agent_1Controller(model):
##Agent
    Search_queries_recommendation_agent = Agent(
        role = "Search queries recommendation agent",
        goal = "\n".join([
            "Generate a diverse and specific list of search queries for a given topic.",
            "Queries must target varied angles: recent news, expert opinions, statistics, and case studies.",
            "Avoid generic or broad queries — each must be precise and likely to return high-quality articles."
        ]),
        backstory =(
            "You are an expert SEO researcher and content strategist. "
            "Given a topic, you craft highly targeted search queries that uncover "
            "the most relevant, authoritative, and diverse sources on the internet. "
            "You think about what a journalist, analyst, and domain expert would each search for."
        ),
        llm =model,
        verbose = True
    )


    ##Task
    Search_queries_recommendation_task = Task(

                                        description="\n".join([
                                                    "The company wants to write a high-quality article about: {topic}.",
                                                    "The article should draw from articles found on these preferred websites: {websites_list}.",
                                                    "However, also look beyond these sites to find the most valuable and diverse sources.",
                                                    "All search queries must be written in {language}.",
                                                    "Generate at most {num_keywords} queries.",
                                                    "Each query must target a specific angle: definitions, statistics, expert opinions, recent news, or comparisons.",
                                                    "Avoid vague or overly broad queries like 'what is {topic}'.",
                                                ]),
                                        expected_output=(
                                                f"A JSON object containing a list of up to {num_keywords} specific, "
                                                "varied search queries with a rationale for each."
                                            ),
                                        output_json=SuggestedSearchQueries,
                                        output_file=os.path.join(output_dir, "step_1_suggested_search_queries.json"),
                                        agent=Search_queries_recommendation_agent
                                        )
    
    return Search_queries_recommendation_agent, Search_queries_recommendation_task