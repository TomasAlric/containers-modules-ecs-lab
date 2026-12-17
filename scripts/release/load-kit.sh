#!/usr/bin/env bash
set -euo pipefail

repository=TomasAlric/containers-terraform-certification
revision=a52ced224fd958eb352626ed42af4313c945d36e
kit_dir="$RUNNER_TEMP/release-kit"
git init -q "$kit_dir"
git -C "$kit_dir" fetch -q --depth=1 "https://github.com/$repository.git" "$revision"
test "$(git -C "$kit_dir" rev-parse FETCH_HEAD)" = "$revision"
git -C "$kit_dir" archive FETCH_HEAD kit/release | tar -x -C "$kit_dir"
(cd "$kit_dir/kit/release" && npm ci --ignore-scripts --no-audit --no-fund)
printf 'KIT_REPOSITORY=%s\nKIT_REVISION=%s\nKIT_ROOT=%s\n' "$repository" "$revision" "$kit_dir/kit" >> "$GITHUB_ENV"
