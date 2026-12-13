# Torch levels, as multipliers of TorchLight (320 lm, 1300 cm). Default = the old lowered look, raised = the old default, lowered = almost out.
p=G+'/Player/Torch/BPC_TorchController'; b=load(p)
vars(b,'NormalIntensityMultiplier float 0.4\nNormalRadiusMultiplier float 0.5\nNormalFlameScale float 0.5'); defaults(b)
t=BT.read_graph_dsl(BT.get_graph(b,'ApplyStateTargets')); n=t
for k,v in (('Intensity','Intensity'),('Radius','Radius')): n=n.replace('SetTgt%sMult 1.0)'%k,'SetTgt%sMult (Variables|Default|GetNormal%sMultiplier))'%(k,v),1)
n=n.replace('SetTgtFlame 1.0)','SetTgtFlame (Variables|Default|GetNormalFlameScale))',1)
if n!=t: write(b,'ApplyStateTargets',n)
BEL.compile_blueprint(b); d=unreal.get_default_object(b.generated_class())
for k,v in dict(RaisedLightMultiplier=1.0,RaisedFlameScale=1.0,LoweredIntensityMultiplier=.06,LoweredRadiusMultiplier=.25,LoweredFlameScale=.2).items(): d.set_editor_property(k,v)
done(b); log(BT.read_graph_dsl(BT.get_graph(b,'ApplyStateTargets')))
