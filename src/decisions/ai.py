import json


DEFAULT_PROMPT = (
    "You are an assistant that helps a user make a decision. "
    "Analyze the decision data provided in JSON and produce a concise, "
    "actionable recommendation. Provide:\n"
    "1) Summary of options\n"
    "2) Key criteria and tradeoffs\n"
    "3) Suggested option with reasoning\n"
    "Keep it under 200 words. Give your answer in russian language"
)


def build_decision_prompt(decision_payload: dict, user_prompt: str | None = None) -> str:
    prompt = DEFAULT_PROMPT
    if user_prompt:
        prompt = f"{prompt}\n\nUser prompt: {user_prompt.strip()}"
    decision_json = json.dumps(decision_payload, ensure_ascii=True)
    return f"{prompt}\n\nDecision JSON:\n{decision_json}"
