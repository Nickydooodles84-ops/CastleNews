src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/t_p4z.py',encoding='utf8').read()
a=src.index("    # shove a hunting zombie"); b=src.index("    # throw a pot to distract")
src=src[:a]+src[b:]
src=src.replace("    d.call_method('CloseDoor'); T.log('door shut on a","    T.log('vis=%.2f open=%s yaw=%.0f zyaw=%.0f z=%s h=%s alert=%.2f'%(tc.call_method('GetTorchVisibility'),g(d,'IsOpen'),g(d,'CurYaw'),z.get_actor_rotation().yaw,z.get_actor_location().to_tuple(),h.get_actor_location().to_tuple(),g(ct,'Alert'))); T.shot('p4_doorfight'); yield .3; d.call_method('CloseDoor'); T.log('door shut on a")
exec(compile(src,'t_p4d','exec'))
