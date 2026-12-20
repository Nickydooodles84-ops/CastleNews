# Torch out means dark (user, 2026-12-20): "when the torch is off it needs to not be illuminated", and no relighting it yourself:
# "you can only dim it or brighten it" (hold right mouse / C); a fire relights it.
#  head  M_Torch_Head's emissive was a constant, so the head glowed yellow with the torch Out. Now emissive x scalar parameter Glow,
#        and base colour fades to charcoal as Glow goes to 0 (lerp by saturate(Glow x 4), so any burning state keeps the colour).
#  ctrl  BPC_TorchController: ApplyHeadGlow (new, called from TorchUpdate) sets Glow = CurFlame x fuel scale x HeadGlowPerFlame (2) on the
#        hero's Torch mesh: Default 1, Raised 2, Snuffed about 0.24, Out 0, fading with the flame.
#        ToggleSnuff (hold F) no longer relights: Out -> "The torch is out. Relight it at a fire." Exception: hiding puts the torch out
#        through ToggleSnuff and relights it on leaving (BPC_Interaction EnterHide/ExitHide); OutByHide (the owner's IsHidden when it went
#        out) lets that one relight through. RelightAtFire (E at a fire / sconce) clears OutByHide.
#  menu  Controls page row 'Put out or light torch' -> 'Put out torch (relight at a fire)'.
# Re-run after g5_torch (ToggleSnuff, RelightAtFire), g28_torch3 torch (TorchUpdate) and g5_controls (menu text).
# ARGS: any of head ctrl menu (default all).
DO = ARGS or ['head', 'ctrl', 'menu']
T = G + '/Player/Torch/BPC_TorchController'
if 'head' in DO:
    MEL = unreal.MaterialEditingLibrary; m = load(G + '/Player/Torch/M_Torch_Head')
    if 'Glow' in [str(x) for x in MEL.get_scalar_parameter_names(m)]: log('head: Glow already there')
    else:
        em = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        bc = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
        log('head: emissive %s base %s' % (em.get_editor_property('constant'), bc.get_editor_property('constant')))
        ce = lambda c, x, y: MEL.create_material_expression(m, c, x, y)
        glow = ce(unreal.MaterialExpressionScalarParameter, -700, 300); glow.set_editor_property('parameter_name', 'Glow'); glow.set_editor_property('default_value', 1.0)
        mul = ce(unreal.MaterialExpressionMultiply, -250, 200)
        MEL.connect_material_expressions(em, '', mul, 'A'); MEL.connect_material_expressions(glow, '', mul, 'B')
        MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        x4 = ce(unreal.MaterialExpressionMultiply, -500, 450); x4.set_editor_property('const_b', 4.0); MEL.connect_material_expressions(glow, '', x4, 'A')
        sat = ce(unreal.MaterialExpressionSaturate, -350, 450); MEL.connect_material_expressions(x4, '', sat, '')
        char = ce(unreal.MaterialExpressionConstant3Vector, -500, -100); char.set_editor_property('constant', unreal.LinearColor(0.025, 0.02, 0.017, 1))
        lerp = ce(unreal.MaterialExpressionLinearInterpolate, -200, 0)
        MEL.connect_material_expressions(char, '', lerp, 'A'); MEL.connect_material_expressions(bc, '', lerp, 'B'); MEL.connect_material_expressions(sat, '', lerp, 'Alpha')
        MEL.connect_material_property(lerp, '', unreal.MaterialProperty.MP_BASE_COLOR)
        MEL.recompile_material(m); log('head: Glow added, saved %s' % EAL.save_loaded_asset(m, False))
if 'ctrl' in DO:
    ST = lambda n: '(Utilities|Enum|LiteralenumE_TorchState :Enum "NewEnumerator%d")' % n
    OUT = '(Utilities|Enum|Equal(Enum) :A $TorchState :B %s)' % ST(3)
    OWNER = '(Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))'
    t = load(T)
    vars(t, '''OutByHide bool False
HeadGlowPerFlame float 2.0
SelfRelightText string "The torch is out. Relight it at a fire."''')
    defaults(t)
    errs = funcs(t, '''=== ApplyHeadGlow
  (bind hc OWNER_
    (:then (Rendering|Material|SetScalarParameterValueonMaterials :self (Class|BPThirdPersonCharacter|GetTorch :self hc) :ParameterName "Glow" :ParameterValue (* (* $CurFlame (call GetFuelScale)) $HeadGlowPerFlame))))
=== OwnerHidden | | H:bool
  (bind hc OWNER_
    (:then (return (Class|BPThirdPersonCharacter|GetIsHidden :self hc)))
    (:CastFailed (return false)))
=== TorchUpdate
  (call BurnFuel)
  (call FlashTick)
  (call WatchState)
  (CallFunction|BlendandApply)
  (call ApplyHeadGlow)
=== ToggleSnuff
  (if OUT_
    (if $OutByHide
      (set OutByHide false)
      (if (> $Fuel 0.0)
        (set TorchState S0_)
        (call ApplyStateTargets)
        (else (call Tell :T $OutText)))
      (else (call Tell :T $SelfRelightText)))
    (else
      (set OutByHide (call OwnerHidden))
      (set TorchState S3_)
      (call ApplyStateTargets)))
=== RelightAtFire | Amount:float
  (set OutByHide false)
  (call RefuelTorch :Amount Amount)
  (if OUT_
    (set TorchState S0_)
    (if $RaiseHeld
      (set TorchState S1_)))
  (call ApplyStateTargets)
  (call Tell :T $LitText)
'''.replace('OUT_', OUT).replace('OWNER_', OWNER).replace('S0_', ST(0)).replace('S1_', ST(1)).replace('S3_', ST(3)))
    for e in errs: log('ERR ' + e)
    done(t)
    for g in ('ToggleSnuff', 'ApplyHeadGlow'): log(BT.read_graph_dsl(BT.get_graph(t, g)))
if 'menu' in DO:
    import cnui, importlib; importlib.reload(cnui)
    w = load(G + '/UI/WBP_Menu'); x = cnui.add(w, 'TextBlock', 'Ctl_09A', 'Ctl_09', text='Put out torch (relight at a fire)')
    log('menu row 9: %s' % x.get_editor_property('text')); done(w)
