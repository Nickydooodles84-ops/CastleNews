# Read-only: where the editor toolset's Blueprint DSL and BlueprintTools live on disk. ARGS: none.
import inspect
from editor_toolset.toolsets import blueprint_dsl
log(inspect.getsourcefile(blueprint_dsl)); log(inspect.getsourcefile(BT))
