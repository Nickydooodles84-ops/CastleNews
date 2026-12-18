# PIE: the hero walks through every SM_Wall_Door_4m doorway both ways with real move input (doors unlocked and opened first, zombies
# dormant, invincible). Per doorway and direction: start 170 cm out on one side, walk at the opening's centre, pass = ends 80+ cm past the
# wall within 4 s. Touches checkpoints on the way: back up Saved/SaveGames/CastleSlot.sav first and restore it after.
import pt, importlib, math; importlib.reload(pt)
G = '/Game/CastleNews'; V = unreal.Vector
def scenario(T):
    yield 1.0; g = lambda o, p: o.get_editor_property(p); now = lambda: unreal.GameplayStatics.get_time_seconds(T.world())
    h = T.hero(); pt.setp(T.comp(h, G + '/Player/BPC_HeroHealth'), 'Invincible', True)
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    doors = T.all(G + '/Interact/BP_Door')
    for d in doors:
        try: T.gm().call_method('UnlockDoor', (g(d, 'DoorId'),))
        except Exception: pass
    walls = [a for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(), unreal.StaticMeshActor)
             if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'SM_Wall_Door_4m']
    fails = 0
    for wa in walls:
        t = wa.get_actor_transform(); c = t.transform_location(V(200, 0, 0)); f = t.transform_direction(V(0, 1, 0)); f = f * (1.0 / f.length())
        near = min(doors, key=lambda d: (d.get_actor_location() - c).length()) if doors else None
        if near and (near.get_actor_location() - c).length() < 300 and not g(near, 'IsOpen'):
            near.call_method('Interact', (h,)); yield 1.2
        for sgn in (1, -1):
            s = c + f * (170 * sgn); e = c - f * (170 * sgn)
            T.tp(s.x, s.y, math.degrees(math.atan2(e.y - s.y, e.x - s.x)), c.z + 100); yield .5
            T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=-8, yaw=math.degrees(math.atan2(e.y - s.y, e.x - s.x))))
            T.hold('IA_Move', (0, 1, 0)); t0 = now(); d = 0
            while now() - t0 < 4.0:
                yield .05
                d = (h.get_actor_location() - c).dot(f) * -sgn   # distance past the wall
                if d > 80: break
            T.release('IA_Move'); yield .2
            ok = d > 80; fails += 0 if ok else 1
            p = h.get_actor_location()
            T.log('%-4s %-28s %s side -> %.0f cm past the wall in %.1f s (end %.0f %.0f %.0f)%s' % ('OK' if ok else 'FAIL', wa.get_actor_label()[:28], 'front' if sgn > 0 else 'back ', d, now() - t0, p.x, p.y, p.z,
                  '' if not near or (near.get_actor_location() - c).length() >= 300 else '  door %s open=%s' % (near.get_actor_label(), g(near, 'IsOpen'))))
    T.log('%d doorways x 2 directions, %d failed' % (len(walls), fails))
pt.start(scenario)
