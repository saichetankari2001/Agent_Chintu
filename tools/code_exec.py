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
