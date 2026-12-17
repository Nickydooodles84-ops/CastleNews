# Query: console variables. ARGS: names.
SL=unreal.SystemLibrary
for n in ARGS:
    log('%s int %s float %s'%(n,SL.get_console_variable_int_value(n),SL.get_console_variable_float_value(n)))
