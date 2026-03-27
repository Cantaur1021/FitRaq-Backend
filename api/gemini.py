"""
Gemini AI integration for generating structured activity plans.

Uses the google-generativeai SDK to call Gemini and returns a parsed
JSON activity plan that the frontend can render directly.
"""

import json
import logging
import os

import google.generativeai as genai

logger = logging.getLogger(__name__)

GEMINI_MODEL = "gemini-2.5-flash"

SYSTEM_INSTRUCTION = """You are a fitness plan generator for the Fitraq app.
You MUST return ONLY valid JSON — no markdown, no code fences, no prose.
The JSON must conform to the exact schema provided in the user prompt."""

PLAN_SCHEMA_DESCRIPTION = """\
Return a JSON object with this exact shape:
{
  "program_title": string,
  "summary": string,
  "current_week": 1,
  "weeks": [
    {
      "week": int,
      "focus": string,
      "goal": string,
      "days": [
        {
          "day": "Monday" | "Tuesday" | ... | "Sunday",
          "tasks": [
            {
              "type": "movement" | "nutrition" | "recovery" | "training",
              "label": string,
              "target": string | null,
              "is_required": bool
            }
          ]
        }
      ]
    }
  ]
}

Rules:
- Generate a 4-week plan.
- Each week must include days that match the user's training frequency.
- Rest days should still appear with a recovery task.
- Tasks should be concise and actionable.
- "target" is a short metric like "Easy pace" or "2,500 kcal" or null.
- All 7 days of the week must be included for each week.
"""


def generate_plan(user_data: dict, onboarding_data: dict, goal_branch: dict) -> dict | None:
    """
    Call Gemini to generate a structured activity plan.

    Returns the parsed plan dict on success, or None on failure.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        logger.warning("GEMINI_API_KEY is not set — skipping AI plan generation.")
        return None

    genai.configure(api_key=api_key)

    prompt = _build_prompt(user_data, onboarding_data, goal_branch)

    try:
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            system_instruction=SYSTEM_INSTRUCTION,
        )
        response = model.generate_content(prompt)

        text = response.text.strip()
        # Strip markdown fences if Gemini wraps the output
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3].strip()

        plan = json.loads(text)
        return plan

    except json.JSONDecodeError as exc:
        logger.error("Gemini returned invalid JSON: %s", exc)
        return None
    except Exception as exc:
        logger.error("Gemini API call failed: %s", exc)
        return None


def _build_prompt(user_data: dict, onboarding_data: dict, goal_branch: dict) -> str:
    """Build the user-facing prompt that includes profile + onboarding context."""
    parts = [
        "Generate a personalized 4-week fitness plan for the following user.\n",
        f"Name: {user_data.get('name', 'User')}",
        f"Age: {user_data.get('age', 'Unknown')}",
        f"Weight: {user_data.get('weight_kg', 'Unknown')} kg",
        f"Height: {user_data.get('height_cm', 'Unknown')} cm",
        f"Gender: {user_data.get('gender', 'Not specified')}",
        "",
        f"Primary goal: {onboarding_data.get('goal', 'General fitness')}",
        f"Training frequency: {onboarding_data.get('days', '3-4 days')}",
        f"Preferred movement: {onboarding_data.get('movement', 'Mix it up')}",
        f"Current level: {onboarding_data.get('level', 'Getting going')}",
        f"Biggest challenge: {onboarding_data.get('challenge', 'Staying consistent')}",
    ]

    if goal_branch:
        parts.append("")
        parts.append("Goal-specific preferences:")
        for key, value in goal_branch.items():
            label = key.replace("_", " ").title()
            parts.append(f"  {label}: {value}")

    parts.append("")
    parts.append(PLAN_SCHEMA_DESCRIPTION)

    return "\n".join(parts)
