#!/usr/bin/env bash
# Verify the skills repos are linked via ../all-repos (../../all-repos from here).
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ALL_REPOS="$(cd "$HERE/../.." && pwd)/all-repos"
missing=0
for r in superpowers taste-skill ui-ux-pro-max-skill impeccable; do
  if [ -e "$ALL_REPOS/$r" ]; then
    echo "OK      $r -> $ALL_REPOS/$r"
  else
    echo "MISSING $r — run: $ALL_REPOS/run.sh setup"
    missing=1
  fi
done
[ "$missing" -eq 0 ] && echo "skills-kit: all linked" || echo "skills-kit: some missing (see above)"
exit "$missing"
