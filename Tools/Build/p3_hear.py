src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p3_zombie.py',encoding='utf8').read()
c=load(G+'/AI/BP_ShamblerController')
blk='=== OnSensed'+src.split('=== OnSensed')[1].split('=== ResetBrain')[0]
blk='=== Now'+src.split('=== Now')[1].split('=== EventGraph')[0]; log(funcs(c,blk)); done(c); z=load(G+'/AI/BP_Zombie_Shambler')
m=load(G+'/Player/BPC_HeroMovement'); s1=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p1_player.py',encoding='utf8').read()
log(funcs(m,'=== EmitNoise'+s1.split('=== EmitNoise')[1].split('=== StepLoudness')[0])); done(m)
