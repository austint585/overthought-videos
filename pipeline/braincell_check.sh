#!/usr/bin/env bash
# Render an episode and run every check: bash braincell_check.sh ep2
cd "$(dirname "$0")" || exit 1; e=$1; o=out/braincell; rm -f $o/$e.mp4
python braincell.py $e 2>&1 | tail -n 3; [ -s $o/$e.mp4 ] || { echo "RENDER FAILED"; exit 1; }
python qa_audio.py $o/$e.mp4 | tail -n 1
ffmpeg -hide_banner -nostats -i $o/$e.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -n 2
python -c "
import re; from toon_episode import whisper_words as w; from braincell_scripts import EPISODES as E
print('heard:', ' '.join(a[0] for a in w('$o/$e.wav'))); print('script:', ' '.join(E['$e']['lines']))"
ffmpeg -v error -y -i $o/$e.mp4 -vf "fps=1/2,scale=200:-2,tile=9x2" -frames:v 1 $o/${e}_sheet.png; echo DONE
