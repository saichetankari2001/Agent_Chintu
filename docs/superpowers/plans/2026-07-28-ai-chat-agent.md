# AI Chat Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a working, locally-run AI chat agent (browser chat UI, free Gemini LLM, tool-calling for web search / file ops / Python execution) as a learning project and portfolio piece.

**Architecture:** Single Python process. `gradio.ChatInterface` provides both the web UI and the local web server. `agent.py` calls the Gemini API with three Python functions passed directly as tools (Gemini's SDK handles the "ask for a tool, run it, feed result back" loop automatically). Each tool lives in its own file under `tools/`.

**Tech Stack:** Python 3, `gradio`, `google-genai` (Gemini SDK), `tavily-python` (web search), `python-dotenv`.

## Global Constraints

- No paid services — Gemini free tier and Tavily free tier only, no credit card anywhere.
- No shell/system command execution — `code_exec` runs Python only, via `subprocess`, never `shell=True`.
- No automated test suite (pytest, etc.) — every task is verified by actually running the code and checking real output, per that task's "Verify" step.
- `file_ops` may only read/write inside the `workspace/` folder — any path that would escape it must be rejected.
- `code_exec` has a hard 10-second timeout.
- Real API keys live only in `.env`, which is git-ignored. `.env.example` documents variable names with placeholder values, and is committed.

---

### Task 1: Project scaffolding

**Files:**
- Create: `requirements.txt`
- Create: `.gitignore`
- Create: `.env.example`
- Create: `README.md`
- Create: `workspace/.gitkeep`

**Interfaces:**
- Produces: the folder structure and dependency list every later task assumes exists.

- [ ] **Step 1: Create the folders**

```bash
cd ~/Downloads/Agent_Chintu
mkdir -p tools workspace
```

- [ ] **Step 2: Create a Python virtual environment**

A virtual environment keeps this project's Python packages separate from anything else on your machine — standard practice, and a common interview question ("why do you use venv?").

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Your terminal prompt should now show `(.venv)` at the start of the line.

- [ ] **Step 3: Write `requirements.txt`**

```
gradio
google-genai
tavily-python
python-dotenv
```

- [ ] **Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

Verify: command finishes with no errors, and `pip list` shows `gradio`, `google-genai`, `tavily-python`, `python-dotenv`.

- [ ] **Step 5: Write `.gitignore`**

```
.env
__pycache__/
*.pyc
.venv/
workspace/*
!workspace/.gitkeep
```

- [ ] **Step 6: Write `.env.example`**

```
GEMINI_API_KEY=your-gemini-api-key-here
TAVILY_API_KEY=your-tavily-api-key-here
```

- [ ] **Step 7: Create the workspace placeholder**

```bash
touch workspace/.gitkeep
```

This keeps the empty `workspace/` folder tracked in git (git doesn't track empty folders), while `.gitignore` still excludes whatever files land inside it later.

- [ ] **Step 8: Write a `README.md` stub**

```markdown
# Agent_Chintu

A free, tool-using AI chat agent built with Google Gemini, Gradio, and Tavily.

## Setup

1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your free API keys
4. `python app.py`
```

- [ ] **Step 9: Commit**

```bash
git add requirements.txt .gitignore .env.example README.md workspace/.gitkeep
git commit -m "chore: scaffold project structure and dependencies"
```

---

### Task 2: Get free API keys and configure `.env`

**Files:**
- Create: `.env` (not committed — contains real secrets)

**Interfaces:**
- Produces: `GEMINI_API_KEY` and `TAVILY_API_KEY` environment variables, read by later tasks via `os.environ`.

- [ ] **Step 1: Get a free Gemini API key**

Go to `https://aistudio.google.com/apikey` in your browser, sign in with a Google account, and click "Create API Key" (free, no credit card). Copy the key.

- [ ] **Step 2: Get a free Tavily API key**

Go to `https://app.tavily.com/` and sign up for a free account (no credit card). Your API key is shown on the dashboard after signup. Copy it.

- [ ] **Step 3: Create your local `.env` file**

```bash
cp .env.example .env
```

Open `.env` in VS Code and replace the placeholder values with your two real keys, e.g.:

```
GEMINI_API_KEY=AIza...actual-key-here
TAVILY_API_KEY=tvly-...actual-key-here
```

Save the file.

- [ ] **Step 4: Verify `.env` is ignored by git**

```bash
git status
```

Verify: `.env` does **not** appear in the output (if it does, `.gitignore` isn't working — stop and check Step 5 of Task 1 before continuing).

No commit for this task — `.env` must never be committed.

---

### Task 3: `file_ops` tool — sandboxed file read/write

**Files:**
- Create: `tools/file_ops.py`

**Interfaces:**
- Produces: `read_file(filename: str) -> str`, `write_file(filename: str, content: str) -> str`. Both always return a string describing the result or the error — neither raises.

- [ ] **Step 1: Write `tools/file_ops.py`**

```python
import os

WORKSPACE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workspace"
)


def _safe_path(filename: str) -> str:
    target = os.path.abspath(os.path.join(WORKSPACE_DIR, filename))
    workspace_root = os.path.abspath(WORKSPACE_DIR) + os.sep
    if not target.startswith(workspace_root):
        raise ValueError(f"'{filename}' would escape the workspace folder")
    return target


def read_file(filename: str) -> str:
    """Reads a text file from the sandboxed workspace folder.

    Args:
        filename: Name of the file to read, relative to the workspace folder.
    """
    try:
        path = _safe_path(filename)
        with open(path, "r") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: file '{filename}' does not exist in workspace/"
    except ValueError as e:
        return f"Error: {e}"


def write_file(filename: str, content: str) -> str:
    """Writes text content to a file in the sandboxed workspace folder.

    Args:
        filename: Name of the file to write, relative to the workspace folder.
        content: Text content to write into the file.
    """
    try:
        path = _safe_path(filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(content)
        return f"Saved to workspace/{filename}"
    except ValueError as e:
        return f"Error: {e}"
```

- [ ] **Step 2: Verify it manually**

```bash
python3 -c "
from tools.file_ops import read_file, write_file
print(write_file('test.txt', 'hello from Agent_Chintu'))
print(read_file('test.txt'))
print(read_file('../outside.txt'))
print(write_file('../outside.txt', 'should fail'))
"
```

Expected output:
```
Saved to workspace/test.txt
hello from Agent_Chintu
Error: '../outside.txt' would escape the workspace folder
Error: '../outside.txt' would escape the workspace folder
```

- [ ] **Step 3: Clean up the test file and commit**

```bash
rm workspace/test.txt
git add tools/file_ops.py
git commit -m "feat: add sandboxed file read/write tool"
```

---

### Task 4: `code_exec` tool — sandboxed Python execution

**Files:**
- Create: `tools/code_exec.py`

**Interfaces:**
- Produces: `run_python_code(code: str) -> str`. Never raises; returns captured output or an error string.

- [ ] **Step 1: Write `tools/code_exec.py`**

```python
import subprocess
import sys


def run_python_code(code: str) -> str:
    """Runs a snippet of Python code in a sandboxed subprocess and returns its output.

    Args:
        code: Python source code to execute.
    """
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = result.stdout
        if result.returncode != 0:
            output += f"\n[stderr]\n{result.stderr}"
        return output.strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: code took longer than 10 seconds and was stopped"
```

- [ ] **Step 2: Verify it manually**

```bash
python3 -c "
from tools.code_exec import run_python_code
print(run_python_code('print(2 + 2)'))
print(run_python_code('import time; time.sleep(15)'))
print(run_python_code('1/0'))
"
```

Expected output:
```
4
Error: code took longer than 10 seconds and was stopped
(no output)
[stderr]
Traceback (most recent call last):
  ...
ZeroDivisionError: division by zero
```
(exact traceback wording may vary — the key thing is the `ZeroDivisionError` message appears)

- [ ] **Step 3: Commit**

```bash
git add tools/code_exec.py
git commit -m "feat: add sandboxed Python code execution tool"
```

---

### Task 5: `web_search` tool — Tavily wrapper

**Files:**
- Create: `tools/web_search.py`

**Interfaces:**
- Consumes: `TAVILY_API_KEY` from environment (set in Task 2).
- Produces: `search(query: str) -> str`. Never raises; returns results or an error string.

- [ ] **Step 1: Write `tools/web_search.py`**

```python
import os
from tavily import TavilyClient

_client = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        api_key = os.environ.get("TAVILY_API_KEY")
        if not api_key:
            raise RuntimeError("TAVILY_API_KEY is not set in .env")
        _client = TavilyClient(api_key=api_key)
    return _client


def search(query: str) -> str:
    """Searches the web and returns a short summary of the top results.

    Args:
        query: The search query text.
    """
    try:
        client = _get_client()
        response = client.search(query=query, max_results=3)
        results = response.get("results", [])
        if not results:
            return f"No results found for: {query}"
        lines = [
            f"- {r['title']}: {r['content'][:200]} (source: {r['url']})"
            for r in results
        ]
        return "\n".join(lines)
    except Exception as e:
        return f"Error performing web search: {e}"
```

- [ ] **Step 2: Verify it manually (loads real `.env`, makes a real network call)**

```bash
python3 -c "
from dotenv import load_dotenv
load_dotenv()
from tools.web_search import search
print(search('current weather in Mumbai'))
"
```

Expected: 1-3 lines of real search results with titles, short summaries, and source URLs — not an error.

If you see `Error: TAVILY_API_KEY is not set in .env`, re-check Task 2, Step 3.

- [ ] **Step 3: Commit**

```bash
git add tools/web_search.py
git commit -m "feat: add Tavily-backed web search tool"
```

---

### Task 6: `agent.py` — Gemini tool-calling loop

**Files:**
- Create: `agent.py`

**Interfaces:**
- Consumes: `read_file`, `write_file` from `tools/file_ops.py` (Task 3); `run_python_code` from `tools/code_exec.py` (Task 4); `search` from `tools/web_search.py` (Task 5); `GEMINI_API_KEY` from environment (Task 2).
- Produces: `respond(message: str, history: list) -> str`, where `history` is a list of `{"role": "user" | "assistant", "content": str}` dicts (Gradio's `type="messages"` format).

- [ ] **Step 1: Write `agent.py`**

```python
import os
from google import genai
from google.genai import types

from tools.file_ops import read_file, write_file
from tools.code_exec import run_python_code
from tools.web_search import search

_client = None

SYSTEM_INSTRUCTION = (
    "You are a helpful AI assistant with access to tools: searching the web, "
    "reading/writing files in a sandboxed workspace, and running Python code. "
    "Use a tool whenever it would help you answer accurately. Briefly mention "
    "in your final answer which tools you used, if any."
)


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set in .env")
        _client = genai.Client(api_key=api_key)
    return _client


def respond(message: str, history: list) -> str:
    client = _get_client()

    contents = []
    for turn in history:
        role = "user" if turn["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=turn["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part(text=message)]))

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[read_file, write_file, run_python_code, search],
            ),
        )
        return response.text
    except Exception as e:
        return f"Something went wrong talking to Gemini: {e}"
```

Note: if `gemini-2.5-flash` errors as an unknown model, check `https://ai.google.dev/gemini-api/docs/models` for the current free-tier flash model name and swap it in here.

- [ ] **Step 2: Verify it manually (real network call to Gemini)**

```bash
python3 -c "
from dotenv import load_dotenv
load_dotenv()
from agent import respond
print(respond('What is 2 + 2? Answer in one short sentence.', []))
"
```

Expected: a short, correct text answer (e.g. "2 + 2 is 4.") — not an error.

- [ ] **Step 3: Verify tool-calling works end to end**

```bash
python3 -c "
from dotenv import load_dotenv
load_dotenv()
from agent import respond
print(respond('Run Python code that prints the first 5 square numbers.', []))
"
```

Expected: an answer containing the correct numbers (1, 4, 9, 16, 25), showing Gemini used the `run_python_code` tool rather than just guessing.

- [ ] **Step 4: Commit**

```bash
git add agent.py
git commit -m "feat: add Gemini tool-calling agent loop"
```

---

### Task 7: `app.py` — Gradio chat interface

**Files:**
- Create: `app.py`

**Interfaces:**
- Consumes: `respond(message: str, history: list) -> str` from `agent.py` (Task 6).
- Produces: a running local web app.

- [ ] **Step 1: Write `app.py`**

```python
from dotenv import load_dotenv

load_dotenv()

import gradio as gr
from agent import respond

demo = gr.ChatInterface(
    fn=respond,
    type="messages",
    title="Agent_Chintu",
    description="A free, tool-using AI chat agent (web search, files, code execution).",
)

if __name__ == "__main__":
    demo.launch()
```

- [ ] **Step 2: Run the app**

```bash
python3 app.py
```

Expected: terminal prints a local URL (e.g. `http://127.0.0.1:7860`); it opens in your browser automatically, or you can open it manually.

- [ ] **Step 3: Manually test the full checklist from the spec**

In the browser chat box, try each of these and confirm the described result, then stop the app with `Ctrl+C` when done:

1. Type `What is 2+2` — answered directly, no tool needed.
2. Type `What's in the news today` — agent searches the web and answers using real results.
3. Type `Save a note that says "hello world" to notes.txt` — agent confirms it saved the file; check `workspace/notes.txt` now exists with that content.
4. Type `Run Python code that prints the first 10 prime numbers` — agent returns the correct 10 primes.
5. Type `Read a file called doesnotexist.txt` — agent reports the file doesn't exist, no crash.

- [ ] **Step 4: Commit**

```bash
git add app.py
git commit -m "feat: add Gradio chat interface wiring UI to the agent"
```

---

### Task 8: Finalize README

**Files:**
- Modify: `README.md`

**Interfaces:** None — documentation only.

- [ ] **Step 1: Replace `README.md` with the full version**

```markdown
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

## Project structure

- `app.py` — starts the Gradio chat UI
- `agent.py` — talks to Gemini, wires up the tools
- `tools/` — one file per tool (web search, file ops, code execution)
- `workspace/` — sandbox folder the file tool reads/writes in
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: write full README with setup and usage instructions"
```

---

### Task 9: Push to GitHub

**Files:** None — this is a git/GitHub operation, not a code change.

**Interfaces:** None.

- [ ] **Step 1: Confirm with the user before doing anything in this task**

This task creates a repository on GitHub and pushes code to it — a public/shared action. Stop and get explicit go-ahead (and confirm public vs. private) before running any command below.

- [ ] **Step 2: Create the GitHub repository**

Using GitHub CLI (`gh`), once confirmed:

```bash
gh repo create Agent_Chintu --private --source=. --remote=origin
```

(swap `--private` for `--public` if the user wants it public — good for a portfolio piece employers can see)

- [ ] **Step 3: Push**

```bash
git push -u origin main
```

- [ ] **Step 4: Verify**

```bash
gh repo view --web
```

Confirms the repo opened in the browser shows all committed files.
