# Phase 7 in order: material, audio Blueprints, level.
for n in ('p7_mat','p7_audio','p7_level'): exec(compile(open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/%s.py'%n,encoding='utf8').read(),n,'exec'),globals())
