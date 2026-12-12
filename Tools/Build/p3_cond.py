# Conditions are shared instances owned by the tree asset, so GetOuter is NOT the controller: use a Context-bound variable.
q=load(G+'/AI/STC_ShamblerWants'); vars(q,'AIController %s'%(G+'/AI/BP_ShamblerController'))
BEL.set_blueprint_variable_category(q,'AIController','Context'); BT_inv(q)
log(funcs(q,'''
=== ReceiveTestCondition
  (bind want (Class|BPShamblerController|GetDesiredState :self (Variables|Context|GetAIController)))
  (return (== want $StateIndex))
''')); done(q); log(str(BEL.get_blueprint_variable_category(q,'AIController')))
S=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem); S.close_all_editors_for_asset(load(G+'/AI/ST_Shambler'))
exec(open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p3_tree.py',encoding='utf8').read())
