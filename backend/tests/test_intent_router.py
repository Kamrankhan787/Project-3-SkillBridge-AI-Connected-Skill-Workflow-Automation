"""
Tests for Natural Language Intent Router.
"""
from app.orchestration.intent_router import IntentRouter


def test_primary_study_notes_intent():
    router = IntentRouter()
    prompt = "Find this week's class notes in my Drive and make study notes from them."
    res = router.parse_intent(prompt)

    assert res.skill_name == "weekly-study-notes"
    assert res.needs_clarification is False
    assert res.confidence >= 0.8
    assert res.time_period == "this week"
    assert "class notes" in res.target_search_query.lower()


def test_accountant_workflow_intent():
    router = IntentRouter()
    prompt = "Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive."
    res = router.parse_intent(prompt)

    assert res.skill_name == "financial-summary"
    assert res.needs_clarification is False
    assert res.explicit_filename == "DEMO-ledger-March"
    assert res.entity_name == "DEMO Trading"
    assert "March" in (res.time_period or "")


def test_explicit_filename_variants():
    router = IntentRouter()

    res1 = router.parse_intent("Summarize the file named physics-notes.md for me")
    assert res1.explicit_filename == "physics-notes.md"

    res2 = router.parse_intent("Read the file called Q1-Expenses in my Drive and summarize")
    assert res2.explicit_filename == "Q1-Expenses"


def test_unsupported_request_rejection():
    router = IntentRouter()
    prompt = "Write a fictional poem about dragons flying over castles."
    res = router.parse_intent(prompt)

    assert res.skill_name is None
    assert res.needs_clarification is True
    assert "SkillBridge AI currently supports" in res.clarification_question
