#!/bin/sh
# copies the working game into the repo
rm -rf web && cp -r "${1:-/home/claude/plague/web}" web && sed -i '/claude:search/d' web/index.html
