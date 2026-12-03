import os
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

INSTRUCTION = (
    "Explain this file to someone who has never coded. For each function, say what "
    "it does and why it exists, in plain English. List the main variables and what "
    "each one holds. No jargon."
)


def main() -> None:
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    result = subprocess.run(
        ["git", "diff", "--name-only", "HEAD~1", "HEAD"],
        capture_output=True,
        text=True,
    )
    for name in result.stdout.splitlines():
        try:
            with open(name, encoding="utf-8") as f:
                contents = f.read()
        except FileNotFoundError:
            continue
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=INSTRUCTION),
        )
        print(name)
        print(response.text, end="")


if __name__ == "__main__":
    main()
