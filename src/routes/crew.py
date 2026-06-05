from fastapi import APIRouter, HTTPException, Request
import json
from fastapi.responses import JSONResponse
import os
from controllers.CrewController import CrewController
from helpers.schema import settings
from dotenv import load_dotenv

load_dotenv()
output_dir = os.getenv("output_dir")
#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


crew_router = APIRouter()

@crew_router.post("/create-script")
async def create_script(request: Request, topic: str, websites_list: str, language: str,
                        target_word_count: int, tone: str = "informative and professional",
                        host_1_name: str = "Alex", host_2_name: str = "Sara", target_duration_minutes: int = 3):

    crew = CrewController(
        llm_owl_alpha=request.app.state.llm_owl_alpha,
        llm_llama=request.app.state.llm_llama,
        llm_nvidia=request.app.state.llm_nvidia
    )

    await crew.kickoff_async(
        inputs={
            "topic": topic,
            "websites_list": websites_list,
            "language": language,
            "num_keywords": settings.no_keywords,
            "score_th": settings.score_th,
            "max_results_per_query": settings.max_results_per_query,
            "min_word_count": settings.min_word_count,
            "target_word_count": target_word_count,
            "target_audience": f"general readers interested in {topic}",
            "tone": tone,
            "host_1_name": host_1_name,
            "host_2_name": host_2_name,
            "target_duration_minutes": target_duration_minutes,
            "approval_threshold": settings.approval_threshold,
            "revision_threshold": settings.revision_threshold,
            "max_delegations": 2
        }
    )

    json_file_path = os.path.join(output_dir, "step_1_suggested_search_queries.json")

    try:
        with open(json_file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return JSONResponse(content=data)

    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="JSON file was not found")

    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Saved file is not valid JSON")
    



