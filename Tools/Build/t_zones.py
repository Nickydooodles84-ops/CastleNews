# Storm muffling and ambience per spot: teleports the hero, waits, logs which zones are Inside and the weather's live level / cutoff.
import pt, importlib; importlib.reload(pt)
SP=[('courtyard',(0,0,100)),('yard_by_tower',(700,-800,100)),('tower_ground',(870,-940,100)),('tower_mid',(1150,-850,450)),('gallery',(0,-800,900)),('throne',(-300,-1300,900)),
    ('tunnel',(700,-1200,-700)),('stair_bottom',(850,-1100,-700)),('dungeon',(0,-1400,-700)),('courtyard_again',(0,0,100))]
def scenario(T):
    yield 1.5; g=lambda o,p:o.get_editor_property(p); w=T.all(G+'/Core/BP_Weather')[0]; zs=T.all(G+'/Core/BP_AmbienceZone')
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    for n,(x,y,z) in SP:
        T.tp(x,y,0,z); yield 3.5
        T.log('%-15s inside %s rain level %.2f cutoff %d'%(n,[a.get_actor_label()[9:] for a in zs if g(a,'Inside')],g(w,'Level'),g(w,'Cutoff')))
pt.start(scenario)
