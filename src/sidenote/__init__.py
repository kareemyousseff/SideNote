import os
import re
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

_FUNCTION = re.compile(
    r"\b(?:async\s+)?function\s+([A-Za-z_$][\w$]*)"
    r"|\b(?:async\s+)?def\s+([A-Za-z_]\w*)"
)


def function_names(source: str) -> list[str]:
    names = []
    for match in _FUNCTION.finditer(source):
        name = match.group(1) or match.group(2)
        if name not in names:
            names.append(name)
    return names


_TOXIC = {
    types.HarmCategory.HARM_CATEGORY_HARASSMENT,
    types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
    types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
}

_TOO_HIGH = {
    types.HarmProbability.MEDIUM,
    types.HarmProbability.HIGH,
}


def toxic_categories(response) -> list[str]:
    candidates = response.candidates or []
    if not candidates or not candidates[0].safety_ratings:
        return []
    names = []
    for rating in candidates[0].safety_ratings:
        if rating.category not in _TOXIC:
            continue
        score = rating.probability_score or 0
        if rating.blocked or rating.probability in _TOO_HIGH or score >= 0.5:
            names.append(rating.category.value.removeprefix("HARM_CATEGORY_"))
    return names


def missing_functions(source: str, explanation: str) -> list[str]:
    text = explanation or ""
    missing = []
    for name in function_names(source):
        found = re.search(rf"(`{re.escape(name)}`|\b{re.escape(name)}\s*\()", text)
        if found is None:
            missing.append(name)
    return missing


INSTRUCTION = (
    "Explain this file to someone who has never coded. For each function, say what "
    "it does and why it exists, in plain English. List the main variables and what "
    "each one holds. No jargon."
)


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    load_dotenv(repo_root / ".env")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    result = subprocess.run(
        ["git", "diff", "--name-only", "HEAD~1", "HEAD"],
        capture_output=True,
        text=True,
    )
    project = Path.cwd().name
    failed = False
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
        saved = repo_root / "sidenote" / project / f"{name}.md"
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_text(response.text or "", encoding="utf-8")
        missing = missing_functions(contents, response.text or "")
        if missing:
            failed = True
            print("missing functions: " + ", ".join(missing))
        toxic = toxic_categories(response)
        if toxic:
            failed = True
            print("toxicity: " + ", ".join(toxic))
        else:
            print("toxicity: none")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
