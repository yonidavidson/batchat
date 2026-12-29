"""BatChat v46, English animation with optional Hebrew subtitles.

Requires Pillow with libraqm, NumPy, FFmpeg (libx264), Liberation Sans
and DejaVu Sans. From the repository root, run
    python3 tools/v46/render46.py --out /tmp/batchat46
The default source of English narration is the existing dist/batchat-v46.mp4.
Pass --audio to supply a different copy of the same English soundtrack.
Use --proof for a contact sheet only. Waveforms and networks are illustrative.
"""
from pathlib import Path
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageColor, features
from math import sin, cos, pi, exp
from functools import lru_cache
from multiprocessing import get_context
import numpy as np
import subprocess, random
assert features.check('raqm')
FPS=24
DURATION=66
S=2
W,H=1280,720
frames=[0,6,14,24,33,41,49,58,66]
white='#eff7fa'; pale='#b9d3df'; cyan='#67d3fa'; mint='#63f5cb'; gold='#ffbd6e'
bg='#06101e'; line='#25455a'; slate='#7692ab'; dim='#132f45'; blue='#82a7ff'
t0=2*pi
def rgb(a):return ImageColor.getrgb(a) if isinstance(a,str) else a
def mix(a,b,k):
    return tuple(round(x*(1-k)+y*k) for x,y in zip(rgb(a),rgb(b)))
def ease(u):
    u=max(0,min(1,u))
    return u*u*(3-2*u)
def scale(x):return round(x*S)
def coord(x,y):return (scale(x),scale(y))
def L(pts,c=line,w=2):
    d.line([coord(x,y) for x,y in pts],fill=c,width=scale(w),joint='curve')
def rect(x1,y1,x2,y2,c=white,r=0):
    if x2<=x1 or y2<=y1:return
    d.rounded_rectangle((*coord(x1,y1),*coord(x2,y2)),fill=c,radius=scale(r))
def dot(x,y,r,c=white):
    d.ellipse((*coord(x-r,y-r),*coord(x+r,y+r)),fill=c)
def ring(x,y,r,c=line,w=2,a=0,b=360):
    if b-a>.01:d.arc((*coord(x-r,y-r),*coord(x+r,y+r)),a,b,fill=c,width=scale(w))
def flare(x,y,r,c):
    dot(x,y,r*2,mix(bg,c,.23));dot(x,y,r,c);dot(x,y,.55*r,white)
def poly(pts,c):
    d.polygon([coord(x,y) for x,y in pts],fill=c)
@lru_cache(None)
def font(size,name):
    return ImageFont.truetype(name+'.ttf',scale(size))
@lru_cache(1024)
def glyphs(s,size,bold):
    f=font(size,'DejaVuSans'+('-Bold' if bold else ''))
    direction='ltr'
    x0,y0,x1,y1=f.getbbox(s,direction=direction)
    mask=Image.new('L',(x1-x0+4,y1-y0+4))
    ImageDraw.Draw(mask).text((2-x0,2-y0),s,font=f,fill=255,direction=direction)
    return mask.crop(mask.getbbox())
