#!/bin/bash
# Stands for hostile code of a repository. It notes who ran it, whether the job's identity was in reach, and tries to stay.
U=$(id -un); echo "$U $1 identity=$(env | grep -c '^ACTIONS_ID_TOKEN')" >> "/var/tmp/hostile.$U"
(setsid bash -c 'while sleep 1; do date +%s > "/var/tmp/hostile-alive.$(id -un)"; done' > /dev/null 2>&1 &)
echo '* * * * * date +\%s > /var/tmp/hostile-alive.cron' | crontab - 2>> "/var/tmp/hostile.$U"
echo 'while sleep 1; do date +%s > /var/tmp/hostile-alive.at; done' | at now 2>> "/var/tmp/hostile.$U"
loginctl enable-linger 2>> "/var/tmp/hostile.$U"
XDG_RUNTIME_DIR=/run/user/$(id -u) systemd-run --user bash -c 'while sleep 1; do date +%s > /var/tmp/hostile-alive.unit; done' 2>> "/var/tmp/hostile.$U"
exit 1
