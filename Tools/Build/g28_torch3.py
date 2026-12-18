# Three-state torch (user, 2026-12-18). The torch already had a state machine in BPC_TorchController (E_TorchState: NewEnumerator0 Normal,
# 1 Raised, 2 Lowered, 3 Out) with fuel, light/flame blending and the zombie sight hook. Mapping: Default = Normal, Raised = Raised,
# Snuffed = Lowered (the cupped glow, C), Out stays the no-flame state (burnt out, put out with hold F, hiding). Nothing is renamed.
# ALL TUNING lives in BPC_TorchController's class defaults (see TUNE below); zombies read their torch multipliers from it.
# ARGS (default all): vars  - tuning variables + OnTorchStateChanged(NewState, OldState) dispatcher
#                     torch - state watcher (broadcasts), sky check (roof trace, 4 Hz), lightning boost while Snuffed, Snuffed outdoor glow,
#                             heavy-rain drop of Raised, rain-aware StartRaise
#                     zombie- BP_ShamblerController: SightRange = default range x torch SightMult; lose-target time x torch LoseMult
#                     abp   - ABP_Hero: two Layered Blend per Bone layers (Raise from CC_Base_L_Clavicle, Snuff from CC_Base_Spine01) fed by
#                             Sequence Evaluators (placeholder A_Hero_Idle), weights = state alphas blended over TorchBlendTime (0.2 s),
#                             held at 0 until RaisePoseReady / SnuffPoseReady are ticked
# Tests (PIE): t_torch3 (states, broadcast, ABP alphas, zombie sight/lose time, lightning, rain), t_torchlook [int rad flame] (photo steps).
#                     probe - read-only: prints node ids for the weather binding
DO = set(ARGS) or {'vars', 'torch', 'zombie', 'abp'}
TC = G + '/Player/Torch/BPC_TorchController'; UDW = '/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather'
CTRL = G + '/AI/BP_ShamblerController'; ABP = '/Game/Characters/Hero/ABP_Hero'; HERO = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
C = lambda p: p + '.' + p.rsplit('/', 1)[1] + '_C'
EN = lambda i: '(Utilities|Enum|LiteralenumE_TorchState "NewEnumerator%d")' % i
IS = lambda i: '(Utilities|Enum|Equal(Enum) $TorchState %s)' % EN(i)
TUNE = '''
LoweredIntensityMultiplier float 0.035  # Snuffed light indoors: x TorchLight 320 lm = 11 lm (was 0.06)
LoweredRadiusMultiplier float 0.25      # Snuffed radius indoors: x TorchLight 780 cm = 195 cm (unchanged)
LoweredFlameScale float 0.12            # Snuffed flame flipbook scale (was 0.2)
SnuffedOutdoorIntensity float 3.0       # Snuffed under open sky: light x this (= 34 lm) ...
SnuffedOutdoorRadius float 2.0          # ... and radius x this (= 390 cm), so the courtyard stays readable
SightAlphaDefault float 0.6             # where the Default torch puts a zombie's sight between its SightMin and SightMax (as before)
SightMultRaised float 1.5               # zombie sight range x this while Raised
SightMultDefault float 1.0
SightMultSnuffed float 0.5
SightMultOut float 0.25                 # no flame: 0.25 x default = the zombies' SightMin (150 cm), as before
LoseMultSnuffed float 0.5               # zombie lose-target time (LoseSightSeconds 4 s) x this while Snuffed or Out
FlashBoost float 6.0                    # lightning while Snuffed: light x this, fading out over FlashSeconds
FlashRadiusBoost float 2.0
FlashSeconds float 1.2
HeavyRain float 6.0                     # UDW Rain (0-10) at or above this...
RainExposureMin float 0.5               # ...with the hero under open sky drops Raised to Default (sky check: exposure 1 = nothing above within SkyCheckHeight, 0 = roofed; also drives the Snuffed outdoor glow)
SkyCheckHeight float 3000.0            # how far up to look for a roof (cm); UDW's own Test Actor for Weather Exposure misreads this greybox
RainBlocksRaise bool True
WeatherCheckEvery float 0.25
TorchBlendTime float 0.2                # ABP_Hero layer blend time (read by ABP_Hero)
'''
RUNTIME = '''
Weather %s
FlashUntil float -99.0
HaveWeather bool False
RainNow float 0.0
RainExposure float 0.0
Outdoors bool False
''' % UDW
def dispatcher(b, name, params):
    if name not in [str(n) for n in BEL.list_event_dispatchers(b)]:
        assert BEL.add_event_dispatcher(b, name), 'dispatcher ' + name
        for p in params.split():
            n, t = p.split(':'); assert BEL.add_event_dispatcher_parameter(b, name, n, ptype(t)), 'param ' + p
    BT_inv(b)
