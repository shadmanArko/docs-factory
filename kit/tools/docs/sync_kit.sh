#!/usr/bin/env sh
# kit-owned: docs-factory
# Copy the kit into a repository (§16). See sync_kit.py --help.
#   tools/docs/sync_kit.sh ../my-repo            skills + hooks + docs kit (default)
#   tools/docs/sync_kit.sh ../my-repo --mode plugin   docs kit only; skills come from the plugin
exec python3 "$(dirname "$0")/sync_kit.py" "$@"
