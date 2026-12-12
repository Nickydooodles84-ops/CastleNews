#!/bin/bash
# Waits for the latest PIE test to finish and prints its PT| and CN| output plus Blueprint runtime errors.
L="D:/UnrealProjects/CastleNews/CastleNews/Saved/Logs/CastleNews.log"
for i in $(seq 1 ${1:-85}); do tac "$L" | grep -a -m1 "PT| .*\(DONE\|BEGIN\)" | grep -q DONE && break; sleep 2; done
tac "$L" | sed '/PT| .*BEGIN/q' | tac | grep -a "PT| \|Accessed None\|Script Msg\|Blueprint Runtime Error\|Infinite loop" | sed 's/^\[[^]]*\]\[[^]]*\]//; s/LogPython: //' | cut -c1-400 | uniq | head -150
