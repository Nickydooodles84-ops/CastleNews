#!/bin/bash
# Prints the output of the latest build script run.
sleep ${1:-1}; L="D:/UnrealProjects/CastleNews/CastleNews/Saved/Logs/CastleNews.log"
for i in $(seq 1 80); do tac "$L" | grep -a -m1 "CN| \(START\|END\)" | grep -q END && break; sleep 1.5; done
tac "$L" | sed '/CN| START/q' | tac | grep -a "CN| \|Error:" | sed 's/^\[[^]]*\]\[[^]]*\]//; s/LogPython: //; s/^CN| //' | cut -c1-${2:-900}
