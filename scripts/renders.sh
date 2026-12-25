#!/bin/bash
# alle vaste beelden naar renders/, drie tegelijk
cd "$(dirname "$0")"; printf '%s\n' "foto1900 135,36 0 1500x956" "foto1920 140,38 0 1589x1027" "voorgevel 145,38 0 2000x800" "hoek_links 160,36 0 1600x1050" "hoek_rechts 145,36 0 1600x1050" "risaliet 145,38 .1 1200x1400" "topgevel 140,38 0 1300x1200" "perron 45,38 .25 1600x1050" "perron_zijde 25,36 .1 1700x1000" "lucht_voor 145,42 -.05 1700x1100" "lucht_achter 40,42 -.05 1700x1100" "portaal 165,36 0 1500x1100 --fase=C" "voorgevel 145,38 0 2000x800 --fase=C _1915" "lucht_voor 145,42 -.05 1700x1100 --fase=C _1915" |
xargs -P 3 -L 1 sh -c './render.sh --camera $0 --zon $1 --licht=$2 --formaat $3 --samples ${SAMPLES:-72} $4 --uit "$(cd .. && pwd)/renders/$0$5.png" >/dev/null 2>&1 && echo $0$5'
