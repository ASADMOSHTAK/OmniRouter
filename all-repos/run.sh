#!/usr/bin/env bash
# all-repos/run.sh — one place to list / check / sync / run all 9 ASADMOSHTAK repos.
#
# Layout:
#   <parent-of-OmniRouter>/repos/<repo>   real clones (single store, no copies)
#   OmniRouter/all-repos/<repo>           symlinks into that store (this folder = "here")
#   OmniRouter/all-repos/OmniRouter       symlink to ".." (this repo itself)
#
# Symlinks are local-only (gitignored) and recreated by:  ./run.sh setup
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# SCRIPT_DIR = .../OmniRouter/all-repos  ->  store = .../repos
REPOS_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)/repos"
OWNER_URL="https://github.com/ASADMOSHTAK"

REPO_NAMES=(OmniRouter OmniRoute2 n8n impeccable Agent-Reach Trading-R1- superpowers taste-skill ui-ux-pro-max-skill)

usage() {
  cat <<'EOF'
الكل بمكان واحد هنا — all-repos/run.sh

Usage:
  ./run.sh setup          clone missing repos into ../repos + link them here
  ./run.sh list           table: repo, branch, HEAD, dirty files, size
  ./run.sh check          verify every clone is a valid git repo (exit 1 if any fails)
  ./run.sh status         git status --short --branch for every repo
  ./run.sh fetch          git fetch --all --prune for every repo
  ./run.sh sync           fetch + fast-forward pull (skips dirty repos and OmniRouter's arena/* branch)
  ./run.sh paths          print the real path of each repo
  ./run.sh run <repo> [args...]   run a repo with its native command (see README.md)
  ./run.sh run n8n | OmniRoute2 | OmniRouter | Trading-R1- | Agent-Reach | impeccable
  ./run.sh run taste-skill | superpowers | ui-ux-pro-max-skill   (skills packs: lists skills, no server)

Repos: OmniRouter OmniRoute2 n8n impeccable Agent-Reach Trading-R1- superpowers taste-skill ui-ux-pro-max-skill
EOF
}

path_for() { # $1=name -> path usable for git/cd (link if present, else store)
  local name="$1"
  if [ -L "$SCRIPT_DIR/$name" ] || [ -e "$SCRIPT_DIR/$name" ]; then
    printf '%s' "$SCRIPT_DIR/$name"
  elif [ "$name" = "OmniRouter" ]; then
    printf '%s' "$SCRIPT_DIR/.."
  else
    printf '%s' "$REPOS_DIR/$name"
  fi
}

real_for() { readlink -f "$(path_for "$1")" 2>/dev/null || path_for "$1"; }

is_repo() { [ -d "$(real_for "$1")/.git" ] || [ -f "$(real_for "$1")/.git" ]; }

cmd_setup() {
  mkdir -p "$REPOS_DIR"
  local name target
  for name in "${REPO_NAMES[@]}"; do
    if [ "$name" = "OmniRouter" ]; then
      ln -sfn .. "$SCRIPT_DIR/OmniRouter"
      echo "linked  OmniRouter -> .. (this repo)"
      continue
    fi
    target="$REPOS_DIR/$name"
    if [ ! -d "$target/.git" ]; then
      echo "cloning $name ..."
      git clone "$OWNER_URL/$name.git" "$target" || { echo "FAIL clone $name"; continue; }
    fi
    ln -sfn "$target" "$SCRIPT_DIR/$name"
    echo "linked  $name -> $target"
  done
}

cmd_list() {
  printf '%-22s %-28s %-12s %-6s %s\n' "REPO" "BRANCH" "HEAD" "DIRTY" "SIZE"
  local name p br head dirty size
  for name in "${REPO_NAMES[@]}"; do
    p="$(path_for "$name")"
    if is_repo "$name"; then
      br="$(git -C "$p" rev-parse --abbrev-ref HEAD 2>/dev/null)"
      head="$(git -C "$p" log -1 --format=%h 2>/dev/null)"
      dirty="$(git -C "$p" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
      size="$(du -sh "$(real_for "$name")" 2>/dev/null | cut -f1)"
      printf '%-22s %-28s %-12s %-6s %s\n' "$name" "$br" "$head" "$dirty" "$size"
    else
      printf '%-22s %s\n' "$name" "MISSING (run: ./run.sh setup)"
    fi
  done
}

cmd_check() {
  local fail=0 name p shallow
  for name in "${REPO_NAMES[@]}"; do
    p="$(path_for "$name")"
    if ! is_repo "$name"; then echo "FAIL  $name — not a git clone at $p"; fail=1; continue; fi
    if ! git -C "$p" rev-parse HEAD >/dev/null 2>&1; then echo "FAIL  $name — HEAD does not resolve"; fail=1; continue; fi
    shallow="$(git -C "$p" rev-parse --is-shallow-repository 2>/dev/null)"
    if [ "$name" = "OmniRouter" ] && [ "$shallow" = "true" ]; then
      echo "PASS  $name (platform checkout, shallow — expected)"
    else
      echo "PASS  $name (full clone: shallow=$shallow)"
    fi
  done
  [ "$fail" -eq 0 ] && echo "check: all 9 repos OK" || echo "check: SOME REPOS FAILED"
  return "$fail"
}

cmd_status() {
  local name
  for name in "${REPO_NAMES[@]}"; do
    echo "===== $name ====="
    if is_repo "$name"; then git -C "$(path_for "$name")" status --short --branch | head -20
    else echo "MISSING"; fi
  done
}

cmd_fetch() {
  local name
  for name in "${REPO_NAMES[@]}"; do
    is_repo "$name" || { echo "SKIP $name (missing)"; continue; }
    echo "fetch $name ..."; git -C "$(path_for "$name")" fetch --all --prune 2>&1 | tail -2
  done
}

cmd_sync() {
  local name p br dirty
  for name in "${REPO_NAMES[@]}"; do
    p="$(path_for "$name")"
    is_repo "$name" || { echo "SKIP $name (missing)"; continue; }
    dirty="$(git -C "$p" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
    br="$(git -C "$p" rev-parse --abbrev-ref HEAD 2>/dev/null)"
    if [ "$dirty" != "0" ]; then echo "SKIP $name (dirty: $dirty files)"; continue; fi
    case "$name:$br" in
      OmniRouter:arena/*) echo "SKIP $name (on session branch $br — fetch only, no pull)"; git -C "$p" fetch origin 2>&1 | tail -1 ;;
      *) echo "sync $name ($br) ..."; git -C "$p" pull --ff-only 2>&1 | tail -2 ;;
    esac
  done
}

cmd_paths() {
  local name
  for name in "${REPO_NAMES[@]}"; do printf '%-22s %s\n' "$name" "$(real_for "$name")"; done
}

need() { # $1=tool $2=hint
  command -v "$1" >/dev/null 2>&1 || { echo "ما موجود: '$1' — $2"; exit 2; }
}

cmd_run() {
  local name="${1:-}"; shift 2>/dev/null || true
  [ -n "$name" ] || { usage; exit 2; }
  is_repo "$name" || [[ " ${REPO_NAMES[*]} " == *" $name "* ]] || { echo "اسم مو معروف: $name"; usage; exit 2; }
  local dir; dir="$(real_for "$name")"
  [ -d "$dir" ] || { echo "موجود مو: $name — سوّي: ./run.sh setup"; exit 2; }

  case "$name" in
    OmniRouter)
      need uv "ثبّت uv (https://docs.astral.sh/uv/) — المشروع يحتاج Python >=3.12"
      cd "$dir" && exec uv run omni "$@"
      ;;
    OmniRoute2)
      need node "يحتاج Node >=22.22.2 <23 أو >=24 <27"
      [ -d "$dir/node_modules" ] || { echo "التعريفات مو مثبتة — سوّي داخل الريبو: npm install"; exit 2; }
      cd "$dir" && exec npm run dev -- "$@"
      ;;
    n8n)
      need pnpm "فعّل corepack: corepack enable pnpm"
      [ -d "$dir/node_modules" ] || { echo "التعريفات مو مثبتة — سوّي: pnpm install ثم pnpm build"; exit 2; }
      cd "$dir" && exec pnpm start "$@"
      ;;
    impeccable)
      need npm "ثبّت Node/npm"
      [ -d "$dir/node_modules" ] || { echo "التعريفات مو مثبتة — سوّي: npm install"; exit 2; }
      cd "$dir" && exec npm test -- "$@"
      ;;
    Agent-Reach)
      if command -v uv >/dev/null 2>&1; then cd "$dir" && exec uv run agent-reach "$@"
      elif [ -x "$dir/.venv/bin/agent-reach" ]; then exec "$dir/.venv/bin/agent-reach" "$@"
      else echo "سوّي داخل الريبو: uv sync   (أو: python3 -m pip install -e .)"; exit 2; fi
      ;;
    Trading-R1-)
      need uv "ثبّت uv — المشروع Python بـ uv"
      cd "$dir"
      if [ "$#" -eq 0 ]; then exec uv run trading-r1 serve --reload; else exec uv run trading-r1 "$@"; fi
      ;;
    taste-skill|superpowers|ui-ux-pro-max-skill)
      echo "$name — حزمة skills/agents، ما بيها سيرفر. المحتوى الجاهز للاستخدام:"
      local sd=""
      [ -d "$dir/skills" ] && sd="$dir/skills"
      [ -d "$dir/src" ] && [ -z "$sd" ] && sd="$dir/src"
      [ -n "$sd" ] && ls -1 "$sd"
      echo "files: $(find "$dir" -type f -not -path '*/.git/*' | wc -l | tr -d ' ')"
      echo "README: $dir/README.md"
      ;;
    *) echo "run for $name is not defined"; exit 2 ;;
  esac
}

case "${1:-}" in
  setup)  cmd_setup ;;
  list)   cmd_list ;;
  check)  cmd_check ;;
  status) cmd_status ;;
  fetch)  cmd_fetch ;;
  sync)   cmd_sync ;;
  paths)  cmd_paths ;;
  run|dev) shift; cmd_run "$@" ;;
  *) usage; exit 2 ;;
esac
