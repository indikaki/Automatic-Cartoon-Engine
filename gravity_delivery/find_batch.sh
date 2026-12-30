#!/usr/bin/env bash
set -euo pipefail
day="${1:?batch generation date required}"
[[ "$day" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]
name="Gravity-Clash-Day-$day"
# Only artifacts uploaded by main's daily workflow qualify.
result="$(gh api "repos/$GITHUB_REPOSITORY/actions/artifacts?name=$name&per_page=100")"
run="$(jq -r --arg name "$name" '[.artifacts[] | select(.name == $name and .expired == false and .workflow_run.head_branch == "main")] | sort_by(.created_at) | last | .workflow_run.id // empty' <<< "$result")"
if [[ -n "$run" ]]; then
  [[ "$run" =~ ^[0-9]+$ ]]
  workflow="$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run" --jq '.name')"
  [[ "$workflow" == "Gravity Clash Daily" ]]
fi
echo "artifact=$name" >> "$GITHUB_OUTPUT"
echo "run=$run" >> "$GITHUB_OUTPUT"
echo "Batch $day: ${run:-not yet rendered}"
