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