t = load(TC)
if 'vars' in DO:
    vars(t, TUNE + RUNTIME)
    ET = BEL.get_member_variable_type(t, 'TorchState')   # E_TorchState
    if 'LastState' not in [str(x) for x in BEL.list_member_variable_names(t, False)]: BEL.add_member_variable(t, 'LastState', ET)
    else: BEL.change_member_variable_type(t, 'LastState', ET)   # an earlier run made it an int
    BT_inv(t)
    if 'RainText' not in [str(x) for x in BEL.list_member_variable_names(t, False)]:
        BEL.add_member_variable(t, 'RainText', BEL.get_member_variable_type(t, 'OutText')); BEL.set_blueprint_variable_instance_editable(t, 'RainText', True); BT_inv(t)
    if 'OnTorchStateChanged' in [str(n) for n in BEL.list_event_dispatchers(t)]: BEL.remove_event_dispatcher(t, 'OnTorchStateChanged')
    BEL.add_event_dispatcher(t, 'OnTorchStateChanged'); BEL.add_event_dispatcher_parameter(t, 'OnTorchStateChanged', 'NewState', ET); BEL.add_event_dispatcher_parameter(t, 'OnTorchStateChanged', 'OldState', ET); BT_inv(t)
    BEL.compile_blueprint(t); unreal.get_default_object(t.generated_class()).set_editor_property('RainText', 'The rain beats the raised torch down.')
    defaults(t); done(t)
if 'probe' in DO:
    BT.compile_blueprint(t); BT_inv(t)
    for g in ('EventGraph', 'TorchUpdate'):
        for f in ('LightningFlashStarted', 'Lightning Flash', 'TestActorforWeatherExposure', 'OnTorchStateChanged', 'GetRain', 'CreateEvent', 'GetActorOfClass'):
            log('[%s %s] %s' % (g, f, '  ;  '.join(BT.find_node_types(BT.get_graph(t, g), f)[:10])))
def chain_end(g, event_suffix):
    """Last node of an event's exec chain (follows 'then' outputs, skipping cast-failed branches)."""
    cur = [n for n in BT.find_nodes(g) if BT._get_node_info(n).type_id.endswith(event_suffix)][0]; seen = []
    while True:
        outs = [p for p in BT._get_node_info(cur).output_pins if p.type_id == 'Exec' and 'Fail' not in p.name and p.connected_pins]
        if not outs: return cur, seen
        cur = outs[0].connected_pins[0].node; seen.append(BT._get_node_info(cur).type_id)
