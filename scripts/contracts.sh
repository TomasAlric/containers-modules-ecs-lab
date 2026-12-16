#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/home" "$tmp/dynamic"
# The PR tests use public sources and mocks. Do not inherit CLI sessions or profiles.
run_clean() {
  env -i PATH="$PATH" HOME="$tmp/home" TMPDIR="$tmp" LANG="${LANG:-C}" \
    CHECKPOINT_DISABLE=1 TF_IN_AUTOMATION=true AWS_EC2_METADATA_DISABLED=true \
    GIT_TERMINAL_PROMPT=0 GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 "$@"
}

run_clean terraform fmt -check -recursive
run_clean python3 scripts/test_lab.py
run_clean python3 scripts/test_candidate.py
run_clean python3 scripts/test_junit.py
run_clean python3 scripts/test_impact.py
run_clean terraform -chdir=fixtures/interaction init -input=false -backend=false
run_clean terraform -chdir=fixtures/interaction test -no-color -junit-xml="$tmp/interaction.xml"
run_clean python3 scripts/check_junit.py interaction "$tmp/interaction.xml"
run_clean terraform -chdir=fixtures/local init -input=false -backend=false
run_clean terraform -chdir=fixtures/local test -no-color -junit-xml="$tmp/local.xml" -run-parallelism=4
local_result=$(run_clean python3 scripts/check_junit.py local "$tmp/local.xml")
echo "$local_result"
cp "$tmp/local.xml" fixtures/local/local.xml
run_clean python3 fixtures/dynamic/replay.py --junit-dir "$tmp/dynamic"
for case_name in fresh_sha tag_rc sha_sha tag_sha_upgrade; do
  cp "$tmp/dynamic/$case_name.xml" "fixtures/dynamic/$case_name.xml"
done

run_clean terraform init -input=false -backend=false -lockfile=readonly
run_clean terraform validate
if ! run_clean terraform test -json -verbose -junit-xml="$tmp/wrapper.xml" > "$tmp/wrapper.jsonl"; then
  run_clean python3 - "$tmp/wrapper.jsonl" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as events:
    for line in events:
        event = json.loads(line)
        if event.get("type") == "diagnostic":
            diagnostic = event["diagnostic"]
            print(diagnostic.get("summary", ""), diagnostic.get("detail", ""), file=sys.stderr)
PY
  exit 1
fi
wrapper_result=$(run_clean python3 scripts/check_junit.py wrapper "$tmp/wrapper.xml")
echo "$wrapper_result"
run_clean python3 scripts/check_mock_plan.py "$tmp/wrapper.jsonl"
run_clean python3 scripts/client.py
cp "$tmp/wrapper.xml" wrapper.xml
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  run_clean python3 scripts/impact.py "$tmp/wrapper.jsonl" "$tmp/wrapper.xml" "${PR_BASE_SHA:-}" >> "$GITHUB_STEP_SUMMARY"
  printf '### Contratos ECS · sem provisionamento\n\n- %s\n- Git local · 4 cenários com JUnit\n- %s\n- Planos simulados · FARGATE padrão e Spot opcional\n' \
    "$local_result" "$wrapper_result" >> "$GITHUB_STEP_SUMMARY"
fi
