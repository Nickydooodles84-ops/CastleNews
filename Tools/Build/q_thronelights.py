# Read-only: every light component in and around the throne room (z 800 floor, north of the gallery), the PlayerStart, the hero torch
# default, and each light's estimated illuminance at the spawn point (inverse square with Unreal's radius falloff, no shadows or bounce).
import math
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ps = [a for a in EA.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
for p in ps: log('PlayerStart %s at %s yaw %d' % (p.get_actor_label(), [round(v) for v in p.get_actor_location().to_tuple()], p.get_actor_rotation().yaw))
S = ps[0].get_actor_location() + unreal.Vector(0, 0, 60) if ps else unreal.Vector(-300, -1200, 860)   # chest height at the spawn
def cd(c):   # candelas from the component's units
    u = str(c.get_editor_property('intensity_units')).split('.')[-1].split(':')[0] if hasattr(c, 'intensity_units') else 'CANDELAS'
    i = c.intensity
    if 'LUMENS' in u: return i / (4 * math.pi) if not isinstance(c, unreal.SpotLightComponent) else i / (2 * math.pi * (1 - math.cos(math.radians(c.outer_cone_angle))))
    if 'UNITLESS' in u: return i / 625.0   # Unreal: unitless / 625 = candelas for point lights (roughly)
    return i
rows = []
for a in EA.get_all_level_actors():
    for c in a.get_components_by_class(unreal.LocalLightComponent):
        l = c.get_world_location()
        if not (-900 < l.x < 900 and -2700 < l.y < -950 and 600 < l.z < 2600): continue
        d = max((l - S).length(), 30.0) / 100.0; r = c.attenuation_radius / 100.0
        fall = max(0.0, 1 - (d / r) ** 4) ** 2 if r > 0 else 0.0
        e = cd(c) / (d * d) * fall
        u = str(c.get_editor_property('intensity_units')).split('.')[-1].split(':')[0]
        rows.append((e, '%s.%s [%s] at %s: %.1f %s, r %d cm, %.1f m from spawn, visible %s affects %s, shadows %s -> ~%.2f lux at spawn' % (
            a.get_actor_label(), c.get_name(), a.get_class().get_name(), [round(v) for v in l.to_tuple()], c.intensity, u, c.attenuation_radius, d,
            c.get_editor_property('visible'), c.get_editor_property('affects_world'), c.get_editor_property('cast_shadows'), e)))
for e, s in sorted(rows, reverse=True): log(s)
h = unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter').generated_class(); t = None
for c in unreal.SubobjectDataSubsystem and []: pass
log('sconce actors anywhere: %s' % sorted(a.get_actor_label() for a in EA.get_all_level_actors() if a.get_class().get_name().startswith('BP_Sconce')))
