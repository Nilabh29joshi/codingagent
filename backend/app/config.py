
import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BACKEND_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

SANDBOX_IMAGE = os.getenv(
    "SANDBOX_IMAGE",
    "coding-agent-sandbox:latest"
)

WORKSPACE_ROOT = Path(
    os.getenv(
        "WORKSPACE_ROOT",
        str(BACKEND_DIR / "workspaces")
    )
).resolve()

MAX_AGENT_STEPS = int(
    os.getenv("MAX_AGENT_STEPS", "12")
)

MAX_COMMAND_SECONDS = int(
    os.getenv("MAX_COMMAND_SECONDS", "20")
)