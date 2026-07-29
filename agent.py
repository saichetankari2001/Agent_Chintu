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


def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(block.get("text", "") for block in content if isinstance(block, dict))
    return str(content)


def respond(message: str, history: list) -> str:
    client = _get_client()

    contents = []
    for turn in history:
        role = "user" if turn["role"] == "user" else "model"
        text = _extract_text(turn["content"])
        contents.append(types.Content(role=role, parts=[types.Part(text=text)]))
    contents.append(types.Content(role="user", parts=[types.Part(text=message)]))

    try:
        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[read_file, write_file, run_python_code, search],
            ),
        )
        return response.text
    except Exception as e:
        return f"Something went wrong talking to Gemini: {e}"