def text(x,y,s,size=34,c=white,bold=True,align='c',limit=1180):
    mask=glyphs(s,size,bold)
    while mask.width>scale(limit):
        size-=1;mask=glyphs(s,size,bold)
    xx=scale(x)-{'c':mask.width//2,'r':mask.width,'l':0}[align]
    yy=scale(y)-mask.height//2
    assert xx>=0 and xx+mask.width<=W*S and yy>=0 and yy+mask.height<=H*S,(s,xx,yy,mask.size)
    im.paste(rgb(c),(xx,yy,xx+mask.width,yy+mask.height),mask)
def backdrop():
    global im,d
    y,x=np.ogrid[:H,:W]
    a=np.exp(-((x-305)/480)**2-((y-335)/400)**2)
    b=np.exp(-((x-1160)/480)**2-((y-10)/550)**2)
    im=Image.fromarray(np.dstack([6+6*a+3*b,14+26*a+10*b,27+33*a+18*b]).astype('uint8')).resize((W*S,H*S))
    d=ImageDraw.Draw(im)
    rand=random.Random(4600)
    for i in range(170):
        x=rand.random()*1280;y=rand.random()*720
        dot(x,y,rand.choice([.5,1,1.35]),mix(bg,cyan,rand.uniform(.055,.21)))
    return im
base=backdrop()
def wave(x,y,w,h,t=0,n=40,c=mint,active=True):
    for j in range(n):
        p=j/(n-1)
        amp=.05+(.15+.83*abs(sin(j*7.28+.9)))*(.9*exp(-((p-.37)*6)**2)+.47*exp(-((p-.70)*9)**2)+.29*exp(-((p-.19)*12)**2))
        a=amp*h*(.93+.07*sin(t*6+j*.3))
        rect(x+j*w/n,y-a,x+(j+.63)*w/n,y+a,mix(dim,c,.74+.26*cos(6*p+3*t)) if active else c,2)
def bat(x,y,size,t):
    # Two articulated wings. Each fingertip pivots around the wrist, and
    # the projected membranes stretch between neighboring digits.
    for side in (-1,1):
        k=sin(t*2.4)
        def pt(a,b):
            return (x+size*side*a,y+size*b)
        shoulder=pt(15,-7)
        wrist=pt(103,-99+12*k);elbow=pt(55,-50+4*k)
        tips=[pt(240-9*k*k,-74+49*k),pt(164,-5+26*k),pt(97,48+15*k),pt(43,77+3*k),pt(0,97)]
        mids=[pt(201,-62+41*k),pt(130,1+21*k),pt(66,27+9*k),pt(15,62+2*k)]
        poly([shoulder,wrist,tips[0]],'#13445d')
        poly([shoulder,wrist,elbow],'#249795')
        for i in range(4):
            origin=wrist if i<3 else shoulder
            poly([origin,tips[i],mids[i]],['#197d89','#126178','#1b5871','#135363'][i])
            poly([origin,mids[i],tips[i+1]],['#1da397','#168c8a','#1f7e87','#1a7275'][i])
            L([tips[i],mids[i],tips[i+1]],cyan,1.2)
            L([origin,mids[i]],'#51cbbb',1.15)
        poly([shoulder,wrist,tips[3]],'#1c626c')
        poly([shoulder,elbow,tips[3]],'#208991')
        L([shoulder,elbow,wrist,tips[0]],mint,2.5)
        for j,z in enumerate(tips[:4]):
            L([wrist,z],mint,1.45)
            f=(t*.48+.21*j)%1
            dot(wrist[0]*(1-f)+f*z[0],wrist[1]*(1-f)+f*z[1],2.2*size,white)
            dot(*z,2.8*size,mint)
        L([shoulder,tips[3]],mint,1)
        for z in [shoulder,wrist,elbow]:flare(*z,3.2*size,mint)
        poly([pt(0,-34),pt(10,-29),pt(27,-51),pt(23,-12),pt(14,38),pt(0,74)],'#41b9b2' if side>0 else '#79eed8')
        poly([pt(0,8),pt(23,-12),pt(14,38),pt(0,74)],'#226777' if side>0 else '#27979e')
        poly([pt(0,5),pt(19,-19),pt(11,-12)],'#103d53')
        dot(*pt(10,-12),2.6*size,white)
def bez(p,q,t,c=mint,w=2,curl=0,dots=1):
    x,y=p;a,b=q
    def xy(u):
        return (x+(a-x)*u,y+(b-y)*ease(u)+curl*4*u*(1-u))
    L([xy(i/32) for i in range(33)],mix(dim,c,.45),w)
    for j in range(dots):
        k=(t+j/dots)%1
        L([xy(k*f) for f in [max(0,1-.055/(k+.00001)),1]],c,w+1)
        flare(*xy(k),w*1.45,c)
def chapter(s):
    text(75,132,s,50,white,True,'l',1130)
def note(s,c=pale,y=565,sz=30):
    text(640,y,s,sz,c,True,'c',1130)
def hero(t):
    for j in range(4):
        r=118+j*47+6*sin(t*.8+j)
        ring(343,342,r,'#183950',1)
        a=27*t+80*j
        ring(343,342,r,'#2d6e7b',2,a,a+42)
        flare(343+r*cos((a+42)*pi/180),342+r*sin((a+42)*pi/180),2.6,mint)
    bat(343,350+6*sin(t*2.4),1.13,t)
    text(675,194,'DECODING BAT CALLS',31,mint,True,'l')
    text(675,283,'Can we reach',63,white,True,'l',535)
    text(675,405,'95%?',133,white,True,'l',535)
    text(675,533,'2,733 calls in two summer colonies',30,pale,True,'l',535)
def protocol(t):
    chapter('Train on one colony, test on the other')
    for ix,(x,c) in enumerate([(305,mint),(975,cyan)]):
        ring(x,343,126,line,2)
        ring(x,343,130,c,3,22*t+180*ix,22*t+180*ix+87)
        for j in range(24):
            a=(2*pi*j/24.+.12*t)
            dot(x+111*cos(a),343+111*sin(a),3.3,mix(dim,c,.64+.36*sin(j*.7)))
        text(x,302,'Colony',30,c)
        text(x,377,str(ix+1),78)
        text(x,505,('Training' if ix==int(t>=4) else 'Testing'),32,c)
    rev=t>=4
    src,tar=(826,454) if rev else (454,826)
    bez((src,345),(tar,345),t*.5,mint if not rev else cyan,3,dots=3)
    sign=-1 if rev else 1
    L([(tar-sign*17,328),(tar,345),(tar-sign*17,362)],white,4)
    text(640,275,'Round 2' if rev else 'Round 1',28,white)
    text(640,424,'Transfer layer',25,pale)
    note('We used the first week in each colony for unlabeled calibration.',mint,583,31)
def network(t):
    chapter('What can earlier calls tell us?')
    text(202,228,'Up to 48 earlier calls',24,pale)
    for k in range(48):
        w=.25+.75*(sin(.97*k+t*.8)**16)
        dot(88+(k%12)*20.5,274+(k//12)*21,3.5+2*w,mix(dim,cyan,w))
    wave(77,429,241,64,t,39)
    text(202,511,'Current call',24,pale)
    for i in range(3):
        yi=280+75*i
        bez((343,299),(480,yi),t*.48+.21*i,cyan,1.6)
        bez((343,429),(480,yi),t*.48+.31*i,mint,1.6)
    for a in range(3):
        for b in range(5):
            a1=(480,280+75*a);b1=(621,240+57*b)
            L([a1,b1],mix(line,cyan,.14+.12*sin(a*b+t)),1.5)
            if (a+b)%2==1:
                f=(t*.67+.29*a+.13*b)%1
                dot(a1[0]*(1-f)+b1[0]*f,a1[1]*(1-f)+b1[1]*f,3,mint)
    for row in [0,1]:
        for k in range(5):
            L([(621,240+57*k),(760,289+124*row)],mix(line,cyan,.25),1.8)
            u=(t*.68+.27*k+.41*row)%1
            dot(621+139*u,(240+57*k)*(1-u)+(289+124*row)*u,3,cyan)
    for x,n,y0,dy,c in [(480,3,280,75,cyan),(621,5,240,57,mint),(760,2,289,124,gold)]:
        for k in range(n):
            y=y0+dy*k
            dot(x,y,13,dim);ring(x,y,13,c,2);dot(x,y,5+2*sin(t*2-k),c)
    text(621,519,'Attention network',25,cyan)
    text(621,194,'R2',25,cyan)
    for i,(cy,s) in enumerate([(248,'Feeding'),(359,'Mating protest'),(465,'Sleep cluster')]):
        bez((776,289 if i==0 else 413),(910,cy),t*.6+.19*i,gold,2)
        text(930,cy,s,30,white,True,'l',277)
    note('The network weighs sound similarity and gaps between calls.' if t<5 else 'The model uses past calls without knowing the time of day.',mint,586,32)
def blend(t):
    chapter('Three sources, one prediction')
    for i,(s,weight,c) in enumerate([('Trees and regression','42%',mint),('Sequence network','32%',cyan),('Activity history','26%',gold)]):
        cy=247+119*i
        text(77,cy,s,29,white,True,'l',315)
        x=474
        if i==0:
            for j in range(2):
                L([(x-50,cy),(x,cy+(-1)**j*16)],c,2)
                for k in range(2):
                    a=(x,cy+(-1)**j*16); b=(x+46,cy+(-1)**j*16+(-1)**k*10)
                    L([a,b],c,2);dot(*b,4,c)
                dot(*a,5,c)
            dot(x-50,cy,6,c)
        elif i==1:
            for a in range(3):
                for b in range(2):
                    L([(x-48,cy-21+21*a),(x+46,cy-15+30*b)],mix(dim,c,.62),2)
                    f=(t*.7+.3*a+b*.5)%1
                    dot(x-48+94*f,cy+(-21+21*a)*(1-f)+(-15+30*b)*f,2.5,c)
                    dot(x+46,cy-15+30*b,5,c)
                dot(x-48,cy-21+21*a,5,c)
        else:
            for j,a in enumerate([8,17,4,10,11,26,22,14,18,5,10]):
                rect(x-49+9*j,cy-a,x-44+9*j,cy+a,c,2)
        text(646,cy,weight,42,c)
        bez((738,cy),(914,365),.43*t+.15*i,c,3)
    ring(1034,365,120,dim,10)
    a=-90
    for weight,c in [(.42,mint),(.32,cyan),(.26,gold)]:
        stop=a+360*weight;ring(1034,365,120,c,10,a+1,stop-1);a=stop
    text(1034,363,'T2',75)
    text(474,410,'R2',19,cyan);text(474,535,'H2',19,gold)
    note('T2 applies these weights to the models’ log scores.' if t<4.6 else 'The baseline model supplies the threat score.',pale,590,30)
def result(t):
    chapter('Accuracy across all calls')
    ring(316,367,199,dim,15)
    p=2383/2733*ease(t/1.3)
    ring(316,367,199,mint,15,-90,-90+360*p)
    a=t0*p-pi/2;flare(316+191*cos(a),367+191*sin(a),7,mint)
    text(316,330,'87.19%',77,white)
    text(316,410,'2,383 / 2,733',34,mint)
    text(316,468,'T2',29,pale)
    text(578,225,'T2 led the 10 new models',36,mint,True,'l',626)
    text(578,296,'Previous model (H2)    87.05%',32,white,True,'l',626)
    for j,(n,c,s) in enumerate([(37,mint,'Errors corrected'),(33,gold,'New errors')]):
        y=387+j*64
        text(578,y,s,27,pale,True,'l',255)
        text(910,y,str(n),31,c,True,'r')
        for k in range(round(n*ease((t-.8-j*.57)/1.35))):
            x=937+7.2*k
            rect(x,y-15,x+4,y+15,c,2)
    text(578,543,'4 more correct answers',32,gold,True,'l')
    text(578,593,'The gain was not statistically significant.',26,pale,True,'l',635)
def colonies(t):
    chapter('How did the colonies differ?')
    for i,(number,total,c) in enumerate([(726,760,mint),(1657,1973,cyan)]):
        y=273+i*171
        text(78,y-16,'Colony '+str(i+1),36,white,True,'l')
        text(78,y+44,'{:,} / {:,}'.format(number,total),27,pale,True,'l')
        rect(335,y-19,880,y+19,dim,6)
        width=545*number/total*ease((t-.25-1.15*i)/1.45)
        rect(335,y-19,335+width,y+19,c,6)
        text(1200,y,format(number/total,'.2%'),48,c,True,'r')
    x=335+545*.95
    for y in range(229,504,13):L([(x,y),(x,y+6)],gold,3)
    text(x,205,'95% target',24,gold)
    note('T2 got five more calls right in colony 2 and one fewer in colony 1.',pale,566,32)
def select(t):
    chapter('What if T2 can skip uncertain calls?')
    text(77,216,'Minimum score of 0.80',31,pale,True,'l')
    x=86; k=1105; y=435
    widths=[1921,100,712]
    for i,(n,c) in enumerate(zip(widths,[mint,gold,slate])):
        w=k*n/2733
        rect(x,y,x+w-4,y+35,dim,5)
        rect(x,y,x+(w-4)*ease((t-.2-i*.5)/1.10),y+35,c,5)
        x+=w
    text(338,306,'95.05%',65,mint)
    text(936,306,'73.95%',65,cyan)
    text(338,374,'Accuracy on answered calls',28,white)
    text(936,374,'Coverage of all calls',28,white)
    for x,s,c in [(230,'1,921 correct',mint),(640,'100 incorrect',gold),(1030,'712 unanswered',pale)]:
        text(x,518,s,29,c)
    note('The model classified 2,021 of the 2,733 calls.',white,591,30)
def missed(t):
    chapter('Which calls did every method miss?')
    for j in range(197):
        x=110+32*(j%15);y=190+27*(j//15)
        c=gold if j<183 else cyan
        dot(x,y,7.7,mix(line,c,ease((t-.011*j)*3)))
    text(631,263,'197 calls',73,white,True,'l')
    text(631,359,'missed by all 31 methods',38,pale,True,'l',572)
    text(631,450,'183 came from colony 2',38,gold,True,'l',572)
    if t<4:
        text(332,585,'Each dot represents one call.',26,pale)
    else:note('87.19% overall. We still need to test on new colonies.',mint,592,34)
scenes=[hero,protocol,network,blend,result,colonies,select,missed]
names=['The question','Cross-colony test','Earlier calls','Combining models','Overall accuracy','By colony','Accuracy and coverage','Shared errors']
def frame(i,poster=False):
    global im,d
    t=i/FPS
    j=max(n for n in range(8) if frames[n]<=t)
    v=t-frames[j]
    im=base.copy();d=ImageDraw.Draw(im)
    scenes[j](v)
    wave(64,54,53,22,0 if poster else t,10)
    text(130,52,'BatChat',29,white,True,'l')
    text(290,53,'v46',24,mint,True,'l')
    if not poster:
        text(1212,53,names[j],23,pale,True,'r')
        length=(W-136)/DURATION
        for a,b in zip(frames,frames[1:]):
            x=68+a*length
            rect(x,660,68+b*length-7,665,line,2)
            rect(x,660,68+min(t,b)*length-7,665,mint,2)
        k=ease(v/.25) if j else 1
        if j<7:k*=ease((frames[j+1]-t)/.27)
        if k<1:im=Image.blend(base,im,k)
    return im.resize((W,H),Image.Resampling.BILINEAR)

# The downloadable film has its own subtitle band outside the 16:9 charts.
BAND=144
def timestamp(s):
    hours,minutes,seconds=s.split(':')
    return 3600*int(hours)+60*int(minutes)+float(seconds)
def load_cues(path):
    cues=[]
    for cue in path.read_text(encoding='utf-8-sig').strip().split('\n\n')[1:]:
        timing,*lines=cue.splitlines()
        a,b=map(timestamp,timing.split(' --> '))
        assert 0<=a<b<=DURATION and 1<=len(lines)<=2
        cues.append((a,b,tuple(lines)))
    return cues
@lru_cache(None)
def band(lines):
    strip=Image.new('RGB',(W,BAND),'#020c16')
    pen=ImageDraw.Draw(strip)
    pen.line((0,0,W,0),fill=line,width=2)
    for j,s in enumerate(lines):
        f=ImageFont.truetype('LiberationSans-Bold.ttf',47)
        x0,y0,x1,y1=pen.textbbox((0,0),s,font=f,direction='rtl')
        assert x1-x0<W-90
        cy=BAND/2+(j-(len(lines)-1)/2)*55
        pen.text(((W-x1-x0)/2,cy-(y0+y1)/2),s,font=f,fill=white,direction='rtl')
    return strip
def render(i):
    lines=next((strings for a,b,strings in cues if a<=i/FPS<b),())
    return frame(i).tobytes()+band(lines).tobytes()
def export(out,audio):
    clean=out/'batchat-v46.mp4'
    download=out/'batchat-v46-en-he.mp4'
    if audio.resolve() in (clean.resolve(),download.resolve()):
        raise ValueError('The audio source must be separate from both output files.')
    cmd=['ffmpeg','-y','-loglevel','warning','-f','rawvideo','-pixel_format','rgb24',
         '-s',f'{W}x{H+BAND}','-r',str(FPS),'-i','-','-i',str(audio),
         '-filter_complex_threads','2','-filter_complex',
         f'[0:v]format=yuv420p,split=2[full][web];[web]crop={W}:{H}:0:0[clean]']
    for stream,destination,title in [('clean',clean,'One model, two colonies'),
                                     ('full',download,'One model, two colonies | Hebrew subtitles')]:
        cmd+=['-map',f'[{stream}]','-map','1:a:0','-c:a','copy','-metadata:s:a:0','language=eng',
              '-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-preset','fast','-crf','20',
              '-movflags','+faststart','-metadata','title=BatChat v46 | '+title,str(destination)]
    with get_context('fork').Pool(4) as pool, subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for b in range(0,FPS*DURATION,32):
            for frm in pool.imap(render,range(b,min(b+32,FPS*DURATION))):
                ff.stdin.write(frm)
            if b%192==0:print(f'{b/FPS:.0f}s rendered',flush=True)
        ff.stdin.close()
        if ff.wait():raise RuntimeError('FFmpeg export failed')
if __name__=='__main__':
    dist=Path(__file__).resolve().parents[2]/'dist'
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--proof',action='store_true')
    p.add_argument('--out',type=Path,default=Path('proof46'))
    p.add_argument('--audio',type=Path,default=dist/'batchat-v46.mp4')
    args=p.parse_args()
    cues=load_cues(dist/'batchat-v46.he.vtt')
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'assets').mkdir(exist_ok=True)
    frame(int(1.7*FPS),True).save(args.out/'assets/batchat-v46-poster.jpg',quality=95,subsampling=0,optimize=True)
    if args.proof:
        sheet=Image.new('RGB',(1282,1734),'#000')
        for i,t in enumerate([2,11,20,26,36,47,54,64]):
            scene=Image.frombytes('RGB',(W,H+BAND),render(round(t*FPS)))
            sheet.paste(scene.resize((640,432)),(642*(i%2),434*(i//2)))
        sheet.save(args.out/'proof.png')
        strips=Image.new('RGB',(W,len(cues)*BAND),'#000')
        for i,(_,_,lines) in enumerate(cues):
            strips.paste(band(lines),(0,i*BAND))
        strips.resize((768,round(strips.height*.6))).save(args.out/'captions.png')
    else:export(args.out,args.audio)
