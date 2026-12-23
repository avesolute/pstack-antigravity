#!/usr/bin/env bash
# Read-only lookup of Antigravity conversations scoped to the current project.
# Uses ConversationService/ListConversations via ANTIGRAVITY_LS_ADDRESS and
# ANTIGRAVITY_PROJECT_ID so transcript searches never leak across unrelated projects.
#
# Usage:
#   project-conversations.sh [--tsv|--json|--ids] [--limit N] [--no-archived]
set -euo pipefail

mode="tsv"
limit=100
include_archived="true"

while [ $# -gt 0 ]; do
  case "$1" in
    --tsv) mode="tsv"; shift ;;
    --json) mode="json"; shift ;;
    --ids) mode="ids"; shift ;;
    --limit) [ $# -ge 2 ] || { echo "error: --limit needs a number" >&2; exit 2; }; limit="$2"; shift 2 ;;
    --no-archived) include_archived="false"; shift ;;
    -h|--help) sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
    *) echo "error: unknown option: $1" >&2; exit 2 ;;
  esac
done

if [ -z "${ANTIGRAVITY_LS_ADDRESS:-}" ] || [ -z "${ANTIGRAVITY_PROJECT_ID:-}" ]; then
  echo "warn: ANTIGRAVITY_LS_ADDRESS or ANTIGRAVITY_PROJECT_ID unset; cannot query ConversationService" >&2
  exit 1
fi

app_dir="${ANTIGRAVITY_APP_DATA_DIR:-$HOME/.gemini/antigravity}"
payload=$(jq -n \
  --arg pid "$ANTIGRAVITY_PROJECT_ID" \
  --argjson ps "$limit" \
  --argjson inc "$include_archived" \
  '{projectId: $pid, pageSize: $ps, includeArchived: $inc}')

if ! resp=$(curl -fsS --max-time 5 --noproxy '*' -X POST \
  "http://${ANTIGRAVITY_LS_ADDRESS}/product.v1.ConversationService/ListConversations" \
  -H "Content-Type: application/json" \
  -H "Connect-Protocol-Version: 1" \
  -H "x-antigravity-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN:-}" \
  -H "x-codeium-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN:-}" \
  -d "$payload" 2>&1); then
  echo "warn: ConversationService/ListConversations failed (if sandboxed, rerun outside sandbox): $resp" >&2
  exit 1
fi

case "$mode" in
  json)
    printf '%s\n' "$resp" | jq --arg dir "$app_dir" '
      [(.conversations // [])[] | {
        id,
        pinned: (.annotations.pinned // false),
        runState: (.state.runState // "UNKNOWN"),
        updateTime: (.state.updateTime // .metadata.createTime // ""),
        title: (.annotations.title // ""),
        transcript: ($dir + "/brain/" + .id + "/.system_generated/logs/transcript.jsonl")
      }]'
    ;;
  ids)
    printf '%s\n' "$resp" | jq -r '(.conversations // [])[].id'
    ;;
  tsv)
    printf "ID\tPINNED\tRUN_STATE\tUPDATED\tTITLE\tTRANSCRIPT\n"
    printf '%s\n' "$resp" | jq -r --arg dir "$app_dir" '
      (.conversations // [])[] |
      [
        .id,
        ((.annotations.pinned // false) | tostring),
        (.state.runState // "UNKNOWN"),
        (.state.updateTime // .metadata.createTime // "-"),
        ((.annotations.title // "-") | gsub("[\t\r\n]+"; " ")),
        ($dir + "/brain/" + .id + "/.system_generated/logs/transcript.jsonl")
      ] | @tsv'
    ;;
esac
