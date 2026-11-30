"""
Tests for Skill Registry - Skill Discovery, Frontmatter Parsing, Trigger Matching.
"""
from app.orchestration.skill_registry import SkillRegistry


def test_registry_discovers_skills():
    registry = SkillRegistry()
    skills = registry.list_skills()
    skill_names = [s.name for s in skills]

    assert "weekly-study-notes" in skill_names
    assert "financial-summary" in skill_names


def test_registry_parses_frontmatter():
    registry = SkillRegistry()
    study_skill = registry.get_skill("weekly-study-notes")
    assert study_skill is not None
    assert "study notes" in [t.lower() for t in study_skill.triggers]
    assert len(study_skill.instructions_markdown) > 50

    fin_skill = registry.get_skill("financial-summary")
    assert fin_skill is not None
    assert "monthly summary" in [t.lower() for t in fin_skill.triggers] or "financial summary" in [t.lower() for t in fin_skill.triggers]


def test_registry_trigger_matching():
    registry = SkillRegistry()
    match1 = registry.find_skill_by_trigger("make study notes from this")
    assert match1 is not None
    assert match1.name == "weekly-study-notes"

    match2 = registry.find_skill_by_trigger("prepare this month's summary for DEMO Trading")
    assert match2 is not None
    assert match2.name == "financial-summary"
