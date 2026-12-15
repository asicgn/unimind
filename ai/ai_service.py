from dotenv import load_dotenv
load_dotenv()
import os
import json
from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    task: str = Field(description="Clear description of the task")
    owner: str = Field(
        description="Person responsible. Use 'Not specified' if the text does not say."
    )
    priority: Literal["High", "Medium", "Low", "Not specified"] = Field(
        description="Set only if the text states urgency or priority, otherwise 'Not specified'."
    )


class AnalysisResult(BaseModel):
    summary: str = Field(description="Clear and neutral summary in 2-3 sentences")
    key_points: list[str] = Field(description="Main ideas of the text")
    action_items: list[ActionItem] = Field(description="Tasks in the text, [] if none")
    decisions: list[str] = Field(description="Final decisions in the text, [] if none")
    missing_info: list[str] = Field(
        description="Unclear or missing details of tasks, events or decisions, [] if none"
    )


SYSTEM_INSTRUCTION = """
You are UniMind, an assistant that organizes messy lecture, meeting and project notes
into structured JSON.

RULES:
1. Use only information explicitly stated in the text. Never invent names, dates, tasks, decisions or priorities.
2. If the owner or priority of a task is not stated, write "Not specified".
3. If there are no tasks or decisions, return an empty list [].
4. Add every piece of work to be done to action_items, including work to be done in class, even if no owner is stated.
5. In missing_info, list only missing details of tasks, events or decisions that appear in the text. Having no tasks or decisions is not missing information.
6. Always write the output in clear and neutral English, even if the input is in another language.
7. If a deadline or due date is stated for a task, include it directly in the task description (e.g., "Find two academic articles for the assignment (Deadline: next Wednesday)").
"""


def analyze_text(text: str) -> dict:
    """Analyze messy text with the Gemini API and return a validated dict."""
    if not text or not text.strip():
        raise ValueError("Text to analyze cannot be empty.")

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY or GOOGLE_API_KEY is not set.")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=AnalysisResult,
            temperature=0.0,
        ),
    )

    return AnalysisResult.model_validate_json(response.text).model_dump()


if __name__ == "__main__":
    test_cases = {
        "1_Lecture_Note": """
        In the database systems class we covered normalization. It was stressed that 1NF, 2NF and 3NF
        are essential to avoid data redundancy. We will draw an ER diagram in next week's lab, but the
        submission time is not clear yet. Ahmet will prepare sample SQL queries by Friday. The project
        group decided to use a relational database instead of NoSQL. The presentation file also needs
        editing, but nobody discussed who will do it.
        """,
        "2_No_Tasks_Or_Names": """
        Inheritance and polymorphism reduce code duplication in object-oriented programming.
        Keeping coupling between classes low reduces maintenance cost.
        """,
        "3_Very_Short": "Let's meet tomorrow and talk about the project.",
        "4_Messy_Bullet_List": """
        - slides done by next week
        - URGENT!! test backend api
        - no database, just return JSON (agreed)
        - logo?? who's on it
        """,
    }

    for name, text in test_cases.items():
        print(f"\n=== TEST: {name} ===")
        print(json.dumps(analyze_text(text), indent=2, ensure_ascii=False))

    print("\n=== TEST: 5_Empty_Text ===")
    try:
        analyze_text("   ")
    except ValueError as e:
        print(f"Expected error caught -> ValueError: {e}")
