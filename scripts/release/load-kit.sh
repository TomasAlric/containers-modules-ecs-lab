#!/usr/bin/env bash
set -euo pipefail

repository=TomasAlric/terraform-module-release-please-poc
revision=8cd5ac756453ac30c5988d1f55301d4246ed5d2f
kit_dir="$RUNNER_TEMP/release-kit"
git init -q "$kit_dir"
git -C "$kit_dir" fetch -q --depth=1 "https://github.com/$repository.git" "$revision"
test "$(git -C "$kit_dir" rev-parse FETCH_HEAD)" = "$revision"
git -C "$kit_dir" archive FETCH_HEAD kit/release | tar -x -C "$kit_dir"
npm ci --prefix "$kit_dir/kit/release" --ignore-scripts --no-audit --no-fund
printf 'KIT_REPOSITORY=%s\nKIT_REVISION=%s\nKIT_ROOT=%s\n' "$repository" "$revision" "$kit_dir/kit" >> "$GITHUB_ENV"