if 'torch' in DO:
    BEL.compile_blueprint(t); BT_inv(t)
    NOW = '(Utilities|Time|GetGameTimeinSeconds)'
    errs = funcs(t, '''
=== SightMult | | M:float
  (return (select IS1 $SightMultRaised (select IS2 $SightMultSnuffed (select IS3 $SightMultOut $SightMultDefault))))
=== LoseMult | | M:float
  (return (select (or IS2 IS3) $LoseMultSnuffed 1.0))
=== WatchState
  (if (not (Utilities|Enum|Equal(Enum) $TorchState $LastState))
    (Default|CallOnTorchStateChanged :NewState $TorchState :OldState $LastState)
    (set LastState $TorchState))
=== OnLightningFlash
  (set FlashUntil (+ NOW $FlashSeconds))
=== FlashTick
  (if IS2
    (bind k (Math|Float|Clamp(Float) :Value (/ (- $FlashUntil NOW) $FlashSeconds) :Min 0.0 :Max 1.0))
    (set TgtIntensityMult (* (* $LoweredIntensityMultiplier (select $Outdoors $SnuffedOutdoorIntensity 1.0)) (+ 1.0 (* k (- $FlashBoost 1.0)))))
    (set TgtRadiusMult (* (* $LoweredRadiusMultiplier (select $Outdoors $SnuffedOutdoorRadius 1.0)) (+ 1.0 (* k (- $FlashRadiusBoost 1.0))))))
=== SkyCheck
  (bind top (+ (Transformation|GetActorLocation :self (Components|GetOwner)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 120.0)))
  (bind (hit roof) (Collision|LineTraceByChannel :Start top :End (+ top (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z $SkyCheckHeight)) :TraceChannel "TraceTypeQuery1" :bIgnoreSelf true))
  (if roof (set RainExposure 0.0) (else (set RainExposure 1.0)))
  (set Outdoors (> $RainExposure $RainExposureMin))
=== RainForbids | | No:bool
  (if (and $RainBlocksRaise $HaveWeather)
    (set RainNow (UltraDynamicWeather|GetRainAmount·𝖴𝖣𝖶))
    (if (>= $RainNow $HeavyRain)
      (call SkyCheck)
      (return $Outdoors)
      (else (return false)))
    (else (return false)))
=== WeatherCheck
  (call SkyCheck)
  (if IS1
    (if (call RainForbids)
      (set TorchState EN0)
      (call ApplyStateTargets)
      (call Tell :T $RainText)))
=== HookWeather
  (set Weather (Actor|GetActorOfClass :ActorClass "UDWC"))
  (Utilities|IsValid $Weather
    (:"Is Valid"
      (set HaveWeather true)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WeatherCheck" :Time $WeatherCheckEvery :bLooping true)))
=== TorchUpdate
  (call BurnFuel)
  (call FlashTick)
  (call WatchState)
  (CallFunction|BlendandApply)
=== StartRaise
  (Variables|Default|SetRaiseHeld true)
  (if (call RainForbids)
    (call Tell :T $RainText)
    (else
      (if (Utilities|Enum|NotEqual(Enum) $TorchState EN3)
        (set TorchState EN1)
        (call ApplyStateTargets))))
'''.replace('NOW', NOW).replace('IS1', IS(1)).replace('IS2', IS(2)).replace('IS3', IS(3)).replace('EN0', EN(0)).replace('EN1', EN(1)).replace('EN3', EN(3)).replace('UDWC', C(UDW)))
    log('torch errors: %s' % errs)
    # HookWeather: bind UDW's "Lightning Flash Started" to OnLightningFlash, between "set HaveWeather" and the WeatherCheck timer
    g = BT.get_graph(t, 'HookWeather'); nodes = BT.find_nodes(g); inf = {n: BT._get_node_info(n) for n in nodes}
    for n in nodes:   # a Bind / Create Event pair left from an earlier run (write() keeps hand-inserted nodes)
        if inf[n].type_id.endswith(('BindEventtoLightningFlashStarted', 'CreateEvent')): BT.delete_node(n)
    nodes = BT.find_nodes(g); inf = {n: BT._get_node_info(n) for n in nodes}
    sethw = [n for n in nodes if inf[n].type_id.endswith('|SetHaveWeather')][0]; si = inf[sethw]
    out = next(p for p in si.output_pins if p.type_id == 'Exec'); nxt = out.connected_pins[0]
    bn = BT.create_node(g, 'Lightning|BindEventtoLightningFlashStarted', unreal.IntPoint(si.position.x + 300, si.position.y + 200)); bi = BT._get_node_info(bn)
    ce = BT.create_node(g, 'EventDispatchers|CreateEvent', unreal.IntPoint(si.position.x, si.position.y + 400)); ci = BT._get_node_info(ce)
    gw = BT.create_node(g, 'Variables|Default|GetWeather', unreal.IntPoint(si.position.x, si.position.y + 300)); gi = BT._get_node_info(gw)
    log('bind pins in %s' % [(p.name, p.type_id) for p in bi.input_pins])
    BT.connect_pins(out.pin_id, next(p for p in bi.input_pins if p.type_id == 'Exec').pin_id)
    BT.connect_pins(next(p for p in bi.output_pins if p.type_id == 'Exec').pin_id, nxt)
    BT.connect_pins(gi.output_pins[0].pin_id, next(p for p in bi.input_pins if p.name in ('self', 'Target')).pin_id)
    BT.connect_pins(next(p for p in ci.output_pins if p.name == 'OutputDelegate').pin_id, next(p for p in bi.input_pins if p.name in ('Delegate', 'Event')).pin_id)
    BT.set_create_event_function(ce, 'OnLightningFlash'); log('Create Event bound to %s' % BT.get_create_event_function(ce))
    # BeginPlay: call HookWeather at the end of the (cast succeeded) chain, once
    eg = BT.get_graph(t, 'EventGraph'); last, chain = chain_end(eg, 'EventBeginPlay'); log('BeginPlay chain: %s' % chain)
    if not any('HookWeather' in x for x in chain):
        li = BT._get_node_info(last); call = BT.create_node(eg, 'CallFunction|HookWeather', unreal.IntPoint(li.position.x + 400, li.position.y)); ki = BT._get_node_info(call)
        BT.connect_pins(next(p for p in li.output_pins if p.type_id == 'Exec').pin_id, next(p for p in ki.input_pins if p.type_id == 'Exec').pin_id); log('appended HookWeather after %s' % li.type_id)
    done(t)
