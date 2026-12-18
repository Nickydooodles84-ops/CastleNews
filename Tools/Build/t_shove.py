# PIE test, shove only: puts one zombie 120 cm in front of the hero in the courtyard (all other zombies dormant), shoves it three times
# (waiting out the cooldown each time). Logs the live shove values, the knockback (hero-zombie distance before -> furthest while
# stunned), how high it was lifted and the stun time. Start PIE first, run this, read with wait.sh. Leaves the other zombies dormant.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.0
    h=T.hero(); ic=T.comp(h,G+'/Player/BPC_Interaction'); g=lambda o,p:o.get_editor_property(p)
    def sg(o,k):
        try: return round(o.get_editor_property(k),2)
        except Exception: return '-'
    T.log('live shove: '+' '.join('%s=%s'%(k,sg(ic,k)) for k in ('ShoveRange','ShovePush','ShoveLift','ShoveCone','ShoveCooldown')))
    zs=T.all(G+'/AI/BP_Zombie_Shambler'); z=zs[0]
    for o in zs: o.call_method('SetDormant',(o!=z,))
    for run in range(3):
        T.tp(0,-300,90); yield .6
        hl=h.get_actor_location(); z.get_controller().stop_movement()
        z.set_actor_location_and_rotation(unreal.Vector(hl.x,hl.y+120,hl.z),unreal.Rotator(0,0,-90),False,True); yield .4
        d0=(h.get_actor_location()-z.get_actor_location()).length(); z0=z.get_actor_location().z; n0=g(ic,'ShovesLanded')
        T.hold('IA_Shove'); yield .12; T.release('IA_Shove'); yield .05
        t0=unreal.GameplayStatics.get_time_seconds(T.world()); m=0; up=0
        while g(z,'Stunned'):
            m=max(m,(h.get_actor_location()-z.get_actor_location()).length()); up=max(up,z.get_actor_location().z-z0); yield .03
        T.log('run %d: landed=%d knock %.0f -> %.0f cm (+%.0f), lifted %.0f cm, stunned %.2f s'%(run,g(ic,'ShovesLanded')-n0,d0,m,m-d0,up,unreal.GameplayStatics.get_time_seconds(T.world())-t0))
        yield 2.2
    T.held.clear()
pt.start(scenario)
