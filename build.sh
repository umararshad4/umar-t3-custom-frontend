#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
revision=121103fdb09f1065995f0f7fc9e53e7369c20656

for tool in git vp node; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done

node theme/sync.mjs --check
mkdir -p .build
work=$(mktemp -d "$root/.build/source.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$work" init -q
git -C "$work" fetch --quiet --depth=1 --no-tags https://github.com/maria-rcks/refurnish.git "$revision"
git -C "$work" checkout -q --detach "$revision"
git -C "$work" apply --check "$root/src/chat.patch"
git -C "$work" apply "$root/src/chat.patch"
cp src/promptEntrance.ts "$work/apps/web/src/components/chat/"

(
  cd "$work"
  vp install --frozen-lockfile
  cd apps/web
  vp build
)
test -s "$work/apps/web/dist/index.html"
mkdir -p dist
# Keep the previous entry point available until all its replacement chunks exist.
mv "$work/apps/web/dist/index.html" "$work/entry.html"
cp -R "$work/apps/web/dist/." dist/
mv "$work/entry.html" dist/index.html
printf 'Frontend built in %s/dist\n' "$root"
