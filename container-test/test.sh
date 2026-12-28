#!/bin/bash
set -u
export HOME=/home/tester
export PATH="/home/tester/.blood/bin:/usr/local/bin:/usr/bin:/bin"
cd /work/hemostat || exit 99
echo "== identity =="
id
uname -a
echo "== network interfaces (expect loopback only) =="
cat /proc/net/dev
echo "== blood version =="
blood --version; echo "exit=$?"
echo "== blood check =="
blood check; echo "exit=$?"
echo "== blood lint =="
blood lint; echo "exit=$?"
echo "== blood test =="
blood test; echo "exit=$?"
echo "== clang version =="
clang --version | head -2; echo "exit=$?"
echo "== blood test --engine vm =="
blood test --engine vm; echo "exit=$?"
echo "== blood build (fresh binary) =="
blood build -o hemostat-bin-container; echo "exit=$?"
if [ -x ./hemostat-bin-container ]; then
  ls -l ./hemostat-bin-container
  sha256sum ./hemostat-bin-container
  file ./hemostat-bin-container || true
fi
echo "== shipped binary sha256 =="
sha256sum ./hemostat-bin
echo "== demo run (fresh binary if built, else shipped) =="
BIN=./hemostat-bin
[ -x ./hemostat-bin-container ] && BIN=./hemostat-bin-container
"$BIN"; echo "exit=$?"
echo "== outputs =="
ls -l hemostat-graph.svg hemostat-log.txt
sha256sum hemostat-graph.svg hemostat-log.txt
echo "--- hemostat-log.txt ---"
cat hemostat-log.txt
echo "--- hemostat-graph.svg (head) ---"
head -c 600 hemostat-graph.svg; echo
echo "== egress probe (expect failure, no network) =="
timeout 3 bash -c 'cat < /dev/null > /dev/tcp/1.1.1.1/443' 2>&1 && echo "EGRESS_UNEXPECTEDLY_OPEN" || echo "egress blocked/unreachable as expected"
echo "== done =="
