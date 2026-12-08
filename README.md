# CrewAI + Groq + Langfuse Observability Demo

A small learning project that demonstrates how to observe a multi-agent CrewAI application with Langfuse.

The application asks the user for a number and a percentage, then uses two CrewAI agents to calculate the percentage and explain the result.

## What This Project Demonstrates

- Creating a sequential multi-agent workflow with CrewAI.
- Calling Groq's GPT-OSS 20B model through Groq's OpenAI-compatible API.
- Recording the overall application execution with a Langfuse parent observation.
- Automatically instrumenting supported CrewAI execution with OpenInference.
- Instrumenting OpenAI SDK calls to observe LLM generations made through Groq's compatible endpoint.
- Recording a custom Python function with Langfuse's `@observe()` decorator.
- Inspecting traces, model calls, token usage, latency, inputs, outputs, and errors in Langfuse.

> **Note:** This version does not use LiteLLM. CrewAI connects directly to Groq through its OpenAI-compatible endpoint.

## Architecture

```text
User enters number and percentage
              |
              v
           main.py
              |
              +---- Initialize Langfuse and instrumentation
              |
              +---- Start parent observation: "Math Assistant"
              |
              +---- prepare_problem(number, percentage)
              |          |
              |          +---- Langfuse @observe() observation
              |
              +---- Create CrewAI tasks and crew
                           |
                           v
                    Sequential execution
                           |
               +-----------+-----------+
               |                       |
               v                       v
        Calculator Agent         Math Explainer Agent
               |                       |
               +-----------+-----------+
                           |
                           v
                     Groq API
                  GPT-OSS 20B model
                           |
                           v
                    Final response
                           |
                           v
                    Langfuse flush
```

### Instrumentation Responsibilities

| Component | What it observes |
|---|---|
| Langfuse parent observation | Overall `Math Assistant` application run |
| `CrewAIInstrumentor` | Supported CrewAI crew, agent, and task execution |
| `OpenAIInstrumentor` | LLM requests made through the OpenAI Python SDK, including calls to Groq's OpenAI-compatible endpoint |
| `@observe()` | The custom `prepare_problem()` Python function |

These instrumentations cover different parts of the application. The OpenAI instrumentor is used because the Groq endpoint is accessed through the OpenAI-compatible SDK; it does not mean the model is hosted by OpenAI.

## Project Structure

```text
crewai-langfuse-demo/
|
|-- src/
|   |-- __init__.py
|   |-- main.py
|   |-- agents.py
|   |-- tasks.py
|   |-- custom_functions.py
|   |-- observability.py
|
|-- .env                 # Local API keys; do not commit
|-- .env.example         # Environment-variable template
|-- .gitignore
|-- requirements.txt
|-- README.md
```

## Requirements

- Python 3.10 or newer (use a Python version supported by the installed CrewAI release).
- A Groq API key.
- A Langfuse Cloud project and its Public and Secret API keys.
- Internet access to call Groq and send traces to Langfuse.

## Setup

### 1. Clone or Open the Project

Run the following commands from the project root folder.

### 2. Create and Activate a Virtual Environment (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell already has the correct virtual environment activated, you do not need to create another one.

### 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Using `python -m pip` invokes pip through the active Python interpreter. It is also useful on Windows systems where direct execution of `pip.exe` is restricted.

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key

LANGFUSE_PUBLIC_KEY=your_langfuse_public_key
LANGFUSE_SECRET_KEY=your_langfuse_secret_key
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

The Langfuse URL must match the region where your project is hosted. Replace it if your Langfuse project uses a different region or a self-hosted instance.

Get credentials from:

- Groq API keys: https://console.groq.com/keys
- Langfuse Cloud: https://cloud.langfuse.com — create a project, then open **Project Settings → API Keys**.

Never commit `.env` or share the Secret Key. Keep `.env` in `.gitignore`.

### 5. Verify Langfuse Authentication

From the project root, run:

```powershell
python -c "from dotenv import load_dotenv; load_dotenv(); from langfuse import get_client; client = get_client(); print('Langfuse authenticated:', client.auth_check())"
```

Expected result:

```text
Langfuse authenticated: True
```

## Run the Application

From the project root:

```powershell
python -m src.main
```

Enter the requested values when prompted:

```text
Enter the number: 2000
Enter the percentage: 21
```

The Calculator Agent works out the result. The Math Explainer Agent receives the previous task's output through CrewAI task context and explains the calculation.

Expected numerical result: `420`.

## View Traces in Langfuse

1. Open your Langfuse project: https://cloud.langfuse.com
2. Navigate to **Tracing → Traces** (the exact navigation label may vary by Langfuse UI version).
3. Open the latest trace named **Math Assistant**.
4. Use the **Tree** view to inspect the hierarchy and select individual observations.
5. Select `prepare_problem` to inspect the custom function observation.
6. Select the Calculator Agent's `ChatCompletion` generation to inspect its model request, response, duration, and usage.
7. Select the Math Explainer Agent's `ChatCompletion` generation to inspect its model request, response, duration, and usage.
8. Use **Timeline** to compare the timing of operations.

### Metrics Demonstrated

- **Application latency:** Duration of the overall `Math Assistant` parent observation.
- **LLM latency:** Duration of each individual model generation.
- **LLM calls:** Inspect the individual generation observations.
- **Token usage:** Inspect the usage details recorded for each generation. Provider-reported usage is preferable to local estimates.
- **Inputs and outputs:** Inspect the captured function and generation data, subject to tracing/privacy configuration.

### Cost Tracking

Cost is not configured in this learning project. Langfuse may display `no cost` until a matching model pricing definition is configured.

Token usage and latency can still be inspected without configuring cost.

Any calculated cost is an estimate based on the configured pricing and usage; it is not necessarily the provider's invoice amount.

## Debugging Exercise

To practise debugging a failed model request:

1. Temporarily change the model identifier in `src/agents.py` to an invalid model name.
2. Run `python -m src.main` again.
3. Open the newest `Math Assistant` trace in Langfuse.
4. Find the failed generation/observation and inspect its status, error message, model name, and duration.
5. Restore the valid model identifier immediately after the experiment.

Do not change or expose your API keys to simulate an authentication error.

## Notes and Troubleshooting

- **Langfuse authentication fails:** Check that the Public Key, Secret Key, and `LANGFUSE_BASE_URL` belong to the same Langfuse project and region.
- **Groq request fails:** Check `GROQ_API_KEY`, the model identifier, account access, rate limits, and network connectivity.
- **No Langfuse trace appears:** Confirm that `setup_observability()` is called, both instrumentors initialize, and `langfuse.flush()` runs after execution. Check the Langfuse project and time filter.
- **Cost displays `no cost`:** Configure a matching model pricing definition in Langfuse. This does not prevent viewing traces, latency, or token usage.
- **CrewAI says its own tracing is disabled:** CrewAI's native AMP tracing is separate from the Langfuse instrumentation used here. That message alone does not mean Langfuse tracing is disabled; verify the trace in Langfuse.
- **Approximate token-count warning in terminal:** CrewAI may print an approximate local token-count warning for a model. Inspect the Langfuse generation's recorded usage separately; the warning does not by itself prove that provider usage is missing.

## Learning Outcomes

After completing this project, you should be able to:

- Explain the difference between a trace, span, and LLM generation.
- Distinguish application, agent/task, and model latency.
- Inspect LLM token usage.
- Instrument custom Python functions.
- Understand automatic CrewAI instrumentation.
- Use Langfuse traces to locate a failed model request.

## License

This is a learning/demo project.