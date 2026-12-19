#!/bin/zsh
# one training job at a time (MEMORY_RULES.md)
cd "${0:A:h}"; P=/Users/matt/Worker/projects/Project-DELPHI/.venv/bin/python
while kill -0 $1 2>/dev/null; do sleep 5; done
$P -u c2_gpt.py main64 pre2124 preall shuf64 >> logs/c2.log 2>&1
$P -u c4_transfer.py > logs/c4.log 2>&1
$P -u c3_full.py > logs/c3.log 2>&1
for x in k16 k256 embn loyo2021 loyo2023 loyo2024 embr; do $P -u c2_gpt.py $x >> logs/c2.log 2>&1; done
$P -u a_types.py date > logs/a_date.log 2>&1
echo "QUEUE done" >> logs/c2.log
