from pathlib import Path

def safe_path(workspace: Path, relative_path: str) -> Path:
    """Resolve a user/agent path and prevent escaping the task workspace."""
    if not relative_path or Path(relative_path).is_absolute():
        raise ValueError("Use a non-empty relative path inside the workspace.")
    target = (workspace / relative_path).resolve()
    if target != workspace and workspace not in target.parents:
        raise ValueError("Path is outside the workspace.")
    return target

def write_file(workspace: Path, path: str, content: str) -> str:
    target = safe_path(workspace, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Created/updated {path}"

def read_file(workspace: Path, path: str) -> str:
    target = safe_path(workspace, path)
    if not target.is_file():
        return f"File not found: {path}"
    return target.read_text(encoding="utf-8")[:20000]

def list_files(workspace: Path) -> str:
    entries = []
    for item in sorted(workspace.rglob("*")):
        if any(part in {".git", "__pycache__", "node_modules"} for part in item.parts):
            continue
        rel = item.relative_to(workspace)
        entries.append(("[DIR] " if item.is_dir() else "[FILE] ") + str(rel))
    return "\n".join(entries[:300]) or "Workspace is empty."
