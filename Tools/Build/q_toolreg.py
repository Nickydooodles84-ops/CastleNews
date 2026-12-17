# Query: how editor Python can execute registered toolset tools (for scripting Niagara edits).
import editor_toolset, os; log('editor_toolset at %s' % os.path.dirname(editor_toolset.__file__))
log([x for x in dir(unreal) if 'Toolset' in x or 'ToolRegistry' in x][:60])
