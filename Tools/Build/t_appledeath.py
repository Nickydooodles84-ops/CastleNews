# PIE test for g26_apple persist, in steps (the level reloads between them). ARGS: eat | check | newgame
#   eat     - eats Apple_Kitchen_Table and Apple_Yard_Crate3 (health 50, hero moved onto them), then kills the hero (level reloads ~3 s later)
#   check   - logs which apples exist and the game instance's EatenApples (run after the reload)
#   save    - eats Apple_Kitchen_Barrel, then saves at the kitchen checkpoint (BP_CastleGameMode.SaveAt) and reads EatenApples back from the slot.
#             Overwrites the CastleSlot save: back it up first.
#   newgame - calls BPC_HeroHealth.NewGame (fresh start: the list must be cleared; run check after the reload)
import pt, importlib; importlib.reload(pt)
STEP = (ARGS or ['check'])[0]
def scenario(T):
    yield 1.0
    h = T.hero(); hp = T.comp(h, G + '/Player/BPC_HeroHealth'); g = lambda o, p: o.get_editor_property(p)
    inst = unreal.GameplayStatics.get_game_instance(T.world())
    apples = {a.get_actor_label(): a for a in T.all(G + '/Interact/BP_Pickup_Apple')}
    T.log('%s: world time %.1f s, hero down %s; %d apples %s; EatenApples "%s"' % (STEP, unreal.GameplayStatics.get_time_seconds(T.world()), g(h, 'IsDown'), len(apples), sorted(apples), g(inst, 'EatenApples')))
    if STEP == 'eat':
        for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
        for n in ('Apple_Kitchen_Table', 'Apple_Yard_Crate3'):
            a = apples[n]; l = a.get_actor_location(); pt.setp(hp, 'Health', 50.0)
            T.tp(l.x, l.y, 0, l.z + 100); yield .6
            T.log('%s PickupId "%s" eaten %s, health %.0f' % (n, g(a, 'PickupId'), not unreal.SystemLibrary.is_valid(a) or g(a, 'Taken'), g(hp, 'Health')))
        T.log('EatenApples now "%s"; killing the hero' % g(inst, 'EatenApples'))
        T.tp(-1300, 0, 0, 100); yield .3; pt.setp(hp, 'Health', 20.0); yield 1.4; hp.call_method('DamageHero', (20.0,)); yield .3
        T.log('IsDown %s' % g(h, 'IsDown'))
    if STEP == 'save':
        a = apples['Apple_Kitchen_Barrel']; l = a.get_actor_location(); pt.setp(hp, 'Health', 50.0); T.tp(l.x, l.y, 0, l.z + 100); yield .6
        gm = unreal.GameplayStatics.get_game_mode(T.world()); gm.call_method('SaveAt', (unreal.Vector(-1300, 0, 100), 0.0, 'Checkpoint_Kitchen')); yield .3
        sg = unreal.GameplayStatics.load_game_from_slot('CastleSlot', 0)
        T.log('instance "%s"  slot "%s"' % (g(inst, 'EatenApples'), g(sg, 'EatenApples')))
    if STEP == 'newgame': hp.call_method('NewGame')
pt.start(scenario)
