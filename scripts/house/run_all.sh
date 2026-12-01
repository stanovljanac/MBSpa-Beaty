# bash run_all.sh "<rooms>" : bakes rooms, cover objects and the salon still.
# Needs PY (python with bpy 4.5), SPA_ASSETS (CC0 downloads) and SPA_OUT (work folder).
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$SPA_OUT"
F='Error|Traceback|File "|packed|visib|objects|baked|done|line'
for r in $1; do "$PY" bake.py $r ${SIZE:-2048} ${SAMPLES:-160} 2>&1 | grep -E "$F"; done
for c in $2; do "$PY" cover.py bake $c 2048 200 2>&1 | grep -E "$F"; done
if [ -n "$3" ]; then "$PY" salon.py 160 2400 2>&1 | grep -E "Error|Traceback|line"; echo "salon done"; fi
