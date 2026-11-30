"""
SkillBridge AI - Skill Registry
Discovers, validates, and manages version-controlled skills from SKILL.md definitions.
"""
import os
import re
import yaml
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("skillbridge.orchestration.skill_registry")


class SkillMetadata(BaseModel):
    name: str
    description: str
    path: str
    triggers: List[str] = Field(default_factory=list)
    version: str = "1.0.0"
    instructions_markdown: str = ""


class SkillRegistry:
    """
    Central registry that scans and loads skills from the local filesystem.
    Isolates skill definitions from execution logic.
    """

    def __init__(self, skills_dir: Optional[str] = None):
        if not skills_dir:
            # Look relative to project root or workspace
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # current_dir is backend/app/orchestration -> project root is ../../../
            project_root = os.path.abspath(os.path.join(current_dir, "..", "..", ".."))
            skills_dir = os.path.join(project_root, "skills")
        self.skills_dir = skills_dir
        self._skills: Dict[str, SkillMetadata] = {}
        self.reload_skills()

    def reload_skills(self) -> None:
        """Discovers and parses all SKILL.md files in the skills directory."""
        self._skills.clear()
        if not os.path.exists(self.skills_dir):
            logger.warning(f"Skills directory '{self.skills_dir}' does not exist.")
            return

        for item in os.listdir(self.skills_dir):
            skill_folder = os.path.join(self.skills_dir, item)
            if not os.path.isdir(skill_folder):
                continue

            skill_md_path = os.path.join(skill_folder, "SKILL.md")
            if os.path.isfile(skill_md_path):
                try:
                    metadata = self._parse_skill_file(skill_md_path)
                    if metadata:
                        self._skills[metadata.name] = metadata
                        logger.info(f"Registered skill: '{metadata.name}' from {skill_md_path}")
                except Exception as e:
                    logger.error(f"Failed to parse skill at {skill_md_path}: {e}")

    def _parse_skill_file(self, filepath: str) -> Optional[SkillMetadata]:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # Extract YAML frontmatter
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
        if not match:
            logger.warning(f"Missing YAML frontmatter in {filepath}")
            return None

        frontmatter_str, markdown_body = match.group(1), match.group(2)
        frontmatter = yaml.safe_load(frontmatter_str) or {}

        name = frontmatter.get("name")
        if not name:
            logger.warning(f"Skill file {filepath} has no 'name' field.")
            return None

        desc = frontmatter.get("description", "").strip()

        # Derive keywords/triggers from description or explicit triggers
        triggers = frontmatter.get("triggers", [])
        if not triggers:
            # Extract common trigger phrases from description quotes
            quoted = re.findall(r'"([^"]+)"', desc)
            triggers = [q.lower() for q in quoted]

        # Add sensible defaults if none extracted
        if name == "weekly-study-notes" and not triggers:
            triggers = ["study notes", "weekly notes", "class notes", "make study notes from this"]
        elif name == "financial-summary" and not triggers:
            triggers = ["financial summary", "monthly summary", "ledger", "accounting summary", "prepare this month's summary"]

        return SkillMetadata(
            name=name,
            description=desc,
            path=filepath,
            triggers=triggers,
            version=frontmatter.get("version", "1.0.0"),
            instructions_markdown=markdown_body.strip(),
        )

    def get_skill(self, name: str) -> Optional[SkillMetadata]:
        return self._skills.get(name)

    def list_skills(self) -> List[SkillMetadata]:
        return list(self._skills.values())

    def find_skill_by_trigger(self, query: str) -> Optional[SkillMetadata]:
        """Matches a user query string against registered skill triggers."""
        q_lower = query.lower()
        # Direct trigger phrase matching
        for skill in self._skills.values():
            for trigger in skill.triggers:
                if trigger in q_lower:
                    return skill
        return None


# Global singleton instance
skill_registry = SkillRegistry()
