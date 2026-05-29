#!/bin/bash
# Polls for Phase 7 completion, runs Phase 9, then Phase 10.
set -u
ROOT=~/public_agent_infra_research_engagement
LOG=$ROOT/logs/phase9_launcher.log
echo "[$(date -u +%FT%TZ)] phase9+10 launcher started, pid=$$" >> $LOG
while true; do
  if [[ -f $ROOT/reports/FINAL_PREMIUM_RESEARCH_REPORT.md ]]; then
    echo "[$(date -u +%FT%TZ)] FINAL_PREMIUM_RESEARCH_REPORT.md detected" >> $LOG
    cd $ROOT
    echo "[$(date -u +%FT%TZ)] launching Phase 9" >> $LOG
    ./.venv/bin/python3 scripts/phase9_backtest_consensus.py >> logs/phase9.stdout.log 2>&1
    rc9=$?
    echo "[$(date -u +%FT%TZ)] phase9 exited rc=$rc9" >> $LOG
    
    echo "[$(date -u +%FT%TZ)] launching Phase 10 (fresh-direction backtest)" >> $LOG
    ./.venv/bin/python3 scripts/phase10_fresh_directions_backtest.py >> logs/phase10.stdout.log 2>&1
    rc10=$?
    echo "[$(date -u +%FT%TZ)] phase10 exited rc=$rc10" >> $LOG
    
    echo "[$(date -u +%FT%TZ)] BOTH PHASES DONE; exiting launcher" >> $LOG
    exit 0
  fi
  sleep 60
done
