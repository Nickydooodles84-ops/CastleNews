# Dev helper: an actor that renders any live widget to a texture, so tests can photograph UI without window focus.
b=bp(G+'/Dev/BP_UIPreview','/Script/Engine.Actor'); c=comp(b,unreal.WidgetComponent,'W'); setprops(c,draw_size=unreal.IntPoint(1280,720),space=unreal.WidgetSpace.WORLD,tick_when_offscreen=True,background_color=unreal.LinearColor(.02,.015,.01,1),manually_redraw=False); done(b)
