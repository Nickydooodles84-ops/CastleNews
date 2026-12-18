# PIE test for g25_health: the health bar follows OnHealthChanged; F7 / F8 debug keys; the 1.2 s invulnerability; wound effects at 40 and
# their end above 40; a real zombie bite (AttackDamage 20); checkpoint heal (Recover); death (OnDied, Deaths +1, IsDown). Start PIE, run
# this, read with wait.sh. The level reloads about 3 s after the death at the end.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.5
    h = T.hero(); hp = T.comp(h, G + '/Player/BPC_HeroHealth'); ui = T.comp(h, G + '/Player/BPC_HeroUI'); g = lambda o, p: o.get_editor_property(p)
    zs = T.all(G + '/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant', (True,))
    bar = lambda: g(g(g(ui, 'HealthW'), 'HealthFill'), 'percent') if g(ui, 'HealthW') else -1
    pp = [c for c in h.get_components_by_class(unreal.PostProcessComponent) if c.get_name() == 'HurtPP'][0]
    st = lambda tag: T.log('%-28s health %5.1f  bar %.2f  wounded %s  edge %.2f  hits %d' % (tag, g(hp, 'Health'), bar(), g(hp, 'Wounded'), g(pp, 'blend_weight'), g(hp, 'Hits')))
    T.tp(0, -300, 90); yield .5; st('start')
    def key(n): T.hold(n); yield .12; T.release(n); yield .3
    yield from key('IA_DebugHurt'); st('F7 (hurt 20)')
    yield from key('IA_DebugHeal'); st('F8 (heal 20)')
    yield 1.4; hp.call_method('DamageHero', (20.0,)); hp.call_method('DamageHero', (20.0,)); yield .2; st('two hits at once (1 counts)')
    yield 1.4; hp.call_method('DamageHero', (20.0,)); yield 1.4; hp.call_method('DamageHero', (20.0,)); yield 2.5; st('down to 40: wounded')
    yield from key('IA_DebugHeal'); yield 2.5; st('F8 to 60: wound over')
    # a real bite: one zombie 120 cm in front of the hero runs its own attack (its senses scale with the torch, unlit here)
    z = zs[0]; z.call_method('SetDormant', (False,)); hl = h.get_actor_location(); z.get_controller().stop_movement()
    z.set_actor_location_and_rotation(unreal.Vector(hl.x, hl.y + 120, hl.z), unreal.Rotator(0, 0, -90), False, True); h0 = g(hp, 'Health'); t = 0; yield .3
    n0 = g(z, 'HitsLanded'); ok = z.call_method('TryAttack')   # the zombie's own attack: montage, lunge, then AttackHit -> ApplyDamage(AttackDamage)
    T.log('TryAttack started %s, AttackDamage %.0f, reach %.0f, distance %.0f' % (ok, g(z, 'AttackDamage'), g(z, 'AttackReach'), (z.get_actor_location() - h.get_actor_location()).length()))
    tr = []
    for i in range(14):
        yield .1; d = h.get_actor_location() - z.get_actor_location(); f = z.get_actor_forward_vector(); n = max(1, (d.x * d.x + d.y * d.y) ** .5)
        tr.append('%d:%d/%.2f%s%s' % (i, n, (d.x * f.x + d.y * f.y) / n, 'S' if g(z, 'Stunned') else '', 'A' if g(z, 'Attacking') else ''))
    T.log('attack: distance/facing every 0.1 s (S stunned, A attacking): ' + ' '.join(tr) + '  windup %.2f' % g(z, 'AttackWindup')); t = 1.4
    while g(hp, 'Health') == h0 and t < 10: yield .1; t += .1
    st('zombie TryAttack, hit after %.1f s' % t); T.log('zombie HitsLanded +%d' % (g(z, 'HitsLanded') - n0))
    yield 1.4; h0 = g(hp, 'Health'); unreal.GameplayStatics.apply_damage(h, 20.0, None, None, None); yield .2; st('engine ApplyDamage 20 (was %.0f)' % h0)
    z.call_method('SetDormant', (True,)); z.set_actor_location(unreal.Vector(hl.x + 1500, hl.y, hl.z), False, True)
    yield 1.4; hp.call_method('Recover'); yield 2.5; st('checkpoint Recover')
    # death
    d0 = g(hp, 'Deaths'); pt.setp(hp, 'Health', 20.0); yield 1.4; hp.call_method('DamageHero', (20.0,)); yield .3
    st('death'); T.log('IsDown %s  Deaths %d -> %d' % (g(h, 'IsDown'), d0, g(hp, 'Deaths')))
    T.held.clear()
pt.start(scenario)
