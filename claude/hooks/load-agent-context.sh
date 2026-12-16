#!/bin/bash
set -euo pipefail

input=$(cat)
cwd=$(jq -r '.cwd // empty' <<<"$input")
[[ -n $cwd && -d $cwd ]] || exit 0

dir=$(realpath "$cwd")
home=$(realpath "$HOME")

# Nearest project root is the closest ancestor with an AGENTS.md, excluding
# $HOME itself — the file there is the user-wide layer, reported separately.
project_root=""
while :; do
  if [[ $dir != "$home" && -f $dir/AGENTS.md ]]; then
    project_root=$dir
    break
  fi
  [[ $dir == / ]] && break
  dir=$(dirname "$dir")
done

# Only what ~/AGENTS.md cannot say: where it is (Claude skips it when the cwd
# is outside ~), this machine, and this session's project. Its rules on memory
# and layout are not repeated here.
lines=()

[[ -f $home/AGENTS.md ]] &&
  lines+=("User-wide rules: $home/AGENTS.md. Read it unless it is already in your context.")

machine=$home/.agents/MACHINE.md
if [[ -f $machine ]]; then
  summary=$(sed -n 's/^description: //p' "$machine" | head -n1)
  lines+=("This machine: ${summary:-see the card}. Card: $machine, for machine or system tasks only.")
fi

[[ -n $project_root ]] &&
  lines+=("Project rules: $project_root/AGENTS.md, which wins over the user-wide file. Project resources and memories: $project_root/.agents/.")

((${#lines[@]})) || exit 0

context=$(printf '%s\n' "${lines[@]}")
event=$(jq -r '.hook_event_name // "SessionStart"' <<<"$input")

jq -n --arg event "$event" --arg context "$context" \
  '{hookSpecificOutput: {hookEventName: $event, additionalContext: $context}}'
