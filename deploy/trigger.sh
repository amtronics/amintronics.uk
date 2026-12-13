#!/usr/bin/env bash
set -euo pipefail

revision=${SSH_ORIGINAL_COMMAND:-}
if [[ ! "$revision" =~ ^[0-9a-f]{40}$ ]]; then
    echo 'Expected a Git commit SHA.' >&2
    exit 2
fi

sudo -n /usr/bin/systemctl start "amintronics-deploy@$revision.service"
live=$(readlink /opt/caddy/conf/amintronics-public/releases/current)
if [[ "$live" != "$revision" ]]; then
    echo "Expected $revision, but the live release is $live." >&2
    exit 1
fi
echo "Live release: $live"
