HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
i=load(G+'/Interact/BPI_Interactable')
for n in [str(x.get_name()) for x in BT.list_graphs(i)]: log(n)
fn(i,'Interact','Who:%s'%HERO,'Done:bool'); fn(i,'CanInteract','Who:%s'%HERO,'Ok:bool')
log([str(x.get_name()) for x in BT.list_graphs(i)])
done(i); b=bp(G+'/Interact/BP_InteractBase','/Script/Engine.Actor'); done(b)
S=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem); S.open_editor_for_assets([b])
