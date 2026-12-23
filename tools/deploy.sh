#!/usr/bin/env bash
# Uploads site/ to the Cloudflare Pages project "getaway" (tools/release.sh, then node tools/site.mjs first). Runs in WSL, where wrangler is signed in:
#   MSYS_NO_PATHCONV=1 wsl -d Ubuntu-22.04 -u leo -- bash /mnt/d/rally/Getaway/tools/deploy.sh [list|setup]
set -e
export PATH=/home/leo/.nvm/versions/node/v20.20.2/bin:/usr/bin:/bin
W=/home/leo/tools/wrangler3/node_modules/.bin/wrangler
cd /mnt/d/rally/Getaway
if [ "$1" = list ]; then $W pages project list; exit; fi
if [ "$1" = setup ]; then $W pages project create getaway --production-branch main; tr -d '\r\n' < .invite_code | $W pages secret put INVITE --project-name getaway; exit; fi
NODE_OPTIONS="--require /mnt/d/rally/Getaway/tools/small_uploads.cjs" $W pages deploy site --project-name getaway --branch main --commit-dirty=true
