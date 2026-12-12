src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p3_zombie.py',encoding='utf8').read(); z=load(G+'/AI/BP_Zombie_Shambler')
vars(z,'HitsLanded int 0'); defaults(z); log(funcs(z,'=== AttackHit'+src.split('=== AttackHit')[1].split('=== AttackEnd')[0])); done(z)
