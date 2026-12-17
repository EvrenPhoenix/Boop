#!/bin/bash
# Mirror the exchange folder between Claude Code's machine and Camber Stash, every minute.
#   training/boop-1.8/camber/sync.sh LOCAL_EXCHANGE stash://USER/boop18-env/exchange
# Uploads new global versions (file first, checksum sidecar last) and downloads new worker files,
# moving each into the local exchange only after its SHA-256 matches its sidecar.
set -u
LOCAL=$1
REMOTE=$2
CAMBER=${CAMBER:-$HOME/.camber/bin/camber}
TMP=$LOCAL/.incoming
mkdir -p "$TMP"
while true; do
  for side in "$LOCAL"/global-v*.pt.sha256; do
    [ -e "$side" ] || continue
    name=$(basename "$side" .sha256)
    [ -e "$LOCAL/.uploaded-$name" ] && continue
    if $CAMBER stash cp "$LOCAL/$name" "$REMOTE/$name" >/dev/null 2>&1 && \
       $CAMBER stash cp "$side" "$REMOTE/$name.sha256" >/dev/null 2>&1; then
      touch "$LOCAL/.uploaded-$name"; echo "$(date -u +%H:%M:%S) uploaded $name"
    fi
  done
  for name in $($CAMBER stash ls "$REMOTE/" 2>/dev/null | awk '{print $1}' | grep -E '^worker-v[0-9]+-s[0-9]+\.pt\.sha256$'); do
    pt=${name%.sha256}
    [ -e "$LOCAL/$name" ] && continue
    rm -f "$TMP/$pt" "$TMP/$name"
    $CAMBER stash cp "$REMOTE/$pt" "$TMP/$pt" >/dev/null 2>&1 && $CAMBER stash cp "$REMOTE/$name" "$TMP/$name" >/dev/null 2>&1 || continue
    want=$(awk '{print $1}' "$TMP/$name"); got=$(sha256sum "$TMP/$pt" | awk '{print $1}')
    if [ "$want" = "$got" ]; then
      mv "$TMP/$pt" "$LOCAL/$pt"; mv "$TMP/$name" "$LOCAL/$name"; echo "$(date -u +%H:%M:%S) downloaded $pt (sha256 ok)"
    else
      echo "$(date -u +%H:%M:%S) checksum mismatch for $pt (Stash may still be syncing); will retry"
    fi
  done
  sleep 60
done