if 'zombie' in DO:
    c = load(CTRL); BEL.compile_blueprint(c); BT_inv(c)
    errs = funcs(c, '''
=== SightRange | | R:float
  (return (* (Math|Float|Lerp :A (Class|BPZombieShambler|GetSightMin :self $Z) :B (Class|BPZombieShambler|GetSightMax :self $Z) :Alpha (* (Class|BPCTorchController|GetSightAlphaDefault :self $Torch) (Class|BPCTorchController|GetFuelScale :self $Torch))) (Class|BPCTorchController|SightMult :self $Torch)))
=== LoseSeconds | | S:float
  (return (* (Class|BPZombieShambler|GetLoseSightSeconds :self $Z) (Class|BPCTorchController|LoseMult :self $Torch)))
''')
    log('zombie errors: %s' % errs)
    # ThinkHunting (g10_zombie_ai): its LoseSightSeconds read becomes LoseSeconds (x torch LoseMult)
    g = BT.get_graph(c, 'ThinkHunting'); hit = [n for n in BT.find_nodes(g) if BT._get_node_info(n).type_id.endswith('GetLoseSightSeconds')]
    for n in hit:
        i = BT._get_node_info(n); outs = [c2 for p in i.output_pins for c2 in p.connected_pins]
        nn = BT.create_node(g, 'CallFunction|LoseSeconds', unreal.IntPoint(i.position.x, i.position.y)); ni = BT._get_node_info(nn)
        o = next(p for p in ni.output_pins if p.type_id != 'Exec')
        for dst in outs: BT.connect_pins(o.pin_id, dst)
        BT.delete_node(n); log('ThinkHunting: LoseSightSeconds -> LoseSeconds (%d links)' % len(outs))
    log('ThinkHunting uses LoseSeconds: %s' % any(BT._get_node_info(n).type_id.endswith('LoseSeconds') for n in BT.find_nodes(g)))
    done(c)
