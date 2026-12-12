# plan.py <decisions|assets|art|issues> : append stdin lines to that section of BUILD_PLAN.md
import sys
p='D:/UnrealProjects/CastleNews/CastleNews/Docs/BUILD_PLAN.md'; H={'decisions':'## Decisions','assets':'## Asset names','art':'## Art/Audio needed','issues':'## Known issues'}
s=open(p,encoding='utf8').read(); cur=None; add={}
for l in sys.stdin.read().splitlines():
    if l.strip('@') in H and l.startswith('@'): cur=l[1:]; add[cur]=[]
    elif l.strip(): add[cur].append(l)
for k,v in add.items():
    i=s.index(H[k]); j=s.find('\n## ',i+5); j=len(s) if j<0 else j; s=s[:j].rstrip()+'\n'+'\n'.join(v)+'\n'+s[j:]
open(p,'w',encoding='utf8',newline='\n').write(s)
