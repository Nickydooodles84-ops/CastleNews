# p8_level is separate because it switches level.
D='D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/'
for n in ('p8_shell','p8_menu'): log('--- '+n); exec(open(D+n+'.py',encoding='utf8').read())
