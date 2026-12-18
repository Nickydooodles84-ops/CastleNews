# Zombie horde v2 (g10_zombie_ai): spawn spread, overhead photo, foot-slide / leash sampling, walk-vs-run by distance,
# close-up of a runner, sneaking vs walking behind a zombie. ARGS: photo prefix (default hd).
import pt, importlib, math; importlib.reload(pt)
PRE=ARGS[0] if ARGS else 'hd'; V=unreal.Vector; ML=unreal.MathLibrary; ZP=G+'/AI/BP_Zombie_Shambler'
def ctl(z): return z.get_controller()
def st(z): c=ctl(z); return c.get_editor_property('CurState') if c else -1
def mx(z): return z.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property('max_walk_speed')
def sp(z): v=z.get_velocity(); return math.hypot(v.x,v.y)
def rate(z): return z.get_component_by_class(unreal.SkeletalMeshComponent).get_editor_property('global_anim_rate_scale')
def home(z): h=z.get_editor_property('HomeLocation'); l=z.get_actor_location(); return math.hypot(l.x-h.x,l.y-h.y)
def room(l):
    if l.z<-150: return 'cellar'
    if l.x<-1000: return 'kitchen'
    if l.x>1000: return 'chapel'
    return 'courtyard'
def scenario(T):
    yield 2.0; h=T.hero(); zs=T.all(ZP); w=T.world()
    pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True)   # the hero survives the chase checks
    pt.setp(h,'InSafeZone',True)
    by={}
    for z in zs: by.setdefault(room(z.get_actor_location()),[]).append(z)
    T.log('zombies %d: %s'%(len(zs),{k:len(v) for k,v in sorted(by.items())}))
    T.log('threat counts %s, hidden (dormant) %d, variants %s'%({t:sum(1 for z in zs if z.get_editor_property('ThreatLevel')==t) for t in (0,1,2)},sum(1 for z in zs if z.get_editor_property('Dormant')),[z.get_editor_property('ZombieVariant') for z in zs]))
    T.log('spawners %s'%[(a.get_actor_label(),a.get_editor_property('Count'),round(a.get_editor_property('MinSpacing'))) for a in T.all(G+'/AI/BP_ZombieSpawner')])
    T.log('walk/run speeds %s'%sorted({(round(z.get_editor_property('WalkSpeed')),round(z.get_editor_property('RunSpeed'))) for z in zs}))
    gap,pa,pb=min(((a.get_actor_location()-b.get_actor_location()).length(),a,b) for i,a in enumerate(zs) for b in zs[i+1:]); T.log('closest pair %s %s / %s %s'%(pa.get_name()[-6:],[round(x) for x in pa.get_actor_location().to_tuple()],pb.get_name()[-6:],[round(x) for x in pb.get_actor_location().to_tuple()]))
    doors={'courtyard':V(0,-1000,0),'kitchen':V(-1000,0,0),'chapel':V(1000,0,0),'cellar':V(0,1000,-300)}
    T.log('closest pair %.0f cm; nearest to its room door %s'%(gap,{k:round(min(math.hypot(z.get_actor_location().x-doors[k].x,z.get_actor_location().y-doors[k].y) for z in v)) for k,v in by.items()}))
    for z in zs: z.call_method('SetDormant',(False,))
    # ---- overhead photo -------------------------------------------------------
    h.set_actor_hidden_in_game(True); hid=[]
    for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.StaticMeshActor):
        n=a.get_actor_label().lower()
        if any(k in n for k in ('roof','ceil','sky','canopy','beam')) or a.get_actor_location().z>600: a.set_actor_hidden_in_game(True); hid.append(a)
    gs=unreal.get_default_object(unreal.GameplayStatics); tr=unreal.Transform(location=V(0,350,5200),rotation=unreal.Rotator(roll=0,pitch=-90,yaw=0))
    cam=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.CameraActor.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(cam,tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio',False); cam.camera_component.set_editor_property('field_of_view',70.0)
    cam.set_actor_location_and_rotation(V(0,350,5200),unreal.Rotator(roll=0,pitch=-90,yaw=0),False,True); T.pc().set_view_target_with_blend(cam,0.0)
    yield 1.0; T.cmd('viewmode unlit'); yield 0.5; T.shot(PRE+'_overhead'); yield 1.0; T.cmd('viewmode lit'); yield 0.3
    for a in hid: a.set_actor_hidden_in_game(False)
    T.pc().set_view_target_with_blend(h,0.0)
    # ---- 24 s of unaware wandering: feet vs ground speed, leash ---------------------
    T.tp(0,-1600,90); far=0; samples=[]; moving=0
    for i in range(24):
        yield 1.0
        for z in zs:
            d=home(z); far=max(far,d); s=sp(z)
            if s>3: moving+=1; samples.append((s/max(mx(z),1),rate(z),s,z.get_editor_property('ZombieVariant')))
        if i%6==5: T.log('t%2d states %s, furthest from home %.0f cm, moving now %d'%(i+1,[st(z) for z in zs].count(0),far,sum(1 for z in zs if sp(z)>3)))
    if samples:
        T.log('wander: %d moving samples, speed %.1f-%.1f cm/s, speed/max %.2f-%.2f, anim rate %.2f-%.2f'%(len(samples),min(s[2] for s in samples),max(s[2] for s in samples),min(s[0] for s in samples),max(s[0] for s in samples),min(s[1] for s in samples),max(s[1] for s in samples)))
    T.log('leash: furthest any zombie got from home = %.0f cm (leash 300 + shuffle 250)'%far)
    # ---- sight: 800 cm = alert and walk, 450 cm = chase and run -----------------
    def clear(q,d):   # open floor straight ahead of q for d cm, nothing in the way at eye height
        l=q.get_actor_location(); f=q.get_actor_forward_vector(); e=V(l.x+f.x*d,l.y+f.y*d,l.z+60)
        hit=unreal.SystemLibrary.line_trace_single(w,l+V(0,0,60),e,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[q,h],unreal.DrawDebugTrace.NONE,True)
        return hit is None and abs(e.x)<1000 and abs(e.y)<1000
    cz=[q for q in by.get('courtyard',[]) if q.get_editor_property('ThreatLevel')==0]; ok=[q for q in cz if clear(q,720)]; z2=ok[1] if len(ok)>1 else None
    T.log('courtyard zombies with a clear 720 cm view: %d of %d'%(len(ok),len(cz))); z=(ok or cz)[0]
    others=[q for q in zs if q!=z]
    for q in others: q.get_component_by_class(unreal.CharacterMovementComponent).set_editor_property('max_walk_speed',0.0)
    h.set_actor_hidden_in_game(False); pt.setp(h,'InSafeZone',False)
    tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); tc.call_method('RelightAtFire',(1.0,)); T.hold('IA_TorchRaise'); yield 1.0   # raised torch: zombies see up to 900 cm
    T.log('torch raised, visibility %.2f'%tc.call_method('GetTorchVisibility'))
    for dist in (680,400):   # seen beyond ChaseRange 600 = alert walk; inside = run (a second, unaware zombie)
        if dist==400 and z2: z=z2
        l=z.get_actor_location(); f=z.get_actor_forward_vector(); p=V(l.x+f.x*dist,l.y+f.y*dist,l.z+5); yaw=ML.find_look_at_rotation(p,l).yaw
        T.tp(p.x,p.y,yaw,p.z); cm=z.get_component_by_class(unreal.CharacterMovementComponent); T.log('hero %d cm in front of %s (variant %d), accel %.0f, braking %.0f, yaw rate %.0f'%(dist,z.get_name()[-6:],z.get_editor_property('ZombieVariant'),cm.get_editor_property('max_acceleration'),cm.get_editor_property('braking_deceleration_walking'),cm.get_editor_property('rotation_rate').yaw))
        for k in range(8):
            yield 0.4
            l=z.get_actor_location(); T.log('  %.1fs state %d max %.0f speed %.0f anim rate %.2f dist %.0f seeing %s'%((k+1)*0.4,st(z),mx(z),sp(z),rate(z),(h.get_actor_location()-l).length(),ctl(z).get_editor_property('Seeing')))
            if dist==400 and k==4:
                hl=h.get_actor_location(); r=h.get_actor_right_vector(); c=hl+r*170+V(0,0,40)-h.get_actor_forward_vector()*120; cam.set_actor_location_and_rotation(c,ML.find_look_at_rotation(c,l+V(0,0,60)),False,True)
                T.pc().set_view_target_with_blend(cam,0.0); yield 0.05; T.shot(PRE+'_runner'); yield 0.4; T.pc().set_view_target_with_blend(h,0.0)
        if dist==680: T.tp(0,-1600,90); yield 0.2; ctl(z).call_method('ResetBrain'); yield 3.0
    T.held.clear(); T.tp(0,-1600,90); yield 0.5
    # ---- sneaking vs walking past a zombie from behind ----------------------------
    spare=[q for q in cz if q not in ok[:2]]
    for q in zs:   # only the two test zombies stay awake, so nothing else hunts the hero
        if q not in spare[:2]: q.call_method('SetDormant',(True,))
    yield 0.5; h=T.hero()
    for mode,q in (('sneak',spare[0]),('walk',spare[1])):
        q.get_controller().call_method('ResetBrain')
        q.get_component_by_class(unreal.CharacterMovementComponent).set_editor_property('max_walk_speed',0.0)
        l=q.get_actor_location(); f=q.get_actor_forward_vector(); r=q.get_actor_right_vector()
        p=l-f*220-r*250; T.tp(p.x,p.y,ML.find_look_at_rotation(p,l-f*220+r*250).yaw,l.z+5); yield 0.3
        if mode=='sneak': T.hold('IA_Sneak')
        T.hold('IA_Move',(0,1,0)); s0=st(q); m=0.0
        for k in range(10):
            yield 0.4; m=max(m,sp(h))
        T.held.clear(); yield 1.0
        T.log('%s behind %s: hero speed %.0f, closest pass ~220 cm, zombie state %d -> %d, alert %.2f'%(mode,q.get_name()[-6:],m,s0,st(q),ctl(q).get_editor_property('Alert')))
    T.pc().set_view_target_with_blend(h,0.0); cam.destroy_actor()
pt.start(scenario)
