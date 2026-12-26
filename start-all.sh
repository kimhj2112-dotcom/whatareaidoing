#!/usr/bin/env bash
# 프로젝트 서버를 한 번에 다시 연다: 켜진 서버는 끄고 다시 켠다. (윈도우의 start-all.cmd와 같은 일)
# 켜진 서버를 그대로 두려면 --keep, 한 서버만이면 이름을 붙인다.
# 서버는 뒤에서 돌고, 출력은 logs/<이름>.log에 남는다. 모두 끄려면 ./stop-all.sh
cd "$(dirname "$0")" || exit 1
python3 start_all.py "$@"
