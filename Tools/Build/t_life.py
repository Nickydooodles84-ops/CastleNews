# Indicator against real torch life in every state, all sconces with the real Interact input, and frame time with the new lights on and off.
import pt, importlib, math, time; importlib.reload(pt)
SPOT={'Sconce_Yard_Throne':(190,-870,-90),'Sconce_Yard_Kitchen':(-870,190,180),'Sconce_Yard_Chapel':(870,190,0),'Sconce_Yard_Cellar':(-260,870,90),'Sconce_Kitchen':(-1130,-190,0),'Sconce_Chapel':(1130,-190,180),'Sconce_Cellar':(230,1130,-90)}
def scenario(T):
    yield 2; h=T.hero(); g=lambda o,p:o.get_editor_property(p); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); ic=T.comp(h,G+'/Player/BPC_Interaction'); pw=g(T.comp(h,G+'/Player/BPC_HeroUI'),'PromptW'); bad=[]
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    tx=lambda n: str(g(pw,n).get_text()); L=g(tc,'Light')
    def tap(n,s=.12): T.hold(n); yield s; T.release(n); yield .4
    def see(n,word):
        b=g(g(pw,'LifeBar'),'percent'); f=g(tc,'Fuel'); ok=abs(b-f)<.01 and tx('LifeWord')==word; T.log('%-5s %-16s bar=%.3f life=%.3f word="%s" light=%.0f lm'%('ok' if ok else 'BAD',n,b,f,tx('LifeWord'),L.intensity))
        if not ok: bad.append(n)
    for f in (.8,.4,.12):
        pt.setp(tc,'Fuel',f); yield .6; see('normal','burning steady'); pt.setp(tc,'Fuel',f); T.hold('IA_TorchRaise'); yield .8; see('raised','burning fast'); T.release('IA_TorchRaise'); yield .5
        pt.setp(tc,'Fuel',f); yield from tap('IA_TorchLower'); see('lowered','burning slow'); pt.setp(tc,'Fuel',f); T.hold('IA_TorchRaise'); yield .5; see('low to raised','burning fast'); T.release('IA_TorchRaise'); yield .5; see('released','burning steady')
        pt.setp(tc,'Fuel',f); yield from tap('IA_TorchSnuff',1.2); see('snuffed','put out'); pt.setp(tc,'Fuel',f); yield from tap('IA_TorchSnuff',1.2); see('relit by F','burning steady')
    c=g(g(pw,'LifeBar'),'fill_color_and_opacity'); T.log('colour at 12%%: %.2f %.2f %.2f'%(c.r,c.g,c.b))
    pt.setp(tc,'Fuel',.002); yield 2; see('burnt out','burnt out')
    S={a.get_actor_label():a for a in T.all(G+'/Interact/BP_Sconce')}; T.log('sconces %d'%len(S))
    for n,(x,y,yaw) in SPOT.items():
        pt.setp(tc,'Fuel',0.0); yield .3; T.tp(x,y,yaw,-200 if n=='Sconce_Cellar' else 100); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-5,yaw=yaw)); yield 1.2; foc=g(ic,'Focus').get_actor_label() if g(ic,'HasFocus') else None; p=tx('UseText')
        yield from tap('IA_Interact'); yield .2; ok=foc==n and abs(g(tc,'Fuel')-.5)<.03
        if not ok: bad.append(n)
        T.log('%-5s %-20s focus=%s prompt="%s" life=%.3f msg="%s"'%('ok' if ok else 'BAD',n,foc,p,g(tc,'Fuel'),tx('MsgText'))); yield .4
        if g(ic,'HasFocus') and g(ic,'Focus').get_actor_label()==n: T.log('   still focused when at its limit')
    see('after sconce','burning steady'); pt.setp(tc,'Fuel',.5); yield .4; see('half','burning steady')
    for d,x,y,yaw in (('Door_Throne',0,-880,-90),('Door_Kitchen',-880,0,180),('Door_Chapel',880,0,0)):
        pt.setp(tc,'Fuel',.1); T.tp(x,y,yaw); yield 1; f=g(ic,'Focus').get_actor_label() if g(ic,'HasFocus') else None; T.log('at %s with a low torch: focus=%s'%(d,f)); bad+=[] if f==d else [d]
    # frame time
    T.cmd('t.MaxFPS 0'); T.cmd('r.VSync 0'); pt.setp(tc,'Fuel',1.0); ls=[a.get_component_by_class(unreal.PointLightComponent) for a in S.values()]+[a.get_component_by_class(unreal.PointLightComponent) for a in T.all(G+'/Interact/BP_Fireplace') if 'Throne' not in a.get_actor_label()]
    for n,x,y,yaw,z in (('courtyard',0,-850,90,100),('courtyard corner',-800,-800,45,100),('kitchen',-1200,-300,150,100),('chapel',1200,-250,20,100),('cellar',-200,1250,70,-200)):
        T.tp(x,y,yaw,z); r=[]
        for on in (True,False,True,False):
            for l in ls: l.set_visibility(on)
            yield 1.5; t=time.time(); k=0
            while time.time()-t<3: yield 0; k+=1
            r.append((time.time()-t)/k*1000)
        a=(r[0]+r[2])/2; b=(r[1]+r[3])/2; T.log('%-17s new lights on %.1f ms (%.0f fps), off %.1f ms (%.0f fps)'%(n,a,1000/a,b,1000/b))
    for l in ls: l.set_visibility(True)
    T.log('RESULT bad=%s'%bad)
pt.start(scenario)
