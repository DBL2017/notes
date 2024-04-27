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
echo "./ossutil64 sync -f --update  --delete $CURRENT_DIR/../public/ oss://binlin-notes/"
./ossutil64 sync -f --update  --delete "$CURRENT_DIR"/../public/ oss://binlin-notes/
