from pm_backend.ai import chat


def test_openrouter_two_plus_two() -> None:
    reply = chat("What is 2+2? Reply with just the number.")
    assert "4" in reply
