#!/usr/bin/env bash
# Cuántos videos automáticos hay en proceso o en cola, sin contar este
gh api "repos/$GITHUB_REPOSITORY/actions/workflows/crear-video.yml/runs?per_page=30" \
  --jq "[.workflow_runs[] | select(.status != \"completed\" and .event != \"issues\" and .id != $GITHUB_RUN_ID)] | length"
