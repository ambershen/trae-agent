## Goal
- Add Agent Skills (agentskills.io standard) support to Trae Agent.
- Skills live under `.trae/skills/` and are discoverable + loadable via `--skills`.

## Skill Model (per agentskills.io)
- **Discovery**: Scan `.trae/skills/*/SKILL.md`.
- **Low-token startup**: Parse only YAML frontmatter (`name`, `description`) from each `SKILL.md`.
- **Expose availability**: Inject a compact `<available_skills>` XML block into the system prompt, including absolute `<location>` paths to each `SKILL.md`.
- **Activation**:
  - **Explicit**: `--skills` pre-loads full SKILL instructions for specified skill names.
  - **Implicit**: With `<available_skills>` in the system prompt, the model can choose to activate a skill by reading its `<location>` (via existing shell capability).

## Code Changes
### 1) New skill discovery utilities
- Create a small module (e.g. `trae_agent/skills/`) that:
  - Finds skill folders under `<project_root>/.trae/skills/`.
  - Validates `SKILL.md` exists.
  - Parses frontmatter safely (between leading `---` markers) using existing YAML dependency.
  - Returns `[{name, description, location}]` with **absolute** `location`.

### 2) Inject `<available_skills>` into Trae system prompt
- Update `TraeAgent.new_task()` to:
  - Read `project_path` early.
  - Discover skills under that project.
  - Append `<available_skills>` to the system prompt before starting the LLM loop.
- Keep the injected block concise (name/description/location only).

### 3) Implement `--skills` explicit loading
- Define `--skills` as a **comma-separated list of skill names** (and support `all`).
- When provided:
  - Load full `SKILL.md` contents for those selected skills.
  - Append them to the system prompt in a dedicated section (e.g. `<invoked_skills>`), so the model follows the instructions immediately.

### 4) CLI + UX alignment
- Update `cli.py` option help text for `--skills` in both `run` and `interactive` to reflect the new meaning.
- Ensure the console “Task details” shows the selected skills list.

### 5) Fix small regressions surfaced during integration (so tests pass)
- Fix `Agent.run()` referencing undefined `skills`/`debug` variables by storing them on the Agent instance.
- Fix `GoogleClient.__init__` calling `BaseLLMClient.__init__` with wrong signature.

## Tests
- Add unit tests for:
  - Frontmatter parsing + discovery (valid skill, missing SKILL.md, missing frontmatter fields).
  - Prompt injection contains `<available_skills>` and the absolute `<location>` entries.
  - `--skills` explicitly injects full skill text for selected skills.

## Verification
- Run the existing unit test suite plus new tests.
- Quick manual smoke check: create a sample `.trae/skills/example-skill/SKILL.md`, run `trae-cli run ... --skills example-skill`, confirm the prompt contains invoked skill instructions and available skills metadata.
