#!/bin/sh
# Apply an SDL source patch once; a later configure finds it already applied.
git apply --reverse --check "$1" 2>/dev/null || git apply "$1"
