cd /tmp/w; date +%s > t0; seq 0 15 | xargs -P 4 -I{} sh -c 'python3 film.py part $(( {} * 3906 / 16 )) $(( ({} + 1) * 3906 / 16 )) parts/$(printf %02d {}).mp4'; date +%s > t1; echo done > parts/DONE
