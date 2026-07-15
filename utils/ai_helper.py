import os
from anthropic import Anthropic


def analyze_failure(test_name: str, error_message: str) -> str:
    """
    Sends a failed test's name and error to Claude, asking for a short,
    plain-English hypothesis of the likely cause. Returns that text so
    it can be attached to the Allure report.

    Deliberately fails SAFE: if there's no API key configured, or the
    API call fails for any reason (network, rate limit, etc.), this
    returns a friendly message instead of crashing the test run. An
    AI helper should never be the thing that breaks your test suite.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "AI analysis skipped — no ANTHROPIC_API_KEY set in .env"

    try:
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"A Playwright test named '{test_name}' failed with "
                        f"this error:\n\n{error_message}\n\n"
                        "In 2-3 short sentences, give your best hypothesis "
                        "for the likely cause (e.g. locator changed, timing/"
                        "flakiness, real application bug, test data issue). "
                        "Be concise and practical, not generic."
                    ),
                }
            ],
        )
        return response.content[0].text
    except Exception as e:
        # Never let an AI-analysis failure mask the real test failure
        return f"AI analysis unavailable: {e}"