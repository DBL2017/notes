#!/bin/bash

CURRENT_DIR=$(cd $(dirname $0); pwd)

echo $CURRENT_DIR

if [ ! -f "$CURRENT_DIR/ossutil64" ]; then
    echo "ossutil64 not exist"
else
    echo "ossutil64 prepared"
fi

if [ -d "$CURRENT_DIR/public" ]; then
    rm -rf $CURRENT_DIR/public
fi

cd $CURRENT_DIR/../
hugo

cd $CURRENT_DIR/
./ossutil64 sync -f --update  --delete $CURRENT_DIR/../public/ oss://binlin-notes/
