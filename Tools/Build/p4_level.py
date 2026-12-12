# Places doors, hiding spots, throwables and task items. Re-running updates actors by label instead of duplicating.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; I=G+'/Interact/'; PH=G+'/Placeholder/'
R=lambda y: unreal.Rotator(roll=0,pitch=0,yaw=y); have={a.get_actor_label():a for a in EA.get_all_level_actors()}
def place(k,label,loc,yaw=0):
    a=have.get(label)
    if not a: a=EA.spawn_actor_from_class(load(I+k).generated_class(),V(*loc),R(yaw)); a.set_actor_label(label); a.set_folder_path('Gameplay/'+k[3:])
    a.set_actor_location_and_rotation(V(*loc),R(yaw),False,True); return a
def sub(a,n): return [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name()==n][0]
def mesh(a,m,mat,scale,off=(0,0,0),coll=True):
    c=sub(a,'Mesh'); c.set_static_mesh(load(m)); c.set_relative_scale3d(V(*scale)); c.set_relative_location(V(*off),False,True)
    if mat: c.set_material(0,load(PH+mat))
    c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if coll else unreal.CollisionEnabled.NO_COLLISION); return c
def glint(a,loc,scale=(.035,.035,.035)): g=sub(a,'Glint'); g.set_relative_location(V(*loc),False,True); g.set_relative_scale3d(V(*scale))
for l,loc,yaw,locked,zp in (('Throne',(0,-1000,0),0,False,True),('Cellar',(0,1000,0),0,True,False),('Kitchen',(-1000,0,0),90,False,False),('Chapel',(1000,0,0),90,True,False)):
    a=place('BP_Door','Door_'+l,loc,yaw); a.set_editor_property('DoorId',l); a.set_editor_property('Locked',locked); a.set_editor_property('ZombieProof',zp); glint(a,(70,0,110),(.035,.27,.035))
def hide(label,loc,yaw,kind):
    a=place('BP_HideSpot',label,loc,yaw)
    if kind=='cupboard': mesh(a,PH+'SM_PH_Cube','MI_PH_Wood',(.8,1.1,2.1),(0,0,105)); glint(a,(45,20,115))
    if kind=='tapestry': mesh(a,PH+'SM_PH_Cube','MI_PH_Cloth',(.06,1.7,2.6),(0,0,135),False); sub(a,'HidePoint').set_relative_location(V(0,0,92),False,True); glint(a,(8,0,120))
    if kind=='table': mesh(a,G+'/Greybox/Props/SM_Prop_Kitchen_Table','MI_PH_Wood',(.7,.5,.85))
    if kind in('table','under'): a.set_editor_property('ShowsSlats',False); sub(a,'HideCam').set_relative_location(V(40,0,38),False,True); glint(a,(95 if kind=='under' else 75,0,60))
    return a
hide('Hide_Cupboard_Courtyard',(-915,-330,0),0,'cupboard'); hide('Hide_Tapestry_Courtyard',(968,-330,0),180,'tapestry'); hide('Hide_Table_Courtyard',(-200,620,0),-90,'table')
a=hide('Hide_Cart_Courtyard',(-600,600,0),-20,'under'); glint(a,(150,0,60)); sub(a,'ExitPoint').set_relative_location(V(190,0,92),False,True); sub(a,'HideCam').set_relative_location(V(150,0,45),False,True)
a=hide('Hide_Table_Kitchen',(-1600,120,0),0,'under'); glint(a,(108,0,70)); sub(a,'ExitPoint').set_relative_location(V(160,0,92),False,True); sub(a,'HideCam').set_relative_location(V(108,0,45),False,True)
hide('Hide_Cupboard_Kitchen',(-1250,525,0),-90,'cupboard'); hide('Hide_Tapestry_Chapel',(1600,-568,0),90,'tapestry'); hide('Hide_Cupboard_Cellar',(-530,1500,0),0,'cupboard')
pots=[(-820,-560),(640,-470),(820,640),(-300,900),(-1150,-480),(-2050,420),(1150,480),(1900,-480),(-250,1150),(520,1700)]
for i,(x,y) in enumerate(pots):
    a=place('BP_Throwable','Throw_%s_%02d'%('Bone' if i%3==2 else 'Pot',i),(x,y,16))
    if i%3==2: mesh(a,PH+'SM_PH_Cylinder','MI_PH_Bone',(.09,.09,.42))
    else: mesh(a,PH+'SM_PH_Cylinder','MI_PH_Pot',(.24,.24,.3))
    glint(a,(0,0,30))
for l,item,loc,m,mat,sc,off in (('Item_Goose','Goose',(-1600,-190,90),'SM_PH_Sphere','MI_PH_Goose',(.42,.26,.28),(0,0,14)),('Item_Candle','Candle',(2050,0,112),'SM_PH_Cylinder','MI_PH_Bone',(.07,.07,.3),(0,0,15)),('Item_Shoe','Shoe',(0,2000,6),'SM_PH_Cube','MI_PH_Wood',(.28,.11,.1),(0,0,5))):
    a=place('BP_TaskItem',l,loc); a.set_editor_property('ItemId',item); mesh(a,PH+m,mat,sc,off,False); glint(a,(0,0,42))
unreal.SystemLibrary.execute_console_command(None,'RebuildNavigation')
log(unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True))
log(len([a for a in EA.get_all_level_actors() if str(a.get_folder_path()).startswith('Gameplay')]))
