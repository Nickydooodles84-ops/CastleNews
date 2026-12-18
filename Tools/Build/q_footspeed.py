# Read-only: the ground speed an in-place walk/run clip was made for. Samples both foot bones in component space every frame; while a foot
# is planted (within 3 cm of its lowest height) it slides backwards at the speed the character must move for it to stay put.
# ARGS: [clip names] [contact=cm]  (default A_Zombie_Walk1 A_Zombie_Walk2, contact 3)
import math
AD = '/Game/Characters/Zombie/Animations/'; CT = float(([x[8:] for x in ARGS if x.startswith('contact=')] or ['3'])[0])
clips = [x for x in ARGS if '=' not in x] or ['A_Zombie_Walk1', 'A_Zombie_Walk2']
APE = unreal.AnimPoseExtensions; opt = unreal.AnimPoseEvaluationOptions()
for c in clips:
    a = load(AD + c); n = unreal.AnimationLibrary.get_num_frames(a); L = a.get_play_length(); dt = L / n
    bones = [str(b) for b in APE.get_bone_names(APE.get_anim_pose_at_time(a, 0.0, opt))]
    feet = [b for b in bones if 'foot' in b.lower() and 'twist' not in b.lower()][:2] or [b for b in bones if 'ankle' in b.lower()][:2]
    res = []
    for f in feet:
        p = [APE.get_bone_pose(APE.get_anim_pose_at_time(a, i * dt, opt), f, unreal.AnimPoseSpaces.WORLD).translation for i in range(n + 1)]
        zmin = min(q.z for q in p); sp = []
        for i in range(n):
            if p[i].z < zmin + CT and p[i + 1].z < zmin + CT:
                sp.append(math.hypot(p[i + 1].x - p[i].x, p[i + 1].y - p[i].y) / dt)
        sp.sort(); med = sp[len(sp) // 2] if sp else 0
        res.append('%s planted %d/%d frames, slide median %.1f cm/s (%.1f-%.1f)' % (f, len(sp), n, med, sp[len(sp) // 5] if sp else 0, sp[len(sp) * 4 // 5] if sp else 0))
        dx = p[n] - p[0]; res.append('  loop seam gap %.1f cm' % dx.length())
    log('%s %.2f s, feet %s' % (c, L, feet)); [log('  ' + r) for r in res]
