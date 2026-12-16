#!/bin/bash
# Start the Boop-1.7 worker on a Camber node, detached. Run from anywhere:
#   bash /home/jovyan/boop17-env/code/training/boop-1.7/camber/launch_worker.sh MAX_HOURS
# 1. installs PyTorch 2.5.1 (CPU) into local /tmp if it is not there (about 20 seconds);
# 2. if the worker has no checkpoint yet, runs a 2-minute session, then checks that a restart
#    resumes from the saved checkpoint (the restore-and-resume test) before training for real;
# 3. trains as the worker for at most MAX_HOURS, writing progress files to the exchange folder.
set -u
MAXH=${1:-1}
E=/home/jovyan/boop17-env
L=$E/logs
mkdir -p $L $E/run-worker $E/exchange
[ -d /tmp/boop17-pylib/torch ] || pip install -q --no-cache-dir --target /tmp/boop17-pylib torch==2.5.1 \
    --index-url https://download.pytorch.org/whl/cpu > $L/pip.log 2>&1
setsid nohup bash -c "
export PYTHONPATH=/tmp/boop17-pylib:$E/code/src
cd $E/code
ARGS='--role worker --data $E/data --run $E/run-worker --exchange $E/exchange --plan $E/code/training/boop-1.7/plan.json --threads 4 --batch 16 --seq 512 --round-minutes 30 --eval-minutes 60'
if [ ! -f $E/run-worker/checkpoint.pt ]; then
  date -u; echo RESUME-TEST-START
  python3 training/boop-1.7/train.py \$ARGS --max-hours 0.035
  echo RESUME-TEST-SAVED
fi
date -u
python3 training/boop-1.7/train.py \$ARGS --max-hours $MAXH
date -u; echo WORKER-EXIT \$?
" >> $L/worker.log 2>&1 < /dev/null &
sleep 2
echo "launched; log at $L/worker.log"
