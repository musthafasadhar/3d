const EDL=[[0.36,2.76],[3.02,6.90],[7.14,8.27],[8.59,11.02],[11.37,14.18],[14.46,17.60],[17.88,18.82],[19.12,22.95],[23.10,24.85],[25.13,30.32],[30.65,35.79],[36.06,38.39],[38.70,45.64],[45.89,50.25]];
const FPS=30, ENDCARD=1.9;
// snap every segment to whole frames so picture and voice can never drift
const SEG=[];{let o=0;for(const [a,b] of EDL){const n=Math.round((b-a)*FPS);SEG.push({a,n,o});o+=n;}}
const VOICE_END=SEG[SEG.length-1].o+SEG[SEG.length-1].n, TOTALF=VOICE_END+Math.round(ENDCARD*FPS), DUR=TOTALF/FPS;
function T(s){for(const g of SEG){const e=g.a+g.n/FPS;if(s<g.a)return g.o/FPS;if(s<=e)return (g.o+(s-g.a)*FPS)/FPS;}return VOICE_END/FPS;}
if(typeof module!=='undefined')module.exports={SEG,FPS,TOTALF,VOICE_END,DUR,T};
