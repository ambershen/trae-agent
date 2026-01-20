## Findings
- Deprecated configuration format: Legacy JSON config is explicitly marked deprecated in [legacy_config.md:L1-L84](file:///Users/bytedance/trae-agent-1/docs/legacy_config.md#L1-L84) (see the DEPRECATED notice at line 3). Replace with YAML config per README and the example file [trae_config.yaml.example](file:///Users/bytedance/trae-agent-1/trae_config.yaml.example).
- Deprecated/legacy compatibility code paths:
  - Legacy JSON loader: [LegacyConfig](file:///Users/bytedance/trae-agent-1/trae_agent/utils/legacy_config.py#L70-L166) parses `trae_config.json` (and carries legacy defaults). Replace by using the YAML-backed [Config.create](file:///Users/bytedance/trae-agent-1/trae_agent/utils/config.py#L186-L249) and YAML schemas (model_providers/models/agents).
  - YAML loader still routes `.json` files to legacy conversion: [Config.create](file:///Users/bytedance/trae-agent-1/trae_agent/utils/config.py#L186-L205) → [create_from_legacy_config](file:///Users/bytedance/trae-agent-1/trae_agent/utils/config.py#L305-L372). Replace by stopping use of `.json` configs and migrating to `.yaml`.
  - CLI fallback to JSON when YAML missing: [resolve_config_file](file:///Users/bytedance/trae-agent-1/trae_agent/cli.py#L28-L47) falls back from `*.yaml|*.yml` to `*.json`. Replace by ensuring `trae_config.yaml` exists (and, if you want stricter enforcement, removing the fallback).
- Deprecated artifacts kept for compatibility:
  - Deprecated example: [trae_config.json.example](file:///Users/bytedance/trae-agent-1/trae_config.json.example) should be replaced by [trae_config.yaml.example](file:///Users/bytedance/trae-agent-1/trae_config.yaml.example) for new users.
  - Tests exercising legacy format: [test_config.py](file:///Users/bytedance/trae-agent-1/tests/utils/test_config.py#L1-L80) and [test_trae_agent.py](file:///Users/bytedance/trae-agent-1/tests/agent/test_trae_agent.py#L1-L40) rely on LegacyConfig. Replace by constructing equivalent YAML configs and using `Config.create(config_string=...)` (or directly instantiating the dataclasses) once legacy support is removed.

## Non-findings (what I checked)
- No other “deprecated” markers, DeprecationWarnings, or obvious stdlib-deprecated modules (distutils/imp/cgi/asyncore/smtpd/pkg_resources/etc.) are used in `trae_agent/`.
- CI workflows and pre-commit hooks use current major action versions (e.g. checkout@v4, setup-python@v5) and don’t show deprecated configuration patterns.

## Plan to Address Deprecations (no edits done yet)
- Decide the repo policy for the deprecated JSON format:
  - Option A (soft deprecation): Keep JSON support for now, but improve the warning message, update docs to steer strongly to YAML, and add a clear removal target in docs.
  - Option B (hard deprecation): Remove JSON support entirely (loader, conversion, CLI fallback, JSON example, and legacy tests).
- Implement chosen policy:
  - If soft deprecation: keep `LegacyConfig` but add a single, consistent runtime warning when JSON is used; adjust README wording to avoid suggesting JSON except as migration reference.
  - If hard deprecation: remove `.json` branch in `Config.create`, delete `legacy_config.py` (and legacy doc/example if desired), remove CLI fallback behavior, and rewrite tests to use YAML.
- Verification:
  - Run unit tests and ensure config-related tests still pass.
  - Validate that CLI behavior matches the policy (either warns + works for JSON, or errors cleanly with migration guidance).
  - Ensure docs/examples remain accurate and consistent with the new policy.
