# How these build scripts work
Editor-Python scripts that author the Blueprints. `cnlib.py` is the helper library; `pN_*.py` build each phase and can be re-run.
Run one from the editor console: `py "D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/run.py" p1_player`. Output lines start with `CN| ` in the log.
Graph text uses the Unreal MCP graph DSL plus shortcuts: `$Var` get, `(set Var x)` set, `(call Fn ..)` call own function.
Re-running a script rewrites its graphs, so hand edits to those graphs are lost.
