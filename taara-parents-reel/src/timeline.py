"""Edit list. All times are SOURCE seconds; keep[] is frame aligned at 30 fps."""
import json,os
FPS=30
sp=[(0.494,2.867),(3.231,4.94),(5.33,6.706),(7.043,8.413),(8.774,13.055),(13.576,16.16),(16.572,18.494),(18.911,21.311),
    (21.682,25.752),(26.269,27.993),(28.42,31.21),(31.597,35.525),(35.916,40.386),(40.818,43.988),(44.316,47.2),(47.511,47.95)]
keep=[]
for a,b in sp:
    a=round((a-0.09)*FPS)/FPS; b=round((b+0.09)*FPS)/FPS
    keep.append([a,b])
keep[-1][1]=1447/30   # let the smile breathe
def o(t):
    acc=0
    for a,b in keep:
        if t<a: return acc
        if t<=b: return acc+t-a
        acc+=b-a
    return acc
SPEECH=sum(b-a for a,b in keep); TAIL=2.3
# camera: (src start, zoom from, zoom to, style)
shots=[(0.40,1.42,1.18,'pull'),(3.14,1.38,1.33,'pull2'),(5.24,1.20,1.24,'push'),(6.95,1.38,1.34,'pull2'),(8.68,1.18,1.24,'push'),(13.49,1.40,1.33,'pull2'),(16.48,1.18,1.23,'push'),
       (21.59,1.36,1.20,'pull'),(33.92,1.18,1.22,'push'),(35.83,1.40,1.36,'pull2'),(37.80,1.20,1.26,'push'),(40.73,1.20,1.24,'push'),
       (44.23,1.40,1.34,'pull2'),(45.80,1.20,1.24,'push')]
full=[(10.95,13.49),(18.82,21.59),(22.62,28.33),(28.33,33.92)]  # full-screen motion graphics
tl=dict(fps=FPS,keep=keep,speech=SPEECH,dur=round((SPEECH+TAIL)*FPS)/FPS,
        shots=[[o(s),a,b,k] for s,a,b,k in shots], full=[[o(a),o(b)] for a,b in full]+[[SPEECH,SPEECH+TAIL]])
json.dump(tl,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'timeline.json'),'w'),indent=1)
if __name__=='__main__': print(tl['dur'],SPEECH,tl['full'],[round(x[0],2) for x in tl['shots']])
