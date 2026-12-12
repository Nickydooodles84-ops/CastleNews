D='D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/'
for n,a in (('p6_king',[]),('p4_body',['comp']),('p6_body',[])): ARGS=a; log('--- '+n); exec(open(D+n+'.py',encoding='utf8').read())
