#!/bin/bash

CURRENT_DIR=$(pwd)
echo "$CURRENT_DIR"

if [ ! -f "$CURRENT_DIR/ossutil64" ]; then
    echo "ossutil64 not exist"
else
    echo "ossutil64 prepared"
fi

if [ -d "$CURRENT_DIR/public" ]; then
    rm -rf "$CURRENT_DIR"/public
fi

cd "$CURRENT_DIR"/../  || exit

echo "hugo --environment=production --minify"
hugo --environment=production --minify

cd "$CURRENT_DIR" || exit
echo "$CURRENT_DIR/ossutil64 sync -f --update  --delete $CURRENT_DIR/../public/ oss://binlin-notes/"
"$CURRENT_DIR"/ossutil64 sync -f --update  --delete "$CURRENT_DIR"/../public/ oss://binlin-notes/

echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/ Cache-Control:max-age=315360000000 -u -r -f"
"$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/ Cache-Control:max-age=315360000000 -u -r -f

# echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/css Cache-Control:max-age=315360000000 --include "*.css" -u -r -f"
# "$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/css Cache-Control:max-age=315360000000 --include "*.css" -u -r -f
# echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/img Cache-Control:max-age=315360000000 --include "*.jpg" --include "*.png" -u -r -f"
# "$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/img Cache-Control:max-age=315360000000 --include "*.jpg" --include "*.png" -u -r -f
# echo "$CURRENT_DIR/ossutil64 set-meta oss://binlin-notes/js Cache-Control:max-age=315360000000 --include "*.js" -u -r -f"
# "$CURRENT_DIR"/ossutil64 set-meta oss://binlin-notes/js Cache-Control:max-age=315360000000 --include "*.js" -u -r -f
