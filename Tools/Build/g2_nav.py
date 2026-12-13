# Reload the level so the navigation system reads the volume's saved size, then rebuild. Run g2_check afterwards, then g2_save.
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); log('saved %s'%LES.save_current_level())
assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'dirty'
LES.load_level(G+'/Maps/L_MainMenu'); LES.load_level(G+'/Maps/L_Greybox_Slice')
# climb limit 35 -> 45, the same as the characters' own step height; at 35 the stair ramp is cut off by grid rounding
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,unreal.RecastNavMesh):
        p=a.get_editor_property('nav_mesh_resolution_params')
        q=[]
        for e in p:
            e.set_editor_property('agent_max_step_height',45.0); q.append(e)
        for i,e in enumerate(q): p[i]=e
        a.set_editor_property('nav_mesh_resolution_params',p); log('%s %s slope %s h %s r %s'%(a.get_actor_label(),[e.export_text() for e in a.get_editor_property('nav_mesh_resolution_params')],a.get_editor_property('agent_max_slope'),a.get_editor_property('agent_height'),a.get_editor_property('agent_radius')))
unreal.SystemLibrary.execute_console_command(None,'RebuildNavigation'); log('rebuilding')
