# Agent_Chintu

A free, tool-using AI chat agent built with Google Gemini, Gradio, and Tavily.
It can search the web, read/write files in a sandboxed workspace, and run
Python code — deciding on its own when each tool is needed.

## How it works

Your message and the conversation history are sent to Gemini along with a
list of available tools (`read_file`, `write_file`, `run_python_code`,
`search`). If Gemini decides a tool would help, the Gemini SDK calls that
Python function directly, feeds the result back to Gemini, and repeats until
Gemini has a final answer — which is what shows up in the chat.

## Setup

1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Get a free Gemini API key: https://aistudio.google.com/apikey
4. Get a free Tavily API key: https://app.tavily.com/
5. `cp .env.example .env` and fill in both keys
6. `python app.py`

## Safety

- `file_ops` can only read/write inside the `workspace/` folder.
- `code_exec` only runs Python (no shell commands) and stops after 10 seconds.

## Known limitations

- The Gemini free tier allows only 5 requests per minute per model. Sending
  messages faster than that returns a `RESOURCE_EXHAUSTED` error — the app
  catches it and shows a message instead of crashing, but you'll need to
  wait ~30-60 seconds before trying again.

## Project structure

- `app.py` — starts the Gradio chat UI
- `agent.py` — talks to Gemini, wires up the tools
- `tools/` — one file per tool (web search, file ops, code execution)
- `workspace/` — sandbox folder the file tool reads/writes in
