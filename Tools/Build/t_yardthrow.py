# PIE test for the courtyard throwables (g23_yardthrow): for one rock, one turnip and one bottle, the hero walks up (teleported 90 cm
# away, facing it), presses E, then aims and throws toward the courtyard centre. Logs whether it was picked up, where it landed, whether
# it broke (hidden) or stayed, and how many zombies were lured. Start PIE first, run this, read with wait.sh. ARGS: item labels without Throw_Yard_ (default Rock_02 Turnip_02 Bottle_02).
import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    yield 1.0
    h = T.hero(); ic = T.comp(h, G + '/Player/BPC_Interaction'); g = lambda o, p: o.get_editor_property(p)
    ths = {t.get_actor_label(): t for t in T.all(G + '/Interact/BP_Throwable')}
    zs = T.all(G + '/AI/BP_Zombie_Shambler')
    for n in (['Throw_Yard_' + a for a in ARGS] or ['Throw_Yard_Rock_02', 'Throw_Yard_Turnip_02', 'Throw_Yard_Bottle_02']):
        t = ths[n]
        if t not in T.all(G + '/Interact/BP_Throwable'): T.log('%s GONE before its turn' % n); continue
        p = t.get_actor_location(); d = math.hypot(p.x, p.y); ux, uy = -p.x / d, -p.y / d   # towards the centre
        yaw = math.degrees(math.atan2(-uy, -ux)); T.tp(p.x + ux * 90, p.y + uy * 90, yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=-35, yaw=yaw))
        for z in zs: z.call_method('SetDormant', (True,))   # nobody grabs the hero while it picks up
        yield .5
        T.hold('IA_Interact'); yield .12; T.release('IA_Interact'); yield .4
        held = g(ic, 'HasHeld'); T.log('%s: prompt %r, picked up %s' % (n, str(g(t, 'Prompt')), held))
        if not held: continue
        for z in zs: z.call_method('SetDormant', (False,))
        T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=5, yaw=yaw + 180)); yield .2
        T.hold('IA_Throw'); yield .5; T.release('IA_Throw'); m = [c for c in t.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Mesh'][0]; track = []; touch = None
        for i in range(25):
            yield .1; w = m.get_world_location(); zd = min((z.get_actor_location() - w).length() for z in zs); touch = touch or (w if w.z < 30 else None); track.append('%d:%d/%d' % (i, w.z, zd))
        T.log('height/nearest zombie every 0.1 s: ' + ' '.join(track)); w = m.get_world_location()
        if touch: T.log('  skid after first touching down: %d cm; physics on %s; actor %d cm from the item' % (math.hypot(w.x - touch.x, w.y - touch.y), m.is_simulating_physics(), (t.get_actor_location() - w).length()))
        q = m.get_world_location()
        lured = sum(1 for z in zs if z.get_controller() and g(z.get_controller(), 'Lured'))
        T.log('%s: thrown, landed at %s, %s; zombies lured %d (lure range %d, %s)' % (n, [round(v) for v in q.to_tuple()], 'broke' if not m.is_visible() else 'still there',
              lured, g(t, 'LureRange'), 'full on a break' if g(t, 'Breaks') else 'half on landing'))
        if m.is_visible():
            # the failure case: a zombie standing right on the landed item
            T.log('  physics still on %s, blocks pawns %s' % (m.is_simulating_physics(), m.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN) == unreal.CollisionResponseType.ECR_BLOCK))
            z = zs[0]; z.get_controller().stop_movement(); z.set_actor_location(unreal.Vector(q.x, q.y, q.z + 95), False, True)
            for i in range(10): yield .1
            T.log('  zombie dropped on it: item height %d (was %d), still visible %s' % (m.get_world_location().z, q.z, m.is_visible()))
            z.set_actor_location(unreal.Vector(q.x + 400, q.y, 92), False, True)
            for o in zs: o.call_method('SetDormant', (True,))
            d = math.hypot(q.x, q.y) or 1; T.tp(q.x - q.x / d * 90, q.y - q.y / d * 90, math.degrees(math.atan2(q.y, q.x))); T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=-35, yaw=math.degrees(math.atan2(q.y, q.x)))); yield .5
            T.hold('IA_Interact'); yield .12; T.release('IA_Interact'); yield .4
            hd = g(ic, 'Held') if g(ic, 'HasHeld') else None
            T.log('  E after landing (one throw per item by design, so expect nothing): holding %s; actor at %s, mesh at %s' % (hd.get_actor_label() if hd else 'nothing', [round(v) for v in t.get_actor_location().to_tuple()], [round(v) for v in m.get_world_location().to_tuple()]))
            if hd:
                hm = [c for c in hd.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Mesh'][0]; tr = []
                T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=5, yaw=math.degrees(math.atan2(-q.y, -q.x)))); T.hold('IA_Throw'); yield .5; T.release('IA_Throw')
                for i in range(30): yield .1; tr.append('%d' % hm.get_world_location().z)
                T.log('  rethrown %s height every 0.1 s: %s; physics on %s' % (hd.get_actor_label(), ' '.join(tr), hm.is_simulating_physics()))
        yield 3
        T.log('  5 s later: physics on %s, height %d' % (m.is_simulating_physics(), m.get_world_location().z) if t in T.all(G + '/Interact/BP_Throwable') else '  %s GONE' % n)
    T.held.clear()
pt.start(scenario)
