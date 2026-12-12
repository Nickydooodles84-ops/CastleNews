# Phase 3c: StateTree ST_Shambler. Root picks the first child whose condition matches the controller's DesiredState.
import uuid
AI=G+'/AI'; gid=lambda: uuid.uuid4().hex.upper()
st=load(AI+'/ST_Shambler'); ed=unreal.StateTreeEditorData.get_editor_data(st); st.modify(); ed.modify()
T=load(AI+'/STT_ShamblerState').generated_class(); Q=load(AI+'/STC_ShamblerWants').generated_class()
root=ed.get_editor_property('sub_trees')[0]; rid='344A0B2043DF5FC96067AFB30FD3F21C'
def node(kind,cl,idx):
    o=unreal.new_object(cl,outer=ed); o.set_editor_property('StateIndex',idx); n=unreal.StateTreeEditorNode()
    path='/Script/StateTreeModule.StateTreeBlueprint%sWrapper'%('Task' if kind=='Task' else 'Condition'); prop='TaskClass' if kind=='Task' else 'ConditionClass'
    n.import_text('(Node=%s(%s="%s"),InstanceObject="%s",ID=%s)'%(path,prop,cl.get_path_name(),o.get_path_name(),gid())); return n
kids=[]
for nm,i in (('Hunting',2),('Suspicious',1),('Unaware',0)):
    s=unreal.new_object(unreal.StateTreeState,outer=root); s.set_editor_property('name',nm)
    s.set_editor_property('tasks',[node('Task',T,i)])
    if i: s.set_editor_property('enter_conditions',[node('Condition',Q,i)])
    tr=unreal.StateTreeTransition(); tr.import_text('(Trigger=OnStateCompleted,State=(Name="Root",ID=%s,LinkType=GotoState),ID=%s,Priority=Normal,bTransitionEnabled=True)'%(rid,gid()))
    s.set_editor_property('transitions',[tr]); kids.append(s)
root.set_editor_property('children',kids)
log('saved %s'%EAL.save_loaded_asset(st,False))
for s in root.get_editor_property('children'): log('%s tasks=%s cond=%s tr=%s'%(s.get_editor_property('name'),s.get_editor_property('tasks')[0].export_text()[:420],len(s.get_editor_property('enter_conditions')),s.get_editor_property('transitions')[0].export_text()[:160]))
c=load(AI+'/BP_ShamblerController'); br=comp(c,unreal.StateTreeAIComponent,'Brain')
try: r=br.get_editor_property('state_tree_ref'); log(r.export_text())
except Exception as e: log(e)
for p in (AI+'/ST_SideScrollingNPC',AI+'/ST_test'):
    if EAL.does_asset_exist(p): log('del %s %s'%(p,EAL.delete_asset(p)))
EAL.save_loaded_asset(st,False); log('reload (forces a recompile): %s'%str(unreal.EditorLoadingAndSavingUtils.reload_packages([st.get_outermost()])[0]))
