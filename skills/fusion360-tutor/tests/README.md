# Testing the fusion360-tutor skill

Behavioral test suite consumed by the [`agent-test-harness`](https://github.com/anthropics/claude-plugins-official) plugin's `agent-testing` skill. Each scenario spawns a real `claude` CLI subagent and verifies the skill produces the expected output shape.

## Setup

Install the harness plugin first (one-time):

```bash
# From inside Claude Code:
/plugin marketplace add anthropics/claude-plugins-official
/plugin install agent-test-harness
```

Then update `suite.yaml`:
- Set `agent_dir` to a directory on your machine that has a populated `fusion360_videos/` library (or set `FUSION360_LIBRARY_DIR`).
- Update the `expected_behavior` on the trigger scenarios to reference concept names your indexed videos actually cover.

## Running

```bash
HARNESS=~/.claude/plugins/cache/agent-test-harness/agent-test-harness/0.3.0/scripts/run_test_suite.py

# Dry-run (free, validates YAML + paths):
uv run --with PyYAML --quiet python "$HARNESS" \
  "${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/tests/suite.yaml" --dry-run

# Full run (interactive — asks "Continue?" y/N, then timeout 1/2/3):
uv run --with PyYAML --quiet python "$HARNESS" \
  "${CLAUDE_PLUGIN_ROOT}/skills/fusion360-tutor/tests/suite.yaml"
```

Each test costs ~$0.25–0.35; a full run of the 3 default scenarios is ~$1. Cost scales linearly with scenarios.

## Scenario archetypes

The suite ships with one of each so you don't drift:

1. **Trigger** — the skill fires on a question in its domain and produces the two-section output.
2. **Gap** — the skill refuses to fabricate when a concept is missing from the library; uses the `## Library gap` template.
3. **Non-trigger** — the skill stays silent on adjacent prompts (weather, unrelated coding, trivia).

Add scenarios when you add videos or expand the taxonomy. Validate with `--dry-run` before paying for a full run.
