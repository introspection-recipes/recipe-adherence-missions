#!/usr/bin/env bash
# Clone Decagon's adherence-bench at the pinned release into bench/ and install it.
# bench/ is never committed: Decagon asks that copies stay out of training corpora.
set -euo pipefail

TAG=v1.0.0
COMMIT=5c8bfd63eab7865edccd8990c4da084dc418a2db
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -d "$ROOT/bench/.git" ]; then
  git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$TAG" \
    https://github.com/decagon-labs/adherence-bench.git "$ROOT/bench"
fi
actual="$(git -C "$ROOT/bench" rev-parse HEAD)"
if [ "$actual" != "$COMMIT" ]; then
  echo "bench/ is at $actual, expected $COMMIT ($TAG)" >&2
  exit 1
fi
(cd "$ROOT/bench" && uv sync --quiet)
echo "adherence-bench $TAG ready in bench/"
