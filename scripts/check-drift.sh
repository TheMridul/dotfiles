#!/bin/bash
# List live config files that no longer match this repository. Read-only.
# UNLINKED: same content, but a copy. DIFFERS: content changed. MISSING: not live.
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
for package in */; do
  package=${package%/}
  case $package in agents|claude|fonts|scripts) continue ;; esac
  while IFS= read -r file; do
    live=$HOME/${file#*/}
    if [[ -e $live && $(readlink -f "$live") == "$PWD/$file" ]]; then continue
    elif [[ ! -e $live ]]; then echo "MISSING   $file"
    elif cmp -s "$file" "$live"; then [[ $1 == --all ]] && echo "UNLINKED  $file"
    else echo "DIFFERS   $file"
    fi
  done < <(git ls-files "$package")
done
exit 0
