cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for i in $(seq 60); do f=$(memory_pressure | tail -1 | grep -o '[0-9]*'); [ "$f" -ge 20 ] && break; echo "wait mem $f"; sleep 20; done
nice /Users/matt/Worker/projects/Project-DELPHI/.venv/bin/python -I score.py
