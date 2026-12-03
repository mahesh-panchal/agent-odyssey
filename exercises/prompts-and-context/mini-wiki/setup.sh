#!/usr/bin/env bash
# Builds ~/odyssey-scratch/wiki: three sources, the rules file under both agent names, and a git history.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="$HOME/odyssey-scratch/wiki"
rm -rf "$dest"
mkdir -p "$dest/raw" "$dest/wiki/sources"
cp "$here"/raw/*.md "$dest/raw/"
cp "$here/schema.md" "$dest/CLAUDE.md"
cp "$here/schema.md" "$dest/AGENTS.md"
cd "$dest"
git init -q
git add -A
git -c user.name=odyssey -c user.email=odyssey@example.com commit -qm "start: sources and rules"
echo "Wiki folder ready: $dest"
