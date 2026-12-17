#!/bin/bash
# Keep the Camber worker running until END_UTC, from the coordinator's machine.
#
#   training/boop-1.8/camber/keepalive.sh @owner.agent END_UTC [MINUTES]
#
# Camber's notebook node stops when its session has been idle for a while, which kills the detached
# worker. Every MINUTES (default 12) this asks the node's agent to run the launch script, which
# starts the worker only if it is not already running and never past END_UTC. The worker saves a
# checkpoint and an exchange file every 10 minutes, so a stop costs at most that much work.
# Stops itself at END_UTC; touch the file STOP-KEEPALIVE next to this script's log to stop earlier.
set -u
AGENT=$1
END=$2
EVERY=${3:-12}
CAMBER=${CAMBER:-$HOME/.camber/bin/camber}
# The node writes its own status file; that file, not the agent's reply, is what gets recorded.
CMD="E=/home/jovyan/boop18-env; ( date -u +%T; cd \$E/code && bash training/boop-1.8/camber/launch_worker.sh 6 10 $END; sleep 5; echo running: \$(pgrep -fc 'train[.]py --role worker'); ls \$E/exchange | grep -c 'worker-.*pt\$' ) > \$E/logs/status.txt 2>&1; cat \$E/logs/status.txt"
MSG="Please execute exactly this one shell command in the notebook (copy it verbatim; do not rewrite it) and reply with its output only: $CMD"
while [ "$(date -u +%s)" -lt "$(date -u -d "$END" +%s)" ]; do
  [ -e STOP-KEEPALIVE ] && break
  echo "$(date -u +%H:%M:%S) check-in"
  "$CAMBER" chat -a "$AGENT" --effort low -o json -m "$MSG" > /dev/null 2>&1
  sleep 20
  rm -f /tmp/boop18-status.txt
  "$CAMBER" stash cp "stash://${STASH_USER:-evrenphoenix}/boop18-env/logs/status.txt" /tmp/boop18-status.txt > /dev/null 2>&1
  tr '\n' ' ' < /tmp/boop18-status.txt 2>/dev/null || echo "(no status file)"
  echo
  sleep $((EVERY * 60))
done
echo "$(date -u +%H:%M:%S) keepalive finished"
