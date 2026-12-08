import os
from dotenv import load_dotenv
from crewai import Agent, LLM

load_dotenv()

# Get Groq API key
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")

# Configure Groq through its OpenAI-compatible API
llm = LLM(
    model="openai/openai/gpt-oss-20b",
    custom_openai=True,
    base_url="https://api.groq.com/openai/v1",
    api_key=groq_api_key,
    temperature=0.2
)

# Agent 1: Calculator
calculator = Agent(
    role="Mathematical Calculator",
    goal="Solve mathematical problems accurately.",
    backstory=(
        "You are skilled at solving mathematical problems. "
        "Show your calculation steps clearly."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False
)

# Agent 2: Math Explainer
explainer = Agent(
    role="Math Teacher",
    goal="Explain mathematical solutions in beginner-friendly language.",
    backstory=(
        "You are a mathematics teacher who explains "
        "calculations step by step."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False
)
