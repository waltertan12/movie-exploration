#!/bin/sh
# Rebuild the public site and replace the gh-pages branch with it. That branch holds one commit, so old pages never pile up.
set -e
cd "$(dirname "$0")/.."
name=$(git config user.name) email=$(git config user.email) remote=$(git remote get-url origin)
.venv/bin/python experiments/site.py
cd out/site
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$email" commit -qm "Site"
git push -qf "$remote" gh-pages
rm -rf .git
