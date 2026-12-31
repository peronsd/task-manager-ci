#!/usr/bin/env bash
set -euo pipefail
tag="${GITHUB_REF_NAME:?Tag required}"
# Previous semver tag reachable from the parent of current tag (if any).
previous=""
if git rev-parse --verify "$tag^" >/dev/null 2>&1; then
  previous="$(git tag --merged "$tag^" --sort=-version:refname | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1 || true)"
fi
{
  printf '# Release %s\n\n' "$tag"
  if [ -n "$previous" ]; then
    printf 'Changes since %s\n\n' "$previous"
    git log --no-merges --format='- %s (%h)' "$previous..$tag"
  else
    printf 'Initial release\n\n'
    git log --no-merges --format='- %s (%h)' "$tag"
  fi
} > RELEASE_NOTES.md
cat RELEASE_NOTES.md
