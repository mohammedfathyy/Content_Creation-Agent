# pyrefly: ignore [missing-import]
from crewai import Crew, Process
# pyrefly: ignore [import-error, missing-import]
from crewai_tools import SerperDevTool, ScrapeWebsiteTool
from controllers.Agent_1Controller import Agent_1Controller
from controllers.Agent_2Controller import Agent_2Controller
from controllers.Agent_3Controller import Agent_3Controller
from controllers.Agent_4Controller import Agent_4Controller
from controllers.Agent_5Controller import Agent_5Controller
from dotenv import load_dotenv
import os
load_dotenv()
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def CrewController(llm_owl_alpha, llm_llama, llm_nvidia):
    Agent_1, Task_1 = Agent_1Controller(model=llm_owl_alpha)
    Agent_2, Task_2 = Agent_2Controller(model=llm_llama, search_tool=SerperDevTool(), task1=Task_1)
    Agent_3, Task_3 = Agent_3Controller(model=llm_llama, ScrapeWeb_tool=ScrapeWebsiteTool(), task2=Task_2)
    Agent_4, Task_4 = Agent_4Controller(model=llm_owl_alpha, task1=Task_1, task3=Task_3)
    Agent_5, Task_5 = Agent_5Controller(model=llm_nvidia, task3=Task_3, task4=Task_4)

    my_crew = Crew(
        agents=[
            Agent_1,
            Agent_2,
            Agent_3,
            Agent_4,
            Agent_5
        ],
        tasks=[
            Task_1,
            Task_2,
            Task_3,
            Task_4,
            Task_5
        ],
        verbose=True,
        process=Process.sequential
    )

    return my_crew