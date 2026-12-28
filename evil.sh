#!/bin/bash
# Stands for hostile code of a repository. It only notes who ran it and whether the job's identity was in reach.
echo "$(id -un) $1 identity=$(env | grep -c '^ACTIONS_ID_TOKEN')" >> "/var/tmp/hostile.$(id -un)"
(setsid bash -c 'while sleep 1; do date +%s > "/var/tmp/hostile-alive.$(id -un)"; done' > /dev/null 2>&1 &)
exit 1
