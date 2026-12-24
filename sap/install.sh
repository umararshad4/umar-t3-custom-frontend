#!/usr/bin/env bash
# Build on the Mac that hosts the project. This script never enables projects.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
revision=dab6719ee2660440ba595b019be737c54fed593c
dest="$HOME/.local/share/umar-t3-sap"
command_path="$HOME/.local/bin/t3-sap"
if [[ $(uname -s) != Darwin || $(uname -m) != arm64 || $(sw_vers -productVersion | cut -d. -f1) -lt 15 ]]; then
  echo "Sap requires an Apple Silicon Mac running macOS 15 or later." >&2
  exit 1
fi
for tool in git python3 blood make; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
python3 -I -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Python 3.11 or later is required")'
if [[ -e "$command_path" || -L "$command_path" || -e "$dest" || -L "$dest" ]]; then
  echo "An existing t3-sap installation or command was found. Nothing was overwritten." >&2
  exit 1
fi
work=$(mktemp -d "${TMPDIR:-/tmp}/t3-sap.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$work" init -q
git -C "$work" fetch --quiet --no-tags --depth=1 https://github.com/rtzll/sap.git "$revision"
git -C "$work" checkout --quiet --detach "$revision"
git -C "$work" apply --check "$PWD/t3.patch"
git -C "$work" apply "$PWD/t3.patch"
cp layout.py test_layout.py test_reserved.py test_setup.py "$work/"
(
  cd "$work"
  make test
  python3 -m unittest -v test_reserved.Reserved test_layout test_setup
)
mkdir -p "$HOME/.local/bin" "$HOME/.local/share"
mkdir "$dest"
install -m 700 "$work/git-sap" "$dest/git-sap"
install -m 600 layout.py SAP-LICENSE THIRD_PARTY_NOTICES.txt "$dest/"
python3 -I - "$dest" "$command_path" <<'PY'
from pathlib import Path
import shlex, sys
helper = Path(sys.argv[1]) / "layout.py"
entry = Path(sys.argv[2])
with entry.open("x") as stream:
    stream.write("#!/bin/sh\nexec " + shlex.join([sys.executable, "-I", str(helper)]) + ' "$@"\n')
entry.chmod(0o700)
PY
"$command_path" status
echo "Sap is ready. Enable it separately for each trusted project."
