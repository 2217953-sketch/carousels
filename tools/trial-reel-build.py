# usage: build.py spec.json out.mp4
import json,sys,re,subprocess,difflib
spec=json.load(open(sys.argv[1])); out=sys.argv[2]
SRC=spec.get('path') or '/mnt/user-data/uploads/відео 2/'+spec['src']+'.mp4'
tr=json.load(open('/tmp/w/tr/'+spec['src']+'.json'))
W=[w for s in tr['segments'] for w in s.get('words',[])]
norm=lambda t: re.sub(r"[^\w]","",t.lower().replace('ʼ','').replace("'",''))
# whisper words in parts with output-time
ww=[];off=0
for a,b in spec['parts']:
    for w in W:
        if w['start']>=a-0.05 and w['end']<=b+0.3:
            ww.append((norm(w['word']), max(0,w['start']-a)+off, min(b,w['end'])-a+off))
    off+=b-a
dur=off
toks=spec['text'].split()
ct=[norm(t) for t in toks]
sm=difflib.SequenceMatcher(None,ct,[x[0] for x in ww],autojunk=False)
times=[None]*len(toks)
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal':
        for k in range(i2-i1): times[i1+k]=(ww[j1+k][1],ww[j1+k][2])
    elif op=='replace' and j2>j1:
        s0=ww[j1][1]; e0=ww[j2-1][2]; n=i2-i1
        for k in range(n): times[i1+k]=(s0+(e0-s0)*k/n, s0+(e0-s0)*(k+1)/n)
# interpolate missing
known=[i for i,t in enumerate(times) if t]
for i in range(len(toks)):
    if times[i] is None:
        p=max([k for k in known if k<i],default=None); q=min([k for k in known if k>i],default=None)
        s=times[p][1] if p is not None else 0; e=times[q][0] if q is not None else dur
        gp=[k for k in range(p+1 if p is not None else 0, q if q is not None else len(toks))]
        n=len(gp); idx=gp.index(i)
        times[i]=(s+(e-s)*idx/n, s+(e-s)*(idx+1)/n)
# chunks of up to 3 words / 18 chars, break at punctuation
chunks=[];cur=[]
for i,t in enumerate(toks):
    cur.append(i)
    if len(cur)>=3 or sum(len(toks[k]) for k in cur)>16 or re.search(r'[.,!?:;—…»]$',t):
        chunks.append(cur);cur=[]
if cur: chunks.append(cur)
def ts(x):
    x=max(0,x);h=int(x//3600);m=int(x%3600//60);s=x%60
    return f"{h}:{m:02d}:{s:05.2f}"
esc=lambda s:s.replace('{','(').replace('}',')')
CAPY=1420 if spec.get('crop') else 1400
ass=["[Script Info]","PlayResX: 1080","PlayResY: 1920","WrapStyle: 2","",
"[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Cap,MontXB,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,0,5,60,60,0,1",
"Style: Title,MontB,62,&H000E2D7B,&H000E2D7B,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ass.append(f"Dialogue: 0,{ts(0)},{ts(dur)},Title,,0,0,0,,{{\\pos(540,150)}}{esc(spec['title'])}")
for ci,ch in enumerate(chunks):
    cs=times[ch[0]][0]; ce=times[chunks[ci+1][0]][0] if ci+1<len(chunks) else dur
    for k,wi in enumerate(ch):
        s=times[wi][0] if k else cs; e=times[ch[k+1]][0] if k+1<len(ch) else ce
        if e<=s: continue
        parts=[]
        for wj in ch:
            word=esc(toks[wj].upper())
            parts.append(("{\\c&H004B98F2&}"+word+"{\\c&H00FFFFFF&}") if wj==wi else word)
        ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,{CAPY})}}"+' '.join(parts))
open('/tmp/w/cur.ass','w').write('\n'.join(ass))
# ffmpeg
n=len(spec['parts']);fc=[];ins=[]
for i,(a,b) in enumerate(spec['parts']):
    ins+=['-ss',f'{a:.2f}','-t',f'{b-a:.2f}','-i',SRC]
crop=spec.get('crop')  # e.g. "432:384:0:0"
for i in range(n):
    v=f"[{i}:v]"+(f"crop={crop}," if crop else "")+"fps=30,setpts=PTS-STARTPTS"
    fc.append(v+f"[v{i}]")
    fc.append(f"[{i}:a]asetpts=N/SR/TB,aresample=48000[a{i}]")
fc.append(''.join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca]")
scale="scale=1080:1920:flags=lanczos" if not crop else "scale=-2:1300:flags=lanczos,crop=1080:1300,pad=1080:1920:0:300:0xF5EFE8"
fc.append(f"[cv]{scale},setsar=1,drawbox=x=0:y=0:w=1080:h=300:color=0xF5EFE8:t=fill,subtitles=/tmp/w/cur.ass:fontsdir=/tmp/w/fonts,format=yuv420p[v]")
fc.append("[ca]afade=t=in:st=0:d=0.3,afade=t=out:st=%.2f:d=0.25,asetpts=N/SR/TB[a]"%(dur-0.25))
cmd=['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','23','-profile:v','high','-level','4.0','-bf','0','-g','30','-keyint_min','30','-sc_threshold','0','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',out]
subprocess.run(cmd,check=True)
print('ok',out,round(dur,1))
