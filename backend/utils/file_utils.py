# File/folder management utilities
import os

def ensure_dir(path: str):
    """Create directory if not exists."""
    if path and not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def write_file(path: str, content: str):
    """Write text content to file."""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
