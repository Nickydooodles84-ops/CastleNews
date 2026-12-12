# ---------------- a zombie that hears you breathing right next to your hiding spot drags you out
c=load(G+'/AI/BP_ShamblerController'); vars(c,'BreathHeardAt float -99.0\nFoundHidden bool False'); defaults(c); src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p3_zombie.py',encoding='utf8').read()
blk='=== HearNoise'+src.split('=== HearNoise')[1].split('=== OnSensed')[0]; log(funcs(c,blk)); done(c)
