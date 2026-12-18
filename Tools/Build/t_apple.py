# PIE test for g26_apple. For each placed apple: put the hero 160 cm out on the open side, then slide the capsule (swept, so props and walls
# stop it) toward the apple; log how close it got and whether the apple was eaten. First apple: at full health it must stay; hurt the hero while
# standing in it and it must be eaten within ~0.3 s (+25). The rest: health 50 -> 75. Start PIE, run this, read with wait.sh.
import pt, importlib; importlib.reload(pt)
APPROACH = {  # apple label: (dx, dy) direction from the apple toward open floor, floor height
    'Apple_Kitchen_Table': ((1, 0), 0), 'Apple_Kitchen_Barrel': ((.7, -.7), 0), 'Apple_Yard_Crate0': ((-1, 0), 0), 'Apple_Yard_Crate3': ((-.7, -.7), 0),
    'Apple_Cellar_Barrels': ((.7, -.7), -300), 'Apple_Cellar_Corner': ((-.7, -.7), -300), 'Apple_Gallery_Corner': ((.7, -.7), 800), 'Apple_Dungeon_Corner': ((.7, .3), -800)}
def scenario(T):
    yield 1.5
    h = T.hero(); hp = T.comp(h, G + '/Player/BPC_HeroHealth'); g = lambda o, p: o.get_editor_property(p)
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    apples = {a.get_actor_label(): a for a in T.all(G + '/Interact/BP_Pickup_Apple')}; T.log('%d apples' % len(apples))
    first = True; ok = 0
    for n, ((dx, dy), fz) in APPROACH.items():
        a = apples.get(n)
        if not a: T.log('%-22s MISSING' % n); continue
        al = a.get_actor_location(); yaw = unreal.MathLibrary.deg_atan2(-dy, -dx)
        T.tp(al.x + dx * 160, al.y + dy * 160, yaw, fz + 100); yield .3
        if not first: pt.setp(hp, 'Health', 50.0)
        h0 = g(hp, 'Health')
        for i in range(32):   # swept 5 cm steps toward the apple
            p = h.get_actor_location(); h.set_actor_location(unreal.Vector(p.x - dx * 5, p.y - dy * 5, p.z), True, False)
            if g(a, 'Taken') if unreal.SystemLibrary.is_valid(a) else True: break
            yield .03
        yield .5
        p = h.get_actor_location(); d = ((p.x - al.x) ** 2 + (p.y - al.y) ** 2) ** .5
        gone = not unreal.SystemLibrary.is_valid(a) or g(a, 'Taken')
        if first:
            T.log('%-22s full health: reached %3d cm, eaten %s (should be False), health %.0f' % (n, d, gone, g(hp, 'Health')))
            yield 1.4; hp.call_method('DamageHero', (30.0,)); h1 = g(hp, 'Health'); yield .6
            gone = not unreal.SystemLibrary.is_valid(a) or g(a, 'Taken')
            T.log('%-22s hurt to %.0f while standing in it: eaten %s, health %.0f' % (n, h1, gone, g(hp, 'Health'))); ok += gone and g(hp, 'Health') == h1 + 25; first = False
        else:
            T.log('%-22s reached %3d cm (hero z %d), eaten %s, health %.0f -> %.0f' % (n, d, p.z, gone, h0, g(hp, 'Health'))); ok += gone and g(hp, 'Health') == h0 + 25
    yield 1.0
    left = [a.get_actor_label() for a in T.all(G + '/Interact/BP_Pickup_Apple')]
    T.log('%d of %d healed 25; apples left in the level: %s' % (ok, len(APPROACH), left))
    T.held.clear()
pt.start(scenario)
