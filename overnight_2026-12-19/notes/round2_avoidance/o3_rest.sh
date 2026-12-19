#!/bin/bash
# processes the later rar files once each is fully downloaded (sizes from the SEANOE page)
D="$1"; PY=/Users/matt/Worker/projects/Project-DELPHI/.venv/bin/python; R=/Users/matt/Worker/data/oltremare/raw
nice $PY -I -B "$D/o3_audio.py" "$D" $R/122865.rar
for a in 122900:2292347261 122888:3688273699 122892:3678442304 122869:2638892525; do f=${a%%:*}; n=${a##*:}
 for i in $(seq 1 60); do [ "$(stat -f %z $R/$f.rar)" -ge $n ] && break; sleep 20; done
 [ "$(stat -f %z $R/$f.rar)" -ge $n ] && nice $PY -I -B "$D/o3_audio.py" "$D" $R/$f.rar || echo "incomplete $f"
done
