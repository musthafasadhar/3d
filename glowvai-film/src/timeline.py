# script.json + voice lengths -> timeline.js. Uses audio/vo/<id>.wav when it exists, else estimates the reading time.
import json,os,re
D=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(D+'/script.json')); t=.25; o={}; real=0
import soundfile as sf
sg=D+'/../audio/vo/segments.json'; SG=json.load(open(sg)) if os.path.exists(sg) else {}
for i,tx,gap in L:
    p=f'{D}/../audio/vo/{i}.wav'
    if os.path.exists(p): d=sf.info(p).duration; real+=1
    else: d=len(tx)/15.5+.12*len(re.findall('[.,?]',tx))
    ws=tx.split(); w=[len(x)+(5 if x[-1] in '.?' else 3 if x[-1]==',' else 0) for x in ws]; tot=sum(w)-(5 if ws[-1][-1] in '.?' else 0); a=0; W=[]
    for x in w: W.append(round(t+d*min(1,a/tot),3)); a+=x
    if i in SG and sum(q[2] for q in SG[i])==len(ws): # exact sentence times from voice.py
        W=[]; n=0
        for x0,x1,c in SG[i]:
            z=[len(x) for x in ws[n:n+c]]; k=0; n+=c
            for x in z: W.append(round(t+x0+(x1-x0)*k/sum(z),3)); k+=x
    elif real: print('no sentence times for',i)
    o[i]=dict(a=round(t,3),b=round(t+d,3),w=W,t=ws); t+=d+gap
json.dump(dict(dur=round(t,2),lines=o),open(D+'/timeline.json','w'),ensure_ascii=False); open(D+'/timeline.js','w').write('const TL='+json.dumps(dict(dur=round(t,2),lines=o),ensure_ascii=False)+';\n')
print('dur',round(t,2),'real voices',real,{k:v['a'] for k,v in o.items()})
