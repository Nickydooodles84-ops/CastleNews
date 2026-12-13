# Runs inside a standalone game (UnrealEditor.exe <project> -game -windowed), not the editor. Boot > settings > continue > pause > menu > quit. Logs 'BT| '.
import unreal, time, traceback
S={'t0':time.time(),'wake':0}; G='/Game/CastleNews'; UL=unreal.SystemLibrary
def log(s): print('BT| %5.1f %s'%(time.time()-S['t0'],s))
def world(): 
    ws=[w for w in unreal.ObjectIterator(unreal.World) if w.get_name() in ('L_MainMenu','L_Greybox_Slice') and unreal.GameplayStatics.get_player_controller(w,0)]; return ws[-1] if ws else None
def menu():
    ms=[m for m in unreal.WidgetLibrary.get_all_widgets_of_class(world(),unreal.load_asset(G+'/UI/WBP_Menu').generated_class(),False) if m.is_in_viewport()]; return ms[0] if ms else None
def shot(n): UL.execute_console_command(world(),'shot showui filename='+n)
def cv(n): return UL.get_console_variable_int_value(n)
def video(tag):
    u=unreal.GameUserSettings.get_game_user_settings(); gi=unreal.GameplayStatics.get_game_instance(world()); v=unreal.WidgetLayoutLibrary.get_viewport_size(world())
    log('%s: shows quality=%s window=%s res=%s | engine shadow=%d gi=%d post=%d viewport=%dx%d mode=%s'%(tag,gi.call_method('ValueOf',('quality',)),gi.call_method('ValueOf',('window',)),gi.call_method('ValueOf',('res',)),cv('sg.ShadowQuality'),cv('sg.GlobalIlluminationQuality'),cv('sg.PostProcessQuality'),v.x,v.y,u.get_fullscreen_mode()))
def run():
    while not world(): yield .5
    yield 4; log('booted into %s, menu=%s'%(world().get_name(),bool(menu()))); m=menu(); log('continue enabled=%s'%m.get_editor_property('Row_Primary').get_is_enabled()); shot('boot_menu'); yield 2
    m.call_method('Act',('settings',)); yield 1; video('start')
    for k,d in (('window',1),('res',-1),('quality',-1),('quality',-1),('quality',-1),('quality',-1)): m.call_method('Adjust',(k,d)); yield 1.5; video('%s %+d'%(k,d))
    shot('boot_settings'); yield 1.5
    for k,d in (('quality',1),('quality',1),('quality',1),('res',1)): m.call_method('Adjust',(k,d)); yield 1.5
    video('back up'); m.call_method('Act',('back',)); yield .5; m.call_method('Act',('primary',)); yield 8
    w=world(); gm=unreal.GameplayStatics.get_game_mode(w); log('continue -> %s loaded=%s task=%s'%(w.get_name(),gm.get_editor_property('Loaded'),gm.get_editor_property('TaskIndex'))); shot('boot_game'); yield 2
    h=unreal.GameplayStatics.get_player_character(w,0); ui=h.get_component_by_class(unreal.load_asset(G+'/Player/BPC_HeroUI').generated_class()); ui.call_method('OpenPause'); yield 1; log('paused=%s menu=%s'%(unreal.GameplayStatics.is_game_paused(w),bool(menu()))); shot('boot_pause'); yield 1.5
    menu().call_method('Act',('quit',)); yield 6; log('quit to %s paused=%s menu=%s'%(world().get_name(),unreal.GameplayStatics.is_game_paused(world()),bool(menu()))); log('DONE, quitting from the menu'); yield .5; menu().call_method('Act',('quit',)); yield 99
it=run()
def tick(dt):
    if time.time()<S['wake']: return
    try: S['wake']=time.time()+(next(it) or 0)
    except Exception:
        unreal.unregister_slate_post_tick_callback(S['h'])
        for l in traceback.format_exc().split('\n')[-6:]: log('ERR '+l)
        log('DONE error')
S['h']=unreal.register_slate_post_tick_callback(tick); log('BEGIN')
