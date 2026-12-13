#!/bin/bash
# Like out.sh but without repeated compiler noise: compile results, FAIL/ERR lines and our own log lines.
"$(dirname "$0")/out.sh" ${1:-3} ${2:-500} | grep -v "RaiseScriptError\|Script call stack\|Cannot find appropriate\|could not successfuly\|pin is invalid" | awk '!s[$0]++' | head -${3:-200}
