#!/usr/bin/env bash
# SmartSales OS — one dispatcher for the whole product. Run from anywhere:
#   bash run.sh <command>
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

usage() {
  cat <<'EOF'
SmartSales OS commands:
  bash run.sh demo [restaurant|clinic|shop]   # offline agent demo conversation
  bash run.sh chat [preset]                   # interactive agent chat (preset default: restaurant)
  bash run.sh audit                           # cost-audit demo report (markdown)
  bash run.sh audit-html                      # cost-audit demo report (HTML to dist/)
  bash run.sh simple [args...]                # أبسط حساب: سؤالين وناتج (عربي)
  bash run.sh pricing [args...]               # service pricing calculator
  bash run.sh leads                           # lead scoring demo
  bash run.sh test                            # run the test suite
  bash run.sh build                           # build dist/SmartSales-OS.zip
  bash run.sh serve [port]                    # serve the sales page (default 8000, 0.0.0.0)
  bash run.sh check                           # all self-checks: demos + tests + JSON + bundle
EOF
}

preset_file() {
  case "${1:-restaurant}" in
    restaurant) echo "agent/presets/restaurant.json" ;;
    clinic)     echo "agent/presets/clinic.json" ;;
    shop)       echo "agent/presets/shop.json" ;;
    *) echo "agent/presets/$1.json" ;;
  esac
}

cmd="${1:-}"; shift 2>/dev/null || true
case "$cmd" in
  demo)   python3 agent/smart_agent.py --business "$(preset_file "${1:-restaurant}")" --demo ;;
  chat)   python3 agent/smart_agent.py --business "$(preset_file "${1:-restaurant}")" ;;
  audit)  python3 tools/cost_audit.py --demo ;;
  audit-html)
    mkdir -p dist
    python3 tools/cost_audit.py --demo --format html --out dist/audit-report.html ;;
  simple)  python3 tools/simple_price.py "$@" ;;
  pricing) python3 tools/pricing_calculator.py "$@" ;;
  leads)   python3 leads/score_leads.py --demo ;;
  test)    python3 -m unittest discover -s tests -v ;;
  build)   bash build-bundle.sh ;;
  serve)   python3 -m http.server "${1:-8000}" --bind 0.0.0.0 --directory site ;;
  check)
    set -e
    python3 -m unittest discover -s tests 2>&1 | tail -3
    python3 agent/smart_agent.py --business agent/presets/restaurant.json --demo >/dev/null && echo "agent demo: OK"
    python3 tools/cost_audit.py --demo >/dev/null && echo "cost audit: OK"
    python3 leads/score_leads.py --demo >/dev/null && echo "lead scoring: OK"
    python3 tools/pricing_calculator.py >/dev/null && echo "pricing calc: OK"
    python3 tools/simple_price.py --demo >/dev/null && echo "simple price: OK"
    bash build-bundle.sh >/dev/null && echo "bundle build: OK"
    echo "check: all OK" ;;
  *) usage; exit 2 ;;
esac
