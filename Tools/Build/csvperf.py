# Run with any Python: csvperf.py <CastleNews.log> <csv>. Averages the SEG windows of the last t_perf run.
import sys,csv,re,statistics as st
log=open(sys.argv[1],encoding='utf8',errors='replace').read().split('| ')[0:]; t=open(sys.argv[1],encoding='utf8',errors='replace').read(); t=t[t.rindex('BEGIN'):]
segs=re.findall(r'SEG (\w+) (\w+) (\d+) (\d+)',t); end=int(re.search(r'END FRAME (\d+)',t).group(1))
rows=list(csv.reader(open(sys.argv[2],encoding='utf8',errors='replace'))); hd=[i for i,r in enumerate(rows) if r and r[0]=='EVENTS'][-1]; H=rows[hd]
data=[r for r in rows[:hd] if len(r)>5 and r[0]!='EVENTS']; print(len(data),'frames',len(H),'cols')
want=['FrameTime','GameThreadTime','RenderThreadTime','RHIThreadTime','GPUTime','GPU/Total','GPU/ShadowDepths','GPU/Shadows','GPU/VirtualShadowMaps','GPU/VolumetricFog','GPU/LumenSceneLighting','GPU/LumenReflections','GPU/Translucency','GPU/Lights']
idx={w:H.index(w) for w in want if w in H}
if len(sys.argv)>3: print([h for h in H if re.search(sys.argv[3],h,re.I)][:120]); sys.exit()
def avg(a,b,c):
    v=[]
    for r in data[len(data)-(end-a)-2:len(data)-(end-b)-2]:
        try: v.append(float(r[c]))
        except Exception: pass
    return st.mean(v) if v else float('nan')
print('%-10s %-9s'%('room','mode'),' '.join('%12s'%w[-12:] for w in idx))
for n,m,a,b in segs: print('%-10s %-9s'%(n,m),' '.join('%12.2f'%avg(int(a),int(b),c) for c in idx.values()))
