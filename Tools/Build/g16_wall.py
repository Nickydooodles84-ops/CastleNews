# Puts a saved copy of a kit mesh asset back in place and reloads it in the editor (used 17 Dec to undo an accidental reshape of SM_Wall_4m
# in the Blender export: the committed version was taken from git LFS). ARGS: <copy.uasset> [mesh name, default SM_Wall_4m]
import shutil
src=ARGS[0]; n=ARGS[1] if len(ARGS)>1 else 'SM_Wall_4m'; pkg=G+'/Greybox/Kit/'+n
dst=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())+pkg[len('/Game/'):]+'.uasset'
a=load(pkg); b=a.get_bounding_box(); log('before %s..%s tris %d'%([round(v,1) for v in b.min.to_tuple()],[round(v,1) for v in b.max.to_tuple()],a.get_num_triangles(0))); a=None
shutil.copyfile(src,dst); log('copied over %s'%dst)
unreal.EditorLoadingAndSavingUtils.reload_packages([unreal.find_package(pkg) if hasattr(unreal,'find_package') else load(pkg).get_outermost()])
a=load(pkg); b=a.get_bounding_box(); bs=a.get_editor_property('body_setup')
log('after %s..%s tris %d flag %s boxes %d'%([round(v,1) for v in b.min.to_tuple()],[round(v,1) for v in b.max.to_tuple()],a.get_num_triangles(0),bs.get_editor_property('collision_trace_flag'),unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_simple_collision_count(a)))
