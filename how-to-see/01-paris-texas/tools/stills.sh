o=$1; shift; sed "s#/tmp/pt/still.png#/tmp/pt/$o.png#" film.py > /tmp/pt/w/_f_$o.py; python3 _f_$o.py still "$@" || echo FAIL $o; rm -f _f_$o.py
