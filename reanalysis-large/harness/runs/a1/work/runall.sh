#!/bin/bash
cd /work
ls data/reads | sed "s/.sra//" | xargs -P 4 -I{} ./run1.sh {} > all.log 2>&1
ls out/*/done | wc -l