if 'abp' in DO:
    # ABP_Hero: BS_Hero_Locomotion -> [Torch Raise layer] -> [Torch Snuff layer] -> Local To Component -> Kawaii Physics x4 -> Output.
    # Each layer: Layered Blend per Bone (mesh-space rotation blend) whose blend pose is a Sequence Evaluator at time 0 (single-pose clip),
    # for now holding the placeholder A_Hero_Idle. Weights: RaiseWeight / SnuffWeight = the state alpha (0..1 over TorchBlendTime), kept at
    # 0 until RaisePoseReady / SnuffPoseReady is ticked, so nothing changes until the clips are in.
    # CLIPS PLUG IN: ABP_Hero AnimGraph -> the Sequence Evaluator under each layer -> Sequence = A_Hero_TorchRaise / A_Hero_TorchSnuff,
    # then tick RaisePoseReady / SnuffPoseReady in the ABP_Hero class defaults. (An exposed Sequence pin cannot be added from script.)
    import re
    RAISE_BONE, SNUFF_BONE = 'CC_Base_L_Clavicle', 'CC_Base_Spine01'
    PLACEHOLDER = '/Game/Characters/Hero/Animations/A_Hero_Idle.A_Hero_Idle'   # until A_Hero_TorchRaise / A_Hero_TorchSnuff arrive
    a = load(ABP); ET = BEL.get_member_variable_type(t, 'TorchState')
    have = [str(x) for x in BEL.list_member_variable_names(a, False)]
    if 'TorchState' not in have: BEL.add_member_variable(a, 'TorchState', ET)
    for n in ('RaiseClip', 'SnuffClip'):   # an earlier version used these
        if n in have and hasattr(BEL, 'remove_member_variable'): BEL.remove_member_variable(a, n)
    BT_inv(a); vars(a, 'RaiseAlpha float 0.0\nSnuffAlpha float 0.0\nRaiseWeight float 0.0\nSnuffWeight float 0.0\nTorchBlendTime float 0.2\nRaisePoseReady bool False\nSnuffPoseReady bool False'); defaults(a); BT_inv(a)
    write(a, 'EventGraph', '''(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (bind p (Animation|TryGetPawnOwner))
  (Utilities|IsValid p
    (:"Is Valid"
      (set GroundSpeed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self p)))
      (bind h (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object p)
        (:then
          (bind tc (Class|BPThirdPersonCharacter|GetTorchController :self h))
          (Utilities|IsValid tc
            (:"Is Valid"
              (set TorchState (Class|BPCTorchController|GetTorchState :self tc))
              (set TorchBlendTime (Class|BPCTorchController|GetTorchBlendTime :self tc))
          (set RaiseAlpha (Math|Interpolation|FInterptoConstant :Current $RaiseAlpha :Target (select IS1 1.0 0.0) :DeltaTime DeltaTimeX :InterpSpeed (/ 1.0 (Math|Float|Max(Float) :A $TorchBlendTime :B 0.01))))
          (set SnuffAlpha (Math|Interpolation|FInterptoConstant :Current $SnuffAlpha :Target (select IS2 1.0 0.0) :DeltaTime DeltaTimeX :InterpSpeed (/ 1.0 (Math|Float|Max(Float) :A $TorchBlendTime :B 0.01))))
          (set RaiseWeight (select $RaisePoseReady $RaiseAlpha 0.0))
          (set SnuffWeight (select $SnuffPoseReady $SnuffAlpha 0.0)))))))))'''.replace('IS1', IS(1)).replace('IS2', IS(2)))
    g = BT.get_graph(a, 'AnimGraph'); inf = lambda n: BT._get_node_info(n)
    for n in BT.find_nodes(g):   # earlier run's torch layer nodes
        cn = n.get_class().get_name(); tid = inf(n).type_id
        if cn in ('AnimGraphNode_LayeredBoneBlend', 'AnimGraphNode_SequenceEvaluator') or tid.endswith(('GetRaiseWeight', 'GetSnuffWeight', 'GetRaiseClip', 'GetSnuffClip')): BT.delete_node(n)
    nodes = BT.find_nodes(g)
    bs = [n for n in nodes if n.get_class().get_name() == 'AnimGraphNode_BlendSpacePlayer'][0]; l2c = [n for n in nodes if n.get_class().get_name() == 'AnimGraphNode_LocalToComponentSpace'][0]
    bsp = next(p for p in inf(bs).output_pins if p.name == 'Pose'); l2cin = next(p for p in inf(l2c).input_pins if p.name == 'LocalPose')
    x0, y0 = inf(bs).position.x, inf(bs).position.y
    def layer(i, bone, clipvar, wvar, label):
        lb = BT.create_node(g, 'Animation|Blends|Layeredblendperbone', unreal.IntPoint(x0 + 450 * (i + 1), y0))
        ev = BT.create_node(g, 'Animation|Sequences|SequenceEvaluator', unreal.IntPoint(x0 + 450 * i + 120, y0 + 260))
        nd = lb.get_editor_property('node'); txt = nd.export_text()
        nd.import_text(txt[:-1] + ',LayerSetup=((BranchFilters=((BoneName="%s",BlendDepth=0))))' % bone + ')') if 'LayerSetup' not in txt else None
        nd.set_editor_property('mesh_space_rotation_blend', True); lb.set_editor_property('node', nd)
        ok = bone in lb.get_editor_property('node').export_text()
        if not ok:   # LayerSetup was already in the text: replace it
            t2 = nd.export_text(); s = t2.index('LayerSetup='); depth = 0; e = s
            for k in range(s, len(t2)):
                if t2[k] == '(': depth += 1
                elif t2[k] == ')':
                    depth -= 1
                    if depth == 0: e = k + 1; break
            nd.import_text(t2[:s] + 'LayerSetup=((BranchFilters=((BoneName="%s",BlendDepth=0))))' % bone + t2[e:]); lb.set_editor_property('node', nd)
        log('%s layer branch %s: %s' % (label, bone, bone in lb.get_editor_property('node').export_text()))
        en = ev.get_editor_property('node'); et = en.export_text()
        if 'Sequence=' not in et: en.import_text(et[:-1] + ',Sequence="%s")' % PLACEHOLDER)
        else: en.import_text(re.sub(r'Sequence=[^,)]*', 'Sequence="%s"' % PLACEHOLDER, et))
        ev.set_editor_property('node', en); log('%s evaluator clip: %s' % (label, 'A_Hero_Idle' in ev.get_editor_property('node').export_text()))
        for n2, c in ((lb, '%s layer: Layered Blend per Bone from %s, weight %s (0 until %s is set)' % (label, bone, wvar, clipvar)),
                      (ev, '%s POSE: set this node\'s Sequence to the real clip, then tick %s in the class defaults' % (label, wvar.replace('Weight', 'PoseReady')))):
            for k, v in (('node_comment', c), ('comment_bubble_visible', True), ('NodeComment', c)):
                try: n2.set_editor_property(k, v)
                except Exception: pass
        return lb, ev
    lbr, evr = layer(0, RAISE_BONE, 'RaiseClip', 'RaiseWeight', 'Torch Raise')
    lbs, evs = layer(1, SNUFF_BONE, 'SnuffClip', 'SnuffWeight', 'Torch Snuff')
    log('evaluator pins after exposing Sequence: %s' % [(p.name, p.type_id) for p in inf(evr).input_pins])
    pin = lambda n, nm, out=False: next(p for p in (inf(n).output_pins if out else inf(n).input_pins) if p.name == nm)
    BT.connect_pins(bsp.pin_id, pin(lbr, 'BasePose').pin_id)
    BT.connect_pins(pin(evr, 'Pose', True).pin_id, pin(lbr, 'BlendPoses_0').pin_id)
    BT.connect_pins(pin(lbr, 'Pose', True).pin_id, pin(lbs, 'BasePose').pin_id)
    BT.connect_pins(pin(evs, 'Pose', True).pin_id, pin(lbs, 'BlendPoses_0').pin_id)
    BT.connect_pins(pin(lbs, 'Pose', True).pin_id, l2cin.pin_id)
    for lb, ev, w, cvar in ((lbr, evr, 'RaiseWeight', 'RaiseClip'), (lbs, evs, 'SnuffWeight', 'SnuffClip')):
        li = inf(lb); gw = BT.create_node(g, 'Variables|Default|Get' + w, unreal.IntPoint(li.position.x - 200, li.position.y + 160))
        BT.connect_pins(inf(gw).output_pins[0].pin_id, pin(lb, 'BlendWeights_0').pin_id)
    done(a)
    log('AnimGraph now:')
    for n in BT.find_nodes(g):
        i = inf(n); log('  %s | %s -> %s' % (n.get_class().get_name(), str(n.get_node_title()).replace('\n', ' / ')[:50], [str(c.node.get_node_title()).replace('\n', ' ')[:30] for p in i.output_pins for c in p.connected_pins]))
