# ST_Shambler was duplicated from an engine template whose schema referenced a controller class that does not exist here.
# A null class there = invalid context handle = editor crash on StartLogic. Point the schema at real classes.
st=load(G+'/AI/ST_Shambler'); ed=unreal.StateTreeEditorData.get_editor_data(st); sc=ed.get_editor_property('schema')
log('%s before: %s'%(sc.get_class().get_name(),[(p,str(sc.get_editor_property(p))) for p in ('AIControllerClass','ContextActorClass')]))
st.modify(); ed.modify(); sc.modify()
sc.set_editor_property('AIControllerClass',load(G+'/AI/BP_ShamblerController').generated_class())
sc.set_editor_property('ContextActorClass',load(G+'/AI/BP_Zombie_Shambler').generated_class())
log('after: %s'%[(p,str(sc.get_editor_property(p))) for p in ('AIControllerClass','ContextActorClass')])
log('saved %s'%EAL.save_loaded_asset(st,False))
log('reloaded %s'%str(unreal.EditorLoadingAndSavingUtils.reload_packages([st.get_outermost()])))
