import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.2
    h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); ic=T.comp(h,G+'/Player/BPC_Interaction'); I=G+'/Interact/'; g=lambda o,p:o.get_editor_property(p)
    zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; z=zs['Shambler_Courtyard']; ct=z.get_controller()
    for o in zs.values(): o.call_method('SetDormant',(True,))
    doors={d.get_actor_label():d for d in T.all(I+'BP_Door')}; hides={d.get_actor_label():d for d in T.all(I+'BP_HideSpot')}; thr={d.get_actor_label():d for d in T.all(I+'BP_Throwable')}
    def tap(n,hold=.12): T.hold(n); yield hold; T.release(n); yield .25
    def foc(): f=g(ic,'Focus'); return f.get_actor_label() if g(ic,'HasFocus') and f else None
    tc.call_method('RefuelTorch',(1.0,))
    T.tp(-1440,-190,180); yield .6; T.log('goose focus=%s'%foc()); T.shot('p4_glint'); yield .5; yield from tap('IA_Interact'); T.log('carried=%s'%g(ic,'CarriedItems'))
    T.tp(-1300,-190,180); yield .4; T.log('after pickup focus=%s'%foc())
    d=doors['Door_Kitchen']; T.tp(-880,20,180); yield .5; T.log('door focus=%s open=%s'%(foc(),g(d,'IsOpen'))); T.shot('p4_door'); yield .4; yield from tap('IA_Interact'); yield 1; T.log('opened=%s yaw=%.0f'%(g(d,'IsOpen'),g(d,'CurYaw')))
    T.shot('p4_door_open'); yield .4
    T.hold('IA_Move',(0,1,0)); yield 3; T.held.clear(); T.log('walked through to x=%.0f'%h.get_actor_location().x)
    T.tp(-880,20,180); yield .4; yield from tap('IA_Interact'); yield 1; T.log('closed=%s yaw=%.0f'%(not g(d,'IsOpen'),g(d,'CurYaw'))); T.hold('IA_Move',(0,1,0)); yield 2; T.held.clear(); T.log('blocked at x=%.0f'%h.get_actor_location().x)
    d=doors['Door_Chapel']; T.tp(880,20,0); yield .5; yield from tap('IA_Interact'); yield .6; T.log('locked door focus=%s open=%s'%(foc(),g(d,'IsOpen')))
    for n,(x,y,yaw) in {'Hide_Cupboard_Courtyard':(-780,-330,180),'Hide_Tapestry_Courtyard':(850,-330,0),'Hide_Table_Courtyard':(-200,500,90),'Hide_Cart_Courtyard':(-420,530,160),'Hide_Table_Kitchen':(-1430,120,180),'Hide_Cupboard_Kitchen':(-1250,400,90)}.items():
        T.tp(x,y,yaw); yield .6; f=foc(); yield from tap('IA_Interact'); yield 1
        v=tc.call_method('GetTorchVisibility'); T.shot('p4_'+n); yield .5; was=g(ic,'Hiding'); vt=T.pc().get_view_target().get_actor_label(); hid=g(h,'IsHidden'); yield from tap('IA_Interact'); yield .9
        p=h.get_actor_location(); T.log('%s focus=%s hid=%s/%s view=%s vis=%.2f -> out=%s at(%.0f,%.0f) vis=%.2f view=%s'%(n,f,was,hid,vt,v,not g(ic,'Hiding'),p.x,p.y,tc.call_method('GetTorchVisibility'),T.pc().get_view_target().get_class().get_name()))
        T.hold('IA_Move',(0,-1,0)); yield .5; T.held.clear(); q=h.get_actor_location(); T.log('   can move: %.0f cm'%(q-p).length())
pt.start(scenario)
