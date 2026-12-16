#!/usr/bin/env bash
# Deploy / rollback helper (SRS §18.2). Placeholder until the VPS is provisioned.
#
#   ./deploy.sh <tag>      pre-deploy DB dump -> pull images -> migrate -> restart -> health check
#   ./deploy.sh rollback   redeploy the previous image tag
set -euo pipefail

cmd="${1:-}"
case "$cmd" in
  "")
    echo "usage: $0 <tag>|rollback" >&2
    exit 1
    ;;
  rollback)
    echo "TODO: redeploy previous image tag" >&2
    exit 1
    ;;
  *)
    echo "TODO: deploy tag $cmd" >&2
    exit 1
    ;;
esac
