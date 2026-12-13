
import json

from pathlib import Path
from google import genai
from google.genai import types

from .config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    MAX_AGENT_STEPS
)

from .file_manager import (
    write_file,
    read_file,
    list_files
)

from .sandbox import run_in_sandbox

SYSTEM_PROMPT = """
You are an autonomous software coding agent.

Your job is to understand the user's request,
create code, execute it, test it and fix errors.

You have four tools:

1. write_file
2. read_file
3. list_files
4. run_command

Rules:
- Work only inside the assigned workspace.
- Use tools to create and modify files.
- Execute code only through run_command.
- Inspect errors and fix them.
- Run tests before declaring completion.
- Do not attempt internet access.
- Do not access secrets or host files.
- Do not claim tests passed unless you ran them.
- Finish with a summary of files and test results.
"""

def run_agent(prompt: str, workspace: Path) -> dict:

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing in backend/.env"
        )

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

    logs = []

    # TOOL 1: Create or update a file
    def create_file(path: str, content: str) -> str:
        """Create or update a project file.

        Args:
            path: Relative file path.
            content: Complete file content.
        """
        try:
            result = write_file(workspace, path, content)
            logs.append({
                "tool": "write_file",
                "input": {"path": path},
                "output": result
            })
            return result
        except Exception as exc:
            return f"File creation error: {exc}"

    # TOOL 2: Read a file
    def get_file(path: str) -> str:
        """Read a project file.

        Args:
            path: Relative file path.
        """
        try:
            result = read_file(workspace, path)
            logs.append({
                "tool": "read_file",
                "input": {"path": path},
                "output": result
            })
            return result
        except Exception as exc:
            return f"File reading error: {exc}"

    # TOOL 3: List project files
    def get_files() -> str:
        """List all files in the project workspace."""
        result = list_files(workspace)

        logs.append({
            "tool": "list_files",
            "input": {},
            "output": result
        })

        return result

    # TOOL 4: Execute command in Docker
    def execute_command(command: str) -> str:
        """Execute a command inside the restricted Docker sandbox.

        Args:
            command: Shell command to execute.
        """
        result = run_in_sandbox(workspace, command)

        logs.append({
            "tool": "run_command",
            "input": {"command": command},
            "output": result
        })

        return json.dumps(result)

    # Give Gemini access to our Python functions
    tools = [
        create_file,
        get_file,
        get_files,
        execute_command
    ]

    # Ask Gemini to perform the task and use tools
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=tools,
            temperature=0.2,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    maximum_remote_calls=MAX_AGENT_STEPS
                )
            )
        )
    )

    return {
        "answer": response.text or "Agent finished without a text response.",
        "logs": logs,
        "files": list_files(workspace)
    }