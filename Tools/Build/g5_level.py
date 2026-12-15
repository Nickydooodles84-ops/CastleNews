# Fireplaces: one in every room plus the four throne room braziers. Safe to re-run (found by label). Run g2_nav after moving one.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
# the throne room no longer refills the torch by itself: you use a brazier. Tick AutoRefill on Checkpoint_Throne to get that back.
cp=load(G+'/Core/BP_Checkpoint'); HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; vars(cp,'AutoRefill bool False'); defaults(cp); BEL.compile_blueprint(cp); BT_inv(cp)
src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p5_core.py',encoding='utf8').read(); ATT=':AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop"'
act=src[src.index('=== Activate'):src.index('=== CheckInside')]%(HERO,G+'/Audio/SFX_PH_Torch_Light.SFX_PH_Torch_Light')
act=act.replace('  (if (not $SafeZone)','  (if $SafeZone\n    (if $AutoRefill (Class|BPCTorchController|RefuelTorch :self (Class|BPThirdPersonCharacter|GetTorchController :self Who) :Amount 1.0))\n    (else',1).replace(ATT+'))',ATT+')))',1)
for e in funcs(cp,act): log('ERR '+e)
done(cp); log(BT.read_graph_dsl(BT.get_graph(cp,'Activate')))
have={a.get_actor_label():a for a in EA.get_all_level_actors()}; K=load(G+'/Interact/BP_Fireplace').generated_class()
sub=lambda a,n:[c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name()==n][0]
def fire(label,loc):
    a=have.get(label)
    if not a: a=EA.spawn_actor_from_class(K,V(*loc)); a.set_actor_label(label); a.set_folder_path('Gameplay/Fireplace'); have[label]=a
    a.set_actor_location(V(*loc),False,True); return a
def glint(a,*loc): sub(a,'Glint').set_relative_location(V(*loc),False,True)
# no fire in the middle of the courtyard: it lit too much, the wall sconces (g6_torch) light the edges instead
if 'Fire_Courtyard' in have: EA.destroy_actor(have.pop('Fire_Courtyard'))
for l,loc in (('Chapel',(1950,450,0)),('Cellar',(-500,1840,-300))): glint(fire('Fire_'+l,loc),0,0,160)
# throne room: the braziers, their fires and lights are already there, so these only add the interaction
def bare(a):
    for n in ('Bowl','Fire','Embers','FireLight'): sub(a,n).set_editor_property('visible',False)
    sub(a,'Bowl').set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); sub(a,'Bowl').set_editor_property('can_ever_affect_navigation',False); sub(a,'Fire').set_editor_property('auto_activate',False); sub(a,'Embers').set_editor_property('auto_activate',False)
for i in ('00','01','10','11'): p=have['Prop_Brazier_'+i].get_actor_location(); a=fire('Fire_Throne_'+i,(p.x,p.y,0)); glint(a,0,0,160); bare(a)
# kitchen: the fire burns inside the existing hearth; stand on either side of the cauldron to use it
a=fire('Fire_Kitchen',(-2075,0,0)); b=sub(a,'Bowl'); b.set_editor_property('visible',False); b.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); b.set_editor_property('can_ever_affect_navigation',False)
sub(a,'Fire').set_relative_location(V(30,0,18),False,True); sub(a,'Fire').set_relative_scale3d(V(1.6,2.4,.9)); sub(a,'Embers').set_relative_location(V(40,0,40),False,True)
c=sub(a,'FireLight'); c.set_relative_location(V(75,100,70),False,True); c.set_editor_property('attenuation_radius',800.0); glint(a,60,110,95)
log('saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
