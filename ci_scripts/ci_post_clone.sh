#!/bin/sh
# Xcode Cloud: the Xcode project is generated, not committed, so create it right
# after the clone. CI_BUILD_NUMBER becomes the build number, which keeps
# TestFlight uploads strictly increasing.
set -eu
cd "$CI_PRIMARY_REPOSITORY_PATH"

brew install xcodegen

# Optional service keys (see Config/Secrets.xcconfig), from secret environment
# variables on the Xcode Cloud workflow. Unset keys leave those features off.
secrets="Config/Secrets.local.xcconfig"
: > "$secrets"
for key in OMDB_API_KEY TMDB_BEARER_TOKEN TMDB_PROXY_BASE_URL TVDB_API_KEY TRAKT_CLIENT_ID \
  OPENSUBTITLES_API_KEY WETRAKR_CLIENT_ID MAL_CLIENT_ID SIMKL_CLIENT_ID ANILIST_CLIENT_ID LASTFM_API_KEY \
  LASTFM_SHARED_SECRET; do
  value="$(printenv "$key" || true)"
  if [ -n "$value" ]; then printf '%s = %s\n' "$key" "$value" >> "$secrets"; fi
done

PLOZZ_BUILD_NUMBER="$CI_BUILD_NUMBER" tools/generate-project.sh
