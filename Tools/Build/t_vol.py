# Records the game's output with the settings menu's volumes at 100% and at 0% and prints the loudness of each.
import pt, importlib, wave, array, os; importlib.reload(pt)
def scenario(T):
    T.real=True; yield 0; ms=unreal.load_object(None,'/Script/UnrealEd.Default__LevelEditorMiscSettings'); old=ms.get_editor_property('bAllowBackgroundAudio'); T.log('background audio was %s'%old); ms.set_editor_property('bAllowBackgroundAudio',True); yield 2; gi=unreal.GameplayStatics.get_game_instance(T.world()); D='D:/UnrealProjects/CastleNews/CastleNews/Saved/VolTest/'; keep={k:gi.get_editor_property(k) for k in ('VolMaster','VolAmb','VolFx','VolVoice')}
    for tag,v in (('v100',(10,10,10,10)),('v10',(1,10,10,10)),('v0',(0,10,10,10)),('v100again',(10,10,10,10)),('amb10fx0',(10,1,0,10)),('v100last',(10,10,10,10))):
        for k,x in zip(keep,v): gi.set_editor_property(k,x)
        gi.call_method('ApplyAll'); yield 1.5
        unreal.AudioMixerLibrary.start_recording_output(T.world(),3.0); yield 3; unreal.AudioMixerLibrary.stop_recording_output(T.world(),unreal.AudioRecordingExportType.WAV_FILE,tag,D); yield 4
        try:
            au=[c for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(),unreal.Actor) for c in a.get_components_by_class(unreal.AudioComponent) if c.is_playing()]; T.log('  playing: %s'%[c.get_name() for c in au])
            w=wave.open(D+tag+'.wav'); a=array.array('h',w.readframes(w.getnframes())); T.log('%s rms=%.1f of 32768 (%d samples)'%(tag,(sum(x*x for x in a[::7])/max(1,len(a[::7])))**.5,len(a)))
        except Exception as e: T.log('%s %s'%(tag,e))
    for k,x in keep.items(): gi.set_editor_property(k,x)
    gi.call_method('ApplyAll'); ms.set_editor_property('bAllowBackgroundAudio',old); T.log('restored')
pt.start(scenario)
