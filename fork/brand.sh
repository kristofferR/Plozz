#!/usr/bin/env bash
# Rebrands the working tree from Plozz to Plozzle so it installs and ships as its
# own app: bundle IDs, App Group, iCloud container, URL scheme, signing team,
# home-screen name and icons. fork/sync.sh runs it for the generated commit, so
# upstream can keep editing these lines without rebase conflicts.
#
# Every rule fails loudly when it no longer matches, so an upstream rename shows
# up as a failed sync instead of a half-branded app.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

fail() {
  echo "fork/brand.sh: $*" >&2
  exit 1
}

team="S5Q742QZEL"
name="Plozzle"
id="com.kristofferr.Plozzle"
scheme="plozzle"
code_dirs=(Sources Tests App TopShelf tools project.yml)

# Replaces a Perl pattern in the given files and fails when it matched nothing.
# Patterns use \K and lookarounds instead of capture groups, so the replacement
# is plain text.
rewrite() {
  local pattern="$1" replacement="$2"
  shift 2
  git grep -qP "$pattern" -- "$@" || fail "no match for /$pattern/ in $*"
  git grep -lzP "$pattern" -- "$@" \
    | FORK_FROM="$pattern" FORK_TO="$replacement" xargs -0 perl -pi -e 's/$ENV{FORK_FROM}/$ENV{FORK_TO}/g'
}

# Identity: bundle IDs, App Group, iCloud container and the first-run prefix all
# derive from this one string, in code, entitlements, plists and tests alike.
rewrite 'com\.thatcube\.Plozz\b' "$id" "${code_dirs[@]}"
rewrite '^  bundleIdPrefix: \Kcom\.thatcube$' "com.kristofferr" project.yml
rewrite '^    DEVELOPMENT_TEAM: \K\w+$' "$team" project.yml
rewrite 'CFBundleDisplayName: \KPlozz(?=\$\{PLOZZ_NAME_SUFFIX\})' "$name" project.yml
# XcodeGen writes these plists from project.yml; keeping the tracked copies in
# step lets a generated project leave the tree clean.
plists=(App/Resources/Info.plist App/PlozziOS/Info.plist)
rewrite '^\t<string>\KPlozz(?=</string>$)' "$name" "${plists[@]}"
rewrite '^\t+<string>\Kplozz(?=</string>$)' "$scheme" "${plists[@]}"

# URL scheme, so Top Shelf links open this app and not an installed Plozz.
rewrite 'PLOZZ_URL_SCHEME:-\Kplozz(?=\})' "$scheme" tools/generate-project.sh
rewrite '"plozz://' "\"$scheme://" Sources Tests
rewrite '(?:==\s*|deepLinkScheme\s*=\s*)\K"plozz"' "\"$scheme\"" Sources

# Icons: each file under fork/brand/ replaces the file at the same path.
if [[ -d fork/brand ]]; then
  while IFS= read -r -d '' asset; do
    target="${asset#fork/brand/}"
    [[ -f "$target" ]] || fail "$target no longer exists upstream"
    cp "$asset" "$target"
  done < <(find fork/brand -type f ! -name '.*' -print0)
fi

left="$(git grep -nP 'com\.thatcube\.Plozz\b|"plozz://|==\s*"plozz"' -- "${code_dirs[@]}" || true)"
[[ -z "$left" ]] || fail "Plozz identifiers left after rebranding:
$left"
echo "fork/brand.sh: branded as $name ($id)"
