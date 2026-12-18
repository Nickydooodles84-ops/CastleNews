# Player health in points (user, 2026-12-18), built onto the Phase 5 system (p5_core: BPC_HeroHealth, hits, wound, death, checkpoint respawn).
# User's choices: max 100, a zombie bite does 20 (5 bites to die), wound effects (limp, vignette, breathing) at 40 or below, checkpoints heal
# to full, no 45 s self-heal. Stages (ARGS, default all): disp, logic, ui, keys.
DO = set(ARGS) or {'disp', 'logic', 'ui', 'keys'}
import cnui
HH = G + '/Player/BPC_HeroHealth'; HERO = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; WB = G + '/UI/WBP_HealthBar'
hh = load(HH); errs = []
def dispatcher(b, name, params):
    if name not in [str(n) for n in BEL.list_event_dispatchers(b)]:
        assert BEL.add_event_dispatcher(b, name), 'dispatcher ' + name
        for p in params.split():
            n, t = p.split(':'); assert BEL.add_event_dispatcher_parameter(b, name, n, ptype(t)), 'param ' + p
    BT_inv(b)
if 'disp' in DO:
    vars(hh, '''
MaxHealth float 100.0
Health float 100.0
WoundAt float 40.0          # wound effects (limp, vignette, breathing) at or below this
Wounded bool False
Invincible bool False       # tests and the debug keys: hits still register, health never drops below 1
''')
    dispatcher(hh, 'OnHealthChanged', 'NewHealth:float MaxHealth:float'); dispatcher(hh, 'OnDied', '')
    defaults(hh); done(hh)
    w = cnui.wbp(WB); BT.compile_blueprint(w)
    for g, b in (('EventGraph', w), ('TakeHit', hh)):
        for f in ('OnHealthChanged', 'OnDied', 'CreateEvent', 'Create Event', 'Delegate'):
            log('[%s %s] %s' % (b.get_name(), f, '  ;  '.join(BT.find_node_types(BT.get_graph(b, g), f)[:12])))
PC = '(Game|GetPlayerController :PlayerIndex 0)'; HM = '(Class|BPThirdPersonCharacter|GetHeroMovement :self $Hero)'
DOWN = '(Class|BPThirdPersonCharacter|GetIsDown :self $Hero)'; HID = '(Class|BPThirdPersonCharacter|GetIsHidden :self $Hero)'
SFX = lambda n: G + '/Audio/SFX_PH_%s.SFX_PH_%s' % (n, n)
if 'logic' in DO:
    vars(hh, 'BiteDamage float 20.0      # TakeHit (old callers) and the F7 debug key\nDebugHeal float 20.0'); defaults(hh)
    # Die, EdgeTick, FadeEdges, LimpTick, Respawn, NewGame, FlagFresh stay as p5_core made them, except Die now also calls OnDied.
    # Recover (checkpoints call it) heals to full. Wound no longer starts the 45 s self-heal (RecoverSeconds is unused now).
    errs += funcs(hh, '''
=== Broadcast
  (Default|CallOnHealthChanged :NewHealth $Health :MaxHealth $MaxHealth)
=== Wound
  (set Wounded true)
  (call FadeEdges :Goal 1.0)
  (Audio|Components|Audio|Play :self (Class|BPThirdPersonCharacter|GetHurtBreath :self $Hero))
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "LimpTick" :Time $LimpBeat :bLooping true)
=== Unwound
  (set Wounded false)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "LimpTick")
  (Class|BPCHeroMovement|SetSpeedMult :self HM_ :NewMult 1.0)
  (Audio|Components|Audio|Stop :self (Class|BPThirdPersonCharacter|GetHurtBreath :self $Hero))
  (call FadeEdges :Goal 0.0)
=== DamageHero | Amount:float
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (and (> (- now $LastHit) $InvulnSeconds) (not (or DOWN_ HID_)))
    (set LastHit now)
    (set Hits (+ $Hits 1))
    (set Health (Math|Float|Max(Float) :A (select $Invincible 1.0 0.0) :B (- $Health Amount)))
    (Audio|PlaySound2D :Sound "HURT_")
    (call Broadcast)
    (if (<= $Health 0.0)
      (call Die)
      (else
        (if (and (<= $Health $WoundAt) (not $Wounded))
          (call Wound))))))
=== HealHero | Amount:float
  (if (not DOWN_)
    (set Health (Math|Float|Clamp(Float) :Value (+ $Health Amount) :Min 0.0 :Max $MaxHealth))
    (call Broadcast)
    (if (and $Wounded (> $Health $WoundAt))
      (call Unwound)))
=== TakeHit
  (call DamageHero :Amount $BiteDamage)
=== Recover
  (set Hits 0)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Recover")
  (call HealHero :Amount $MaxHealth)
=== DebugHurt
  (set LastHit -99.0)
  (call DamageHero :Amount $BiteDamage)
=== DebugHealKey
  (call HealHero :Amount $DebugHeal)
'''.replace('HM_', HM).replace('DOWN_', DOWN).replace('HID_', HID).replace('HURT_', SFX('Hurt')))
    # Die: as p5_core, plus OnDied first
    src = open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p5_core.py', encoding='utf8').read()
    die = '=== Die' + src.split('=== Die')[1].split('=== TakeHit')[0]
    die = die.replace('  (set Deaths (+ $Deaths 1))', '  (Default|CallOnDied)\n  (set Deaths (+ $Deaths 1))', 1).replace('PC_', PC).replace('%s', SFX('Death_Sting'), 1)
    assert 'CallOnDied' in die and '%s' not in die, 'Die rewrite'
    errs += funcs(hh, die); BEL.compile_blueprint(hh)
    for k, v in (('MaxHealth', 100.0), ('Health', 100.0), ('WoundAt', 40.0), ('BiteDamage', 20.0), ('DebugHeal', 20.0)): unreal.get_default_object(hh.generated_class()).set_editor_property(k, v)
    done(hh)
    # hero: pass the real damage amount (the zombie's AttackDamage) instead of counting a hit
    h = load(HERO)
    try: write(h, 'EventGraph', '(event Game|Damage|EventAnyDamage (Damage DamageType InstigatedBy DamageCauser)\n (Class|BPCHeroHealth|DamageHero :self $Health :Amount Damage))')
    except Exception as e: errs.append(str(e))
    done(h)
    z = load(G + '/AI/BP_Zombie_Shambler'); zd = unreal.get_default_object(z.generated_class()); log('zombie AttackDamage %.1f -> 20' % zd.get_editor_property('AttackDamage'))
    zd.set_editor_property('AttackDamage', 20.0); done(z)
