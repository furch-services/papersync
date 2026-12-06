#!/usr/bin/env bash
# Make sure Read the Docs builds the docs for a release tag, even if its own
# webhook missed the tag: sync versions, activate the tag version, rebuild stable.
# Usage: RTD_TOKEN=... rtd-publish-release.sh <tag> <project-slug>...
set -euo pipefail

TAG="$1"; shift
API="https://app.readthedocs.org/api/v3"
AUTH=(-H "Authorization: Token ${RTD_TOKEN:?RTD_TOKEN is not set}")
VERSION_SLUG="$(echo "$TAG" | tr '[:upper:]' '[:lower:]')"

for PROJECT in "$@"; do
  echo "== ${PROJECT}: sync versions"
  curl -fsS -X POST "${AUTH[@]}" "${API}/projects/${PROJECT}/sync-versions/" > /dev/null

  echo "== ${PROJECT}: waiting for version ${VERSION_SLUG}"
  version_json=""
  for _ in $(seq 1 30); do
    if version_json="$(curl -fsS "${AUTH[@]}" "${API}/projects/${PROJECT}/versions/${VERSION_SLUG}/" 2>/dev/null)"; then
      break
    fi
    sleep 10
  done
  if [ -z "$version_json" ]; then
    echo "::error::Read the Docs project ${PROJECT} doesn't know ${TAG} after syncing"
    exit 1
  fi

  if [ "$(echo "$version_json" | jq -r '.active')" = "true" ]; then
    echo "== ${PROJECT}: ${VERSION_SLUG} already active, triggering a build"
    curl -fsS -X POST "${AUTH[@]}" "${API}/projects/${PROJECT}/versions/${VERSION_SLUG}/builds/" > /dev/null
  else
    echo "== ${PROJECT}: activating ${VERSION_SLUG} (starts a build)"
    curl -fsS -X PATCH "${AUTH[@]}" -H "Content-Type: application/json" \
      -d '{"active": true}' "${API}/projects/${PROJECT}/versions/${VERSION_SLUG}/" > /dev/null
  fi

  echo "== ${PROJECT}: rebuilding stable"
  curl -fsS -X POST "${AUTH[@]}" "${API}/projects/${PROJECT}/versions/stable/builds/" > /dev/null
done
