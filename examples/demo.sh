#!/bin/sh
set -e
rm -rf /tmp/mvcs-demo
mkdir -p /tmp/mvcs-demo
cd /tmp/mvcs-demo
minivcs init
printf 'hello\n' > a.txt
minivcs add a.txt
minivcs commit -m "first"
minivcs log