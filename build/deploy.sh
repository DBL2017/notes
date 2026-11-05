#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
PROJECT_DIR=$(cd -- "$SCRIPT_DIR/.." && pwd)
OSSUTIL="$SCRIPT_DIR/ossutil64"

if [ ! -x "$OSSUTIL" ]; then
    echo "ossutil64 is missing or not executable: $OSSUTIL" >&2
    exit 1
fi

if ! command -v hugo >/dev/null 2>&1; then
    echo "hugo not found in PATH" >&2
    exit 1
fi

if command -v python3 >/dev/null 2>&1; then
    PYTHON=$(command -v python3)
elif command -v python >/dev/null 2>&1; then
    PYTHON=$(command -v python)
else
    echo "python3 or python not found in PATH" >&2
    exit 1
fi

if [[ -z "${endpoint:-}" || -z "${accesskeyid:-}" || -z "${accesskeysecret:-}" ]]; then
    echo "endpoint, accesskeyid, and accesskeysecret must be set" >&2
    exit 1
fi

BUILD_DIR=$(mktemp -d "${TMPDIR:-/tmp}/notes-hugo-build.XXXXXX")
PYTHON_ENV=$(mktemp -d "${TMPDIR:-/tmp}/notes-python-env.XXXXXX")
cleanup() {
    rm -rf -- "$BUILD_DIR"
    rm -rf -- "$PYTHON_ENV"
}
trap cleanup EXIT

echo "Installing font subset dependencies in a temporary virtual environment"
"$PYTHON" -m venv "$PYTHON_ENV/venv"
"$PYTHON_ENV/venv/bin/python" -m pip install fonttools brotli

echo "Building production site into a temporary directory"
cd "$PROJECT_DIR"
hugo --environment=production --minify --destination "$BUILD_DIR"

"$PYTHON_ENV/venv/bin/python" build/generate_font_text.py \
    --input-dir "$BUILD_DIR" \
    --output "$BUILD_DIR/font_text.txt"
mkdir -p "$BUILD_DIR/fonts"
"$PYTHON_ENV/venv/bin/pyftsubset" \
    themes/maupassant/static/fonts/HYShuFang_65W.woff2 \
    --output-file="$BUILD_DIR/fonts/HYShuFang_65W.subset.woff2" \
    --flavor=woff2 \
    --text-file="$BUILD_DIR/font_text.txt" \
    --layout-features="*" \
    --notdef-glyph \
    --notdef-outline \
    --recommended-glyphs
rm -- "$BUILD_DIR/font_text.txt"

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
