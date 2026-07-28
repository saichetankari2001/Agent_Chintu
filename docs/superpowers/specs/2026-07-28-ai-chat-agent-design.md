# AI Chat Agent — Design Spec

## Purpose

A personal project to learn how AI agents work by building one: a browser-based chat interface backed by a free LLM (Google Gemini), capable of using tools (web search, file read/write, code execution) to answer questions and take actions — not just generate text.

Secondary goal: this project doubles as interview-ready portfolio material. The build process is done in a teach-as-we-go style so the builder can explain every part, not just that it exists.

## Non-goals

- No paid services anywhere (Gemini free tier, Tavily free tier)
- No multi-user support, authentication, or deployment to a public server — this runs locally on the builder's machine
- No shell/system command execution — code execution is limited to Python only, for safety
- No automated test suite (pytest, etc.) — verification is manual, documented as a test checklist

## Architecture

Single Python application, one process, one command to start (`python app.py`). Gradio serves as both the web UI and the local web server — no separate frontend project or build step.

```
Agent_Chintu/
├── app.py                 # entry point: starts Gradio chat interface
├── agent.py                # core agent loop: talks to Gemini, dispatches tool calls
├── tools/
│   ├── web_search.py       # Tavily-backed web search tool
│   ├── file_ops.py         # read/write files, sandboxed to workspace/
│   └── code_exec.py        # runs Python code in a subprocess with a timeout
├── workspace/               # sandbox folder — the only place file_ops can read/write
├── .env                     # GEMINI_API_KEY, TAVILY_API_KEY (not committed)
├── .env.example              # documents required env vars, safe to commit
├── .gitignore                # excludes .env, workspace contents, __pycache__, etc.
├── requirements.txt
└── README.md
```

## Components

- **`app.py`**: Creates a `gradio.ChatInterface` bound to a response function in `agent.py`. Starting this file launches a local web server and opens the chat UI in the browser.
- **`agent.py`**: Given a user message and conversation history, calls the Gemini API with the message history and a list of available tool schemas. If Gemini's response requests a tool call, `agent.py` looks up and runs the matching function in `tools/`, sends the tool's result back to Gemini, and repeats until Gemini returns a final plain-text answer.
- **`tools/web_search.py`**: Wraps the Tavily API (free tier, API-key based) to perform a web search and return a short set of results as text.
- **`tools/file_ops.py`**: Exposes `read_file(filename)` and `write_file(filename, content)`. Both resolve paths only inside `workspace/` — any path that would escape that folder (e.g. `../`) is rejected.
- **`tools/code_exec.py`**: Runs a string of Python code in a subprocess (`subprocess.run` with `timeout=10`), captures stdout/stderr, and returns both to the agent loop. No shell commands, no arbitrary file system commands — Python only.

## Data Flow

1. User submits a message in the Gradio chat box.
2. Gradio calls the bound response function in `agent.py` with the new message and prior conversation history.
3. `agent.py` sends the full conversation plus tool schemas to Gemini.
4. Gemini responds with either (a) a final text answer, or (b) a request to call a specific tool with specific arguments.
5. If (b): `agent.py` runs the requested tool, appends the tool's result to the conversation, and sends the updated conversation back to Gemini. This repeats until Gemini returns (a).
6. The final text answer is returned to Gradio and displayed in the chat.
7. Each tool call is also surfaced in the chat output as it happens (e.g. "🔍 Searching web for: ...") so the user can see what the agent is doing, not just the final answer.

## Safety Rules

- `file_ops.py` resolves every path against `workspace/` and rejects any path that resolves outside of it.
- `code_exec.py` runs with a hard timeout (10s) and only executes Python — no shell/system commands.
- All API keys live in `.env`, which is excluded from git via `.gitignore`. `.env.example` documents the required variable names without real values.

## Error Handling

- Gemini API errors (rate limit, network failure): caught and surfaced in the chat as a plain-language message (e.g. "Rate limit reached, try again in a minute") instead of crashing the app.
- Web search failures (network issue, API error): the tool returns an error string to the agent loop, which Gemini can relay to the user or work around.
- Code execution errors: stderr/exception output is captured and returned as-is, so the user sees the real error (useful for learning to debug).
- File not found / invalid path: `file_ops.py` returns a descriptive error string rather than raising an unhandled exception.

## Testing (manual checklist)

Since this is a learning project, verification is manual rather than an automated suite. After building, confirm each of the following works:

1. Plain question, no tool needed (e.g. "What is 2+2") — answered directly.
2. Question requiring web search (e.g. "What's in the news today") — search tool is invoked, result is used in the answer.
3. File write request (e.g. "Save a note to notes.txt") — file appears inside `workspace/` with correct content.
4. Code execution request (e.g. "Run Python code that prints the first 10 prime numbers") — correct output shown.
5. Deliberate error case (e.g. "Read a file that doesn't exist") — graceful error message, no crash.

## Tech Choices Summary

| Concern | Choice | Why |
|---|---|---|
| LLM | Google Gemini (free tier) | Free, no credit card, strong tool-use support |
| Web search | Tavily (free tier) | Purpose-built for AI agents, better results than key-less alternatives |
| Frontend | Gradio `ChatInterface` | Pure Python, ready-made chat UI, no separate frontend project |
| Backend | Plain Python (no framework) | Fewest moving parts for a beginner to understand fully |
| Code execution | Python subprocess, sandboxed + timeout | Safety: bounded blast radius, no shell access |
