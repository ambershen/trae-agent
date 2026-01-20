from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class SkillMetadata:
    name: str
    description: str
    location: Path
    root_dir: Path


@dataclass(frozen=True)
class SkillDiscoveryResult:
    skills: list[SkillMetadata]
    errors: list[str]


def _strip_yaml_scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and (
        (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'"))
    ):
        return value[1:-1]
    return value


def _parse_simple_yaml_frontmatter(frontmatter_lines: list[str]) -> dict[str, object]:
    result: dict[str, object] = {}
    i = 0
    while i < len(frontmatter_lines):
        line = frontmatter_lines[i]
        raw = line.rstrip("\n")
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue

        if ":" not in raw:
            i += 1
            continue

        key, rest = raw.split(":", 1)
        key = key.strip()
        rest = rest.strip()

        if rest in {"|", ">"}:
            style = rest
            i += 1
            block_lines: list[str] = []
            while i < len(frontmatter_lines):
                next_line = frontmatter_lines[i]
                if next_line.startswith(" ") or next_line.startswith("\t"):
                    block_lines.append(next_line.lstrip("\t ").rstrip("\n"))
                    i += 1
                elif not next_line.strip():
                    block_lines.append("")
                    i += 1
                else:
                    break
            if style == "|":
                result[key] = "\n".join(block_lines).rstrip("\n")
            else:
                result[key] = " ".join([s for s in block_lines if s != ""]).strip()
            continue

        result[key] = _strip_yaml_scalar(rest)
        i += 1
    return result


def _parse_skill_frontmatter(skill_md_path: Path) -> tuple[dict[str, object] | None, str | None]:
    try:
        content = skill_md_path.read_text(encoding="utf-8")
    except Exception as e:
        return None, f"Failed reading {skill_md_path}: {e}"

    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, f"Missing YAML frontmatter in {skill_md_path}"

    end_index = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_index = i
            break

    if end_index is None:
        return None, f"Unterminated YAML frontmatter in {skill_md_path}"

    frontmatter_lines = lines[1:end_index]
    if not any(l.strip() for l in frontmatter_lines):
        return None, f"Empty YAML frontmatter in {skill_md_path}"

    parsed = _parse_simple_yaml_frontmatter(frontmatter_lines)
    return parsed, None


def discover_skills(project_root: str | Path) -> SkillDiscoveryResult:
    root = Path(project_root).expanduser().resolve()
    skills_root = root / ".trae" / "skills"
    if not skills_root.exists() or not skills_root.is_dir():
        return SkillDiscoveryResult(skills=[], errors=[])

    skills: list[SkillMetadata] = []
    errors: list[str] = []

    for child in sorted(skills_root.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir():
            continue
        skill_md = child / "SKILL.md"
        if not skill_md.exists() or not skill_md.is_file():
            continue

        frontmatter, err = _parse_skill_frontmatter(skill_md)
        if err:
            errors.append(err)
            continue

        name = frontmatter.get("name") if frontmatter else None
        description = frontmatter.get("description") if frontmatter else None

        if not isinstance(name, str) or not name.strip():
            errors.append(f"Missing or invalid 'name' in {skill_md}")
            continue
        if not isinstance(description, str) or not description.strip():
            errors.append(f"Missing or invalid 'description' in {skill_md}")
            continue

        skills.append(
            SkillMetadata(
                name=name.strip(),
                description=description.strip(),
                location=skill_md.resolve(),
                root_dir=child.resolve(),
            )
        )

    return SkillDiscoveryResult(skills=skills, errors=errors)


def render_available_skills_xml(skills: list[SkillMetadata]) -> str:
    if not skills:
        return ""

    parts: list[str] = ["<available_skills>"]
    for skill in skills:
        parts.extend(
            [
                "  <skill>",
                "    <name>",
                f"      {escape(skill.name)}",
                "    </name>",
                "    <description>",
                f"      {escape(skill.description)}",
                "    </description>",
                "    <location>",
                f"      {escape(str(skill.location))}",
                "    </location>",
                "  </skill>",
            ]
        )
    parts.append("</available_skills>")
    return "\n".join(parts)
