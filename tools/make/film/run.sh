cd /home/claude/film; SEEDS=1:2,2:2 python3 film.py v 3,4,5,6 >> v.log 2>&1; SEEDS=3:2,2:2 python3 film.py h > h.log 2>&1; echo DONE >> h.log
