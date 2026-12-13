import subprocess
from pathlib import Path
from .config import SANDBOX_IMAGE, MAX_COMMAND_SECONDS

def run_in_sandbox(workspace: Path, command: str) -> dict:
    """
    Execute an agent-provided command in a fresh, restricted Docker container.
    The workspace is the only host directory mounted, and it is mounted writable.
    """
    if not command or len(command) > 1500:
        return {"exit_code": 2, "stdout": "", "stderr": "Command is empty or too long."}

    args = [
        "docker", "run", "--rm",
        "--network", "none",
        "--memory", "512m",
        "--cpus", "1.0",
        "--pids-limit", "64",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--user", "1000:1000",
        "-v", f"{workspace}:/workspace:rw",
        "-w", "/workspace",
        SANDBOX_IMAGE,
        "sh", "-lc", command,
    ]
    try:
        result = subprocess.run(
            args, capture_output=True, text=True,
            timeout=MAX_COMMAND_SECONDS, check=False
        )
        return {
            "exit_code": result.returncode,
            "stdout": result.stdout[-12000:],
            "stderr": result.stderr[-12000:],
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "exit_code": 124,
            "stdout": (exc.stdout or "")[-12000:] if isinstance(exc.stdout, str) else "",
            "stderr": f"Command timed out after {MAX_COMMAND_SECONDS} seconds.",
        }
    except FileNotFoundError:
        return {"exit_code": 127, "stdout": "", "stderr": "Docker CLI was not found. Install Docker Desktop and ensure it is running."}
