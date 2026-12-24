#!/usr/bin/env bash
# Render an episode and run every check: bash braincell_check.sh ep2   (one render at a time; the four checks run side by side)
cd "$(dirname "$0")" || exit 1; e=$1; o=out/braincell; rm -f $o/$e.mp4 $o/${e}_chk[1-4].txt
python braincell.py $e 2>&1 | tail -n 3; [ -s $o/$e.mp4 ] || { echo "RENDER FAILED"; exit 1; }
python qa_audio.py $o/$e.mp4 > $o/${e}_chk1.txt 2>&1 & p1=$!
ffmpeg -hide_banner -nostats -i $o/$e.mp4 -af ebur128=peak=true -f null - > $o/${e}_chk2.txt 2>&1 & p2=$!
python -c "
import re; from toon_episode import whisper_words as w; from braincell_scripts import EPISODES as E
print('heard:', ' '.join(a[0] for a in w('$o/$e.wav'))); print('script:', ' '.join(E['$e']['lines']))" > $o/${e}_chk3.txt 2>&1 & p3=$!
ffmpeg -v error -y -i $o/$e.mp4 -vf "fps=1/2,scale=200:-2,tile=9x2" -frames:v 1 $o/${e}_sheet.png > $o/${e}_chk4.txt 2>&1 & p4=$!
for p in $p1 $p2 $p3 $p4; do wait $p || echo "CHECK FAILED (see $o/${e}_chk*.txt)"; done
tail -n 1 $o/${e}_chk1.txt; grep -E "I:|Peak:" $o/${e}_chk2.txt | tail -n 2; cat $o/${e}_chk3.txt $o/${e}_chk4.txt; echo DONE