if 'ui' in DO:
    LC = unreal.LinearColor; SC = lambda r, g, b, a=1: unreal.SlateColor(LC(r, g, b, a))
    def canvas(x, anc, off, al=(0, 0)):
        s = x.get_editor_property('slot'); a = unreal.Anchors(); a.set_editor_property('minimum', unreal.Vector2D(anc[0], anc[1])); a.set_editor_property('maximum', unreal.Vector2D(anc[2], anc[3]))
        s.set_anchors(a); s.set_offsets(unreal.Margin(*off)); s.set_alignment(unreal.Vector2D(*al))
    w = cnui.wbp(WB); cnui.add(w, 'CanvasPanel', 'Root')
    # placeholder medieval look: an iron-and-brass frame, a near-black inner well, a blood-red fill. Bottom-left above the torch gauge, 300 x 30.
    f = cnui.add(w, 'Border', 'Frame', 'Root', brush_color=LC(.30, .22, .10, 1), padding=unreal.Margin(3, 3, 3, 3)); canvas(f, (0, 1, 0, 1), (48, -256, 300, 30), (0, 1))   # above the torch gauge (WBP_Prompts, x 48, 48-236 up)
    i = cnui.add(w, 'Border', 'Well', 'Frame', brush_color=LC(.035, .025, .02, .96), padding=unreal.Margin(3, 3, 3, 3))
    b = cnui.add(w, 'ProgressBar', 'HealthFill', 'Well', var=True, percent=1.0, fill_color_and_opacity=LC(.60, .05, .035, 1))
    st = b.get_editor_property('widget_style'); bg = st.get_editor_property('background_image'); bg.set_editor_property('tint_color', SC(.16, .025, .02)); st.set_editor_property('background_image', bg); b.set_editor_property('widget_style', st)
    # Attach first loses any Bind / Create Event nodes from an earlier run, so the compiles below succeed
    if 'Attach' in [str(x.get_name()) for x in BT.list_graphs(w)]:
        g = BT.get_graph(w, 'Attach')
        for n in BT.find_nodes(g):
            if BT._get_node_info(n).type_id in ('Default|BindEventtoOnHealthChanged', 'EventDispatchers|CreateEvent'): BT.delete_node(n)
    BT.compile_blueprint(w); BT_inv(w)
    errs += funcs(w, '''
=== SetHealth | NewHealth:float MaxHealth:float
  (Class|ProgressBar|SetPercent :self (Variables|WBP_HealthBar|GetHealthFill) :Percent (/ NewHealth (Math|Float|Max(Float) :A MaxHealth :B 1.0)))
=== Attach | HH:%s
  (call SetHealth :NewHealth (Class|BPCHeroHealth|GetHealth :self HH) :MaxHealth (Class|BPCHeroHealth|GetMaxHealth :self HH))
''' % HH)
    # the DSL cannot make a Create Event node, and a Bind node without one does not compile: add both by hand at the start of Attach
    #   entry -> Bind Event to OnHealthChanged (Target = HH, Event = Create Event(SetHealth)) -> the SetHealth call the DSL wrote
    g = BT.get_graph(w, 'Attach'); nodes = BT.find_nodes(g); info = {n: BT._get_node_info(n) for n in nodes}
    entry = [n for n in nodes if any(p.name == 'HH' for p in info[n].output_pins) and not any(p.type_id == 'Exec' for p in info[n].input_pins)][0]; ei = info[entry]
    then = next(p for p in ei.output_pins if p.type_id == 'Exec'); first = then.connected_pins[0]
    bn = BT.create_node(g, 'Default|BindEventtoOnHealthChanged', unreal.IntPoint(ei.position.x + 260, ei.position.y + 260)); bi = BT._get_node_info(bn)
    ce = BT.create_node(g, 'EventDispatchers|CreateEvent', unreal.IntPoint(ei.position.x, ei.position.y + 420)); ci = BT._get_node_info(ce)
    log('bind pins in %s out %s' % ([(p.name, p.type_id) for p in bi.input_pins], [(p.name, p.type_id) for p in bi.output_pins]))
    BT.connect_pins(then.pin_id, next(p for p in bi.input_pins if p.type_id == 'Exec').pin_id)
    BT.connect_pins(next(p for p in bi.output_pins if p.type_id == 'Exec').pin_id, first)
    BT.connect_pins(next(p for p in ei.output_pins if p.name == 'HH').pin_id, next(p for p in bi.input_pins if p.name in ('self', 'Target')).pin_id)
    BT.connect_pins(next(p for p in ci.output_pins if p.name == 'OutputDelegate').pin_id, next(p for p in bi.input_pins if p.name in ('Delegate', 'Event')).pin_id)
    BT.set_create_event_function(ce, 'SetHealth'); log('Create Event bound to %s' % BT.get_create_event_function(ce))
    BT.compile_blueprint(w); EAL.save_loaded_asset(w, False); log('WBP_HealthBar status %s' % w.get_editor_property('status'))
    # HUD: BPC_HeroUI makes the bar and attaches it to the hero's Health; its BeginPlay chain gains one call at the end
    u = load(G + '/Player/BPC_HeroUI'); vars(u, 'HealthW %s' % WB); defaults(u); BEL.compile_blueprint(u); BT_inv(u)
    errs += funcs(u, '''
=== MakeHealthBar
  (bind a (Utilities|Casting|CastToWBP_HealthBar :Object (UserInterface|CreateWidget :Class "%s" :OwningPlayer %s))
    (:then
      (set HealthW a)
      (UserInterface|Viewport|AddtoViewport :self a :ZOrder 3)
      (Widget|SetVisibility :self a :InVisibility "HitTestInvisible")
      (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
        (:then (Class|WBPHealthBar|Attach :self a :HH (Class|BPThirdPersonCharacter|GetHealth :self ch))))))
''' % (WB + '.WBP_HealthBar_C', PC))
    eg = BT.get_graph(u, 'EventGraph'); ev = [n for n in BT.find_nodes(eg) if BT._get_node_info(n).type_id.endswith('EventBeginPlay')][0]; cur = ev; chain = []
    while True:
        nxt = [c.node for p in BT._get_node_info(cur).output_pins if p.type_id == 'Exec' for c in p.connected_pins]
        if not nxt: break
        cur = nxt[0]; chain.append(BT._get_node_info(cur).type_id)
    log('HeroUI BeginPlay chain: %s' % chain)
    if not any('MakeHealthBar' in t for t in chain):
        ci = BT._get_node_info(cur); call = BT.create_node(eg, 'CallFunction|MakeHealthBar', unreal.IntPoint(ci.position.x + 400, ci.position.y)); ki = BT._get_node_info(call)
        out = next(p for p in ci.output_pins if p.type_id == 'Exec'); BT.connect_pins(out.pin_id, next(p for p in ki.input_pins if p.type_id == 'Exec').pin_id); log('appended MakeHealthBar after %s' % ci.type_id)
    done(u)
if 'keys' in DO:
    h = load(HERO)
    for a in ('IA_DebugHurt', 'IA_DebugHeal'): ia(a, 'press')
    mapkeys(add=[('IA_DebugHurt', 'F7'), ('IA_DebugHeal', 'F8')])
    bind_input(h, 'IA_DebugHurt', 'Health', 'BPCHeroHealth', {'Started': 'DebugHurt'}); bind_input(h, 'IA_DebugHeal', 'Health', 'BPCHeroHealth', {'Started': 'DebugHealKey'})
    done(h)
for e in errs: log('ERR ' + e)
