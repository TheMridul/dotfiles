#!/usr/bin/env bash
# Read-only audit of a repo's git worktrees. Prints one tab-separated row per
# worktree with a suggested bucket. It fetches the base branch and removes
# nothing. See ../SKILL.md for what each bucket means.
#
# Usage: worktree-audit.sh [-b <base-ref>] [repo-path]
set -uo pipefail

recent_days=4
base=""
while (( $# )); do
  case $1 in
    -b|--base) base=${2:?"-b needs a ref"}; shift 2 ;;
    -h|--help) sed -n '2,/^set /p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
    -*) echo "unknown option: $1" >&2; exit 2 ;;
    *) break ;;
  esac
done

cd "${1:-.}" && git rev-parse --git-dir >/dev/null || exit 1
main=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
current=$(git rev-parse --show-toplevel 2>/dev/null)

[[ -n $base ]] || base=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null) || base=origin/main
if [[ $base == origin/* ]]; then
  git fetch -q origin "+refs/heads/${base#origin/}:refs/remotes/$base" ||
    echo "warn: could not fetch $base; merge state may be stale" >&2
fi
git rev-parse -q --verify "$base^{commit}" >/dev/null || { echo "no base ref: $base" >&2; exit 1; }

# Squash merges leave no ancestry, so pull request state is the real signal.
prs_ok=1
prs=$(gh pr list --state all --limit 3000 --json number,state,headRefName,headRefOid 2>/dev/null) ||
  { prs='[]'; prs_ok=0; echo "warn: gh could not list pull requests" >&2; }

# Working directories of every process we can read.
cwds=$(readlink /proc/[0-9]*/cwd 2>/dev/null | sort -u)
# Every command and working directory from recent Claude and Codex sessions.
# Reading only those skips paths that merely showed up in command output. The
# session running this audit is left out, since it names the paths it checks.
used=$(mktemp)
trap 'rm -f "$used"' EXIT
find ~/.claude/projects ~/.codex/sessions -name '*.jsonl' -mtime "-$recent_days" \
  ! -path "*${CLAUDE_CODE_SESSION_ID:-no-session}*" -print0 2>/dev/null |
  xargs -0 -r jq -rR 'fromjson? | objects
    | (.cwd, (.payload? | objects | .cwd, .arguments, .input),
       (.message? | objects | .content | arrays | .[] | objects
        | select(.type == "tool_use") | .input))
    | .. | strings' 2>/dev/null | sed "s#~/#$HOME/#g" | grep -F / | sort -u >"$used"
[[ -s $used ]] || echo "warn: found no recent agent sessions to check" >&2

# True when a recent session worked in this path, from any folder.
recent_chat() {
  local escaped
  escaped=$(sed 's/[][\\.*^$+?(){}|]/\\&/g' <<<"$1")
  grep -qE -- "$escaped([^[:alnum:]_.-]|\$)" "$used"
}

# True when an ignored env file here is missing from, or differs from, main.
own_env() {
  local file
  while IFS= read -r -d '' file; do
    cmp -s "$1/$file" "$main/$file" || return 0
  done < <(git -C "$1" ls-files -z --others --ignored --exclude-standard -- '.env*' '**/.env*' \
    ':!**/node_modules/**')
  return 1
}

echo "# base: $base" >&2
printf 'SIZE\tAGE\tBUCKET\tPR\tBRANCH\tWORKTREE\tWHY\n'
git worktree list --porcelain | awk '
  /^worktree / { path = substr($0, 10); locked = 0 }
  /^locked/ { locked = 1 }
  /^$/ { print locked "\t" path }' |
while IFS=$'\t' read -r locked wt; do
  [[ $wt == "$main" ]] && continue
  if ! head=$(git -C "$wt" rev-parse HEAD 2>/dev/null) || ! changes=$(git -C "$wt" status --porcelain 2>/dev/null); then
    printf '?\t?\treview\t-\t-\t%s\tcannot read this worktree\n' "$wt"
    continue
  fi
  size=$(du -sh "$wt" 2>/dev/null | cut -f1)
  age=$(( ($(date +%s) - $(git -C "$wt" log -1 --format=%ct)) / 86400 ))d
  branch=$(git -C "$wt" symbolic-ref -q --short HEAD || echo detached)

  # An open pull request wins over older closed ones on the same branch name.
  pr=$(jq -r --arg b "$branch" '[.[] | select(.headRefName == $b)]
    | (map(select(.state == "OPEN")) + sort_by(-.number)) | .[0] // empty
    | "#\(.number)/\(.state)"' <<<"$prs")

  # Merged means these exact commits: HEAD is in the base, or HEAD is in the
  # final head of a merged pull request. Later local commits fail both.
  merged=""
  if git merge-base --is-ancestor "$head" "$base"; then
    merged="in $base"
  else
    while read -r number oid; do
      if [[ $oid == "$head" ]] || git merge-base --is-ancestor "$head" "$oid" 2>/dev/null; then
        merged="merged in #$number"
        break
      fi
    done < <(jq -r --arg b "$branch" --arg h "$head" '.[]
      | select(.state == "MERGED" and (.headRefName == $b or .headRefOid == $h))
      | "\(.number) \(.headRefOid)"' <<<"$prs")
  fi

  if (( locked )) || [[ $wt == "$current" ]] ||
    awk -v p="$wt" '$0 == p || index($0, p "/") == 1 { f = 1 } END { exit !f }' <<<"$cwds"; then
    bucket=hold-in-use why="locked, current, or a process is running there"
  elif [[ -n $changes ]]; then
    bucket=hold-changes why="$(wc -l <<<"$changes") changed or untracked files"
  elif own_env "$wt"; then
    bucket=hold-env why="ignored .env file differs from the main checkout"
  elif [[ $pr == */OPEN ]]; then
    bucket=hold-open-pr why="open pull request"
  elif recent_chat "$wt"; then
    bucket=hold-recent why="agent session in the last $recent_days days"
  elif [[ -z $merged ]]; then
    bucket=review why="$(git rev-list --count "$base..$head") commits not in $base"
  elif (( ! prs_ok )); then
    bucket=review why="$merged, but pull requests could not be checked"
  else
    bucket=candidate why="$merged"
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$size" "$age" "$bucket" "${pr:--}" "$branch" "$wt" "$why"
done | sort -t$'\t' -k3,3 -k1,1rh
