from dotenv import load_dotenv
from langfuse import get_client

from openinference.instrumentation.crewai import CrewAIInstrumentor
from openinference.instrumentation.openai import OpenAIInstrumentor


def setup_observability():

    # Load API credentials
    load_dotenv()

    # Initialize Langfuse
    langfuse = get_client()

    # Verify connection
    if not langfuse.auth_check():
        raise RuntimeError("Langfuse authentication failed")

    print("Langfuse connected successfully!")

    # Instrument CrewAI execution
    CrewAIInstrumentor().instrument(skip_dep_check=True)

    print("CrewAI instrumentation enabled!")

    # Instrument OpenAI-compatible model requests
    OpenAIInstrumentor().instrument()

    print("LLM instrumentation enabled!")

    return langfuse
