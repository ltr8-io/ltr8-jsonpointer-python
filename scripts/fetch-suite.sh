#!/usr/bin/env bash
# Brings the project's conformance suite into .suite/: the hub's conformance/ at the commit
# SUITE_PIN names, its cases and the tools that plant wrong answers in a copy of them, as
# .suite/conformance/, and that commit as .suite/PIN, which the reader (tests/hub/suite.py) holds
# to the pin its adapter states (tests/hub_adapter.py).
#
# The files come from the sibling checkout ../ltr8-jsonpointer when it holds the commit, read from
# the commit and never from its working tree, and otherwise from GitHub, with no token. A .suite/
# already at the pin is left alone; any other is replaced whole. On failure the .suite/ there was
# stays as it was, and nothing half-fetched is left.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SUITE="$ROOT/.suite"
NAME="ltr8-jsonpointer"
HUB="$ROOT/../$NAME"

fail() {
  echo "fetch-suite: $*" >&2
  exit 1
}

pin="$(cat "$ROOT/SUITE_PIN")"
[[ "$pin" =~ ^[0-9a-f]{40}$ ]] || fail "SUITE_PIN does not hold one commit: '$pin'"

if [ -d "$SUITE/conformance/cases" ] && [ -d "$SUITE/conformance/tools" ] && [ -f "$SUITE/PIN" ] && [ "$(cat "$SUITE/PIN")" = "$pin" ]; then
  echo "fetch-suite: .suite/ is already at $pin"
  exit 0
fi

# Staged beside .suite/, on the same file system, so that the new suite takes its place by a rename.
stage="$(mktemp -d "$ROOT/.suite.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/tree"

# The archive is written to a file and unpacked from it. In a pipe, macOS's tar stops reading at the
# end of the archive, and a writer that is not done with its padding is then ended by SIGPIPE.
archive="$stage/archive"

if git -C "$HUB" cat-file -e "$pin^{commit}" 2>/dev/null; then
  echo "fetch-suite: taking $pin from $HUB"
  git -C "$HUB" archive --format=tar --output="$archive" "$pin" conformance \
    && tar -xf "$archive" -C "$stage/tree" \
    || fail "could not read conformance/ at $pin from $HUB"
  conformance="$stage/tree/conformance"
else
  url="https://codeload.github.com/ltr8-io/$NAME/tar.gz/$pin"
  echo "fetch-suite: taking $pin from $url"
  # The tarball's one top directory is the repository's name and the commit.
  curl --fail --silent --show-error --location --retry 3 --output "$archive" "$url" \
    || fail "could not fetch conformance/ at $pin from GitHub"
  # macOS's tar unpacks an archive that lacks its last few octets, and gzip refuses it.
  gzip -t "$archive" \
    && tar -xzf "$archive" -C "$stage/tree" "$NAME-$pin/conformance" \
    || fail "the archive of $pin from GitHub is cut short, or holds no conformance/ of it"
  conformance="$stage/tree/$NAME-$pin/conformance"
fi

shopt -s nullglob
files=("$conformance"/cases/*.json)
[ "${#files[@]}" -gt 0 ] || fail "conformance/cases at $pin holds no .json file"
[ -f "$conformance/tools/ltr8cases.py" ] || fail "conformance/tools at $pin holds no ltr8cases.py"

mv "$conformance" "$stage/conformance"
rm -rf "$stage/tree" "$archive"
printf '%s\n' "$pin" > "$stage/PIN"
chmod 755 "$stage"

rm -rf "$SUITE"
mv "$stage" "$SUITE"
echo "fetch-suite: .suite/ is at $pin, ${#files[@]} files"
