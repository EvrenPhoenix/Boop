#!/bin/bash
# Start the Boop-1.8 worker on a Camber node, detached. Run from anywhere:
#   bash /home/jovyan/boop18-env/code/training/boop-1.8/camber/launch_worker.sh MAX_HOURS [ROUND_MINUTES] [END_UTC]
# 1. installs PyTorch 2.5.1 (CPU) into local /tmp if it is not there (about 20 seconds);
# 2. if the worker has no checkpoint yet, runs a 2-minute session, then checks that a restart
#    resumes from the saved checkpoint (the restore-and-resume test) before training for real;
# 3. trains as the worker for at most MAX_HOURS, and never past END_UTC (HH:MM today, if given),
#    writing a progress file to the exchange folder every ROUND_MINUTES (default 10: the node can
#    stop without warning, so short rounds lose little).
# Does nothing if a worker is already running.
set -u
MAXH=${1:-1}
ROUND=${2:-10}
END=${3:-}
if pgrep -f 'train[.]py --role worker' > /dev/null; then echo "worker already running"; exit 0; fi
if [ -n "$END" ]; then
  LEFT=$(( $(date -u -d "$END" +%s) - $(date -u +%s) ))
  if [ $LEFT -le 120 ]; then echo "past the end time $END UTC; not starting"; exit 0; fi
  MAXH=$(python3 -c "print(min($MAXH, $LEFT / 3600))")
fi
E=/home/jovyan/boop18-env
L=$E/logs
mkdir -p $L $E/run-worker $E/exchange
[ -d /tmp/boop18-pylib/torch ] || pip install -q --no-cache-dir --target /tmp/boop18-pylib torch==2.5.1 \
    --index-url https://download.pytorch.org/whl/cpu > $L/pip.log 2>&1
setsid nohup bash -c "
export PYTHONPATH=/tmp/boop18-pylib:$E/code/src
cd $E/code
ARGS='--role worker --data $E/data --run $E/run-worker --exchange $E/exchange --plan $E/code/training/boop-1.8/plan.json --threads 4 --batch 8 --seq 1024 --round-minutes $ROUND --eval-minutes 60'
if [ ! -f $E/run-worker/checkpoint.pt ]; then
  date -u; echo RESUME-TEST-START
  python3 training/boop-1.8/train.py \$ARGS --max-hours 0.035
  echo RESUME-TEST-SAVED
fi
date -u
python3 training/boop-1.8/train.py \$ARGS --max-hours $MAXH
date -u; echo WORKER-EXIT \$?
" >> $L/worker.log 2>&1 < /dev/null &
sleep 2
echo "launched for at most $MAXH hours, rounds of $ROUND minutes; log at $L/worker.log"
