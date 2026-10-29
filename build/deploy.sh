#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
OSSUTIL="$SCRIPT_DIR/ossutil64"

if [ ! -x "$OSSUTIL" ]; then
    echo "ossutil64 is missing or not executable: $OSSUTIL" >&2
    exit 1
fi

if ! command -v hugo >/dev/null 2>&1; then
    echo "hugo not found in PATH" >&2
    exit 1
fi

if [[ -z "${endpoint:-}" || -z "${accesskeyid:-}" || -z "${accesskeysecret:-}" ]]; then
    echo "endpoint, accesskeyid, and accesskeysecret must be set" >&2
    exit 1
fi

BUILD_DIR=$(mktemp -d "${TMPDIR:-/tmp}/notes-hugo-build.XXXXXX")
cleanup() {
    rm -rf -- "$BUILD_DIR"
}
trap cleanup EXIT

echo "Building production site into a temporary directory"
cd "$SCRIPT_DIR/.."
hugo --environment=production --minify --destination "$BUILD_DIR"

"$OSSUTIL" sync -f --update --delete "$BUILD_DIR/" oss://binlin-notes/ \
    -e "$endpoint" -i "$accesskeyid" -k "$accesskeysecret"

"$OSSUTIL" set-meta oss://binlin-notes/ Cache-Control:max-age=315360000000 \
    -u -r -f -e "$endpoint" -i "$accesskeyid" -k "$accesskeysecret"

# echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/css Cache-Control:max-age=315360000000 --include "*.css" -u -r -f"
# "$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/css Cache-Control:max-age=315360000000 --include "*.css" -u -r -f
# echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/img Cache-Control:max-age=315360000000 --include "*.jpg" --include "*.png" -u -r -f"
# "$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/img Cache-Control:max-age=315360000000 --include "*.jpg" --include "*.png" -u -r -f
# echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/js Cache-Control:max-age=315360000000 --include "*.js" -u -r -f"
# "$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/js Cache-Control:max-age=315360000000 --include "*.js" -u -r -f
