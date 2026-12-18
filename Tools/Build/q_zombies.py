# Read-only: placed zombies and zombie spawners in the open level, with position and the settings that matter for luring.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
r=lambda v:[round(x) for x in v.to_tuple()]
for a in EA.get_all_level_actors():
    n=a.get_class().get_name()
    if 'Zombie' in n or 'Shambler' in n:
        s='%s %s loc=%s yaw=%d'%(a.get_actor_label(),n,r(a.get_actor_location()),round(a.get_actor_rotation().yaw))
        for p in ('Count','Leash','BoxSize','LeashRadius','ShuffleRadius','Dormant','ThreatLevel','GiveUpSeconds','GiveUpDistance'):
            try: s+=' %s=%s'%(p,a.get_editor_property(p))
            except Exception: pass
        log(s)
