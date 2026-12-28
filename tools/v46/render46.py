"""BatChat 46, an animated Hebrew short. No private data or network access required.

Install Pillow with libraqm, NumPy, FFmpeg (libx264), DejaVu Sans, Liberation
Sans and Noto Sans Hebrew. Run python3 render46.py from this directory.
Use --proof to render a contact sheet only. All waveforms and networks are
illustrations. Counts and proportions below are the v46 aggregate results.
"""
from PIL import Image, ImageDraw, ImageFont, ImageColor, features
from math import sin, cos, pi, exp, sqrt
from functools import lru_cache
from multiprocessing import get_context
import numpy as np
import sys, subprocess, random, os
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
    heb=any('\u0590'<=a<='\u05ff' for a in s)
    pure=all('\u0590'<=a<='\u05ff' or a==' ' for a in s)
    f=font(size,('NotoSansHebrew' if pure else 'LiberationSans' if heb else 'DejaVuSans')+('-Bold' if bold else '-Regular' if heb else ''))
    direction='rtl' if heb else 'ltr'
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
    text(1200,145,s,52,white,True,'r',1110)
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
    text(1200,205,'זיהוי קריאות עטלפים',31,mint,True,'r')
    text(1200,290,'מתי אפשר להגיע',60,white,True,'r',565)
    text(1200,411,'ל־95%?',121,white,True,'r',540)
    text(1200,542,'שתי מושבות קיץ  •  2,733 קריאות',33,pale,True,'r',590)
def protocol(t):
    chapter('לומדים במושבה אחת ובודקים בשנייה')
    for ix,(x,c) in enumerate([(975,mint),(305,cyan)]):
        ring(x,343,126,line,2)
        ring(x,343,130,c,3,22*t+180*ix,22*t+180*ix+87)
        for j in range(24):
            a=(2*pi*j/24.+.12*t)
            dot(x+111*cos(a),343+111*sin(a),3.3,mix(dim,c,.64+.36*sin(j*.7)))
        text(x,302,'מושבה',30,c)
        text(x,377,str(ix+1),78)
        text(x,505,('אימון' if ix==int(t>=4) else 'בדיקה'),32,c)
    rev=t>=4
    src,tar=(454,826) if rev else (826,454)
    bez((src,345),(tar,345),t*.5,mint if not rev else cyan,3,dots=3)
    sign=1 if rev else -1
    L([(tar-sign*17,328),(tar,345),(tar-sign*17,362)],white,4)
    text(640,275,'סבב שני' if rev else 'סבב ראשון',28,white)
    text(640,424,'שכבת ההעברה',25,pale)
    note('השבוע הראשון בכל מושבה שימש לכיול ללא תוויות',mint,583,31)
def network(t):
    chapter('איך קריאות קודמות עוזרות בזיהוי?')
    text(1088,228,'עד 48 קריאות קודמות',24,pale)
    for k in range(48):
        w=.25+.75*(sin(.97*k+t*.8)**16)
        dot(974+(k%12)*20.5,274+(k//12)*21,3.5+2*w,mix(dim,cyan,w))
    wave(961,429,241,64,t,39)
    text(1088,511,'הקריאה הנוכחית',24,pale)
    for i in range(3):
        yi=280+75*i
        bez((950,299),(789,yi),t*.48+.21*i,cyan,1.6)
        bez((950,429),(789,yi),t*.48+.31*i,mint,1.6)
    for a in range(3):
        for b in range(5):
            a1=(789,280+75*a);b1=(635,240+57*b)
            L([a1,b1],mix(line,cyan,.14+.12*sin(a*b+t)),1.5)
            if (a+b)%2==1:
                f=(t*.67+.29*a+.13*b)%1
                dot(a1[0]*(1-f)+b1[0]*f,a1[1]*(1-f)+b1[1]*f,3,mint)
    for row in [0,1]:
        for k in range(5):
            L([(635,240+57*k),(496,289+124*row)],mix(line,cyan,.25),1.8)
            u=(t*.68+.27*k+.41*row)%1
            dot(635-139*u,(240+57*k)*(1-u)+(289+124*row)*u,3,cyan)
    for x,n,y0,dy,c in [(789,3,280,75,cyan),(635,5,240,57,mint),(496,2,289,124,gold)]:
        for k in range(n):
            y=y0+dy*k
            dot(x,y,13,dim);ring(x,y,13,c,2);dot(x,y,5+2*sin(t*2-k),c)
    text(708,511,'רשת קשב קטנה',25,cyan)
    text(708,193,'R2',25,cyan)
    for i,(cy,s) in enumerate([(256,'אכילה'),(367,'מחאה'),(473,'קבוצת שינה')]):
        bez((480,289 if i==0 else 413),(322,cy),t*.6+.19*i,gold,2)
        text(293,cy,s,31,white,True,'r')
    note('הרשת משקללת דמיון בצליל ומרווחים בין הקריאות' if t<5 else 'המודל מקבל את רצף העבר בלי לדעת מה השעה',mint,586,32)
def blend(t):
    chapter('שלושה מקורות לתחזית אחת')
    for i,(s,weight,c) in enumerate([('עצים ורגרסיה','42%',mint),('רשתות רצף','32%',cyan),('דפוסי פעילות','26%',gold)]):
        cy=247+119*i
        text(1190,cy,s,31,white,True,'r',260)
        x=850
        if i==0:
            for j in range(2):
                L([(x+50,cy),(x,cy+(-1)**j*16)],c,2)
                for k in range(2):
                    a=(x,cy+(-1)**j*16); b=(x-46,cy+(-1)**j*16+(-1)**k*10)
                    L([a,b],c,2);dot(*b,4,c)
                dot(*a,5,c)
            dot(x+50,cy,6,c)
        elif i==1:
            for a in range(3):
                for b in range(2):
                    L([(x+48,cy-21+21*a),(x-46,cy-15+30*b)],mix(dim,c,.62),2)
                    f=(t*.7+.3*a+b*.5)%1
                    dot(x+48-94*f,cy+(-21+21*a)*(1-f)+(-15+30*b)*f,2.5,c)
                    dot(x-46,cy-15+30*b,5,c)
                dot(x+48,cy-21+21*a,5,c)
        else:
            for j,a in enumerate([8,17,4,10,11,26,22,14,18,5,10]):
                rect(x-49+9*j,cy-a,x-44+9*j,cy+a,c,2)
        text(677,cy,weight,42,c)
        bez((581,cy),(400,365),.43*t+.15*i,c,3)
    ring(281,365,120,dim,10)
    a=-90
    for weight,c in [(.42,mint),(.32,cyan),(.26,gold)]:
        stop=a+360*weight;ring(281,365,120,c,10,a+1,stop-1);a=stop
    text(281,363,'T2',75)
    text(850,394,'R2',19,cyan);text(850,520,'H2',19,gold)
    note('המשקלים חלים על הלוגריתם של ציוני המודלים' if t<4.6 else 'ההסתברות לאיום נשמרת ממודל הבסיס',pale,590,30)
def result(t):
    chapter('התוצאה על כל הקריאות')
    ring(316,367,199,dim,15)
    p=2383/2733*ease(t/1.3)
    ring(316,367,199,mint,15,-90,-90+360*p)
    a=t0*p-pi/2;flare(316+191*cos(a),367+191*sin(a),7,mint)
    text(316,330,'87.19%',77,white)
    text(316,410,'2,383 / 2,733',34,mint)
    text(316,468,'T2',29,pale)
    text(1195,235,'המוביל מבין עשר חלופות חדשות',35,mint,True,'r',645)
    text(1195,308,'המודל הקודם השיג 87.05% דיוק',34,white,True,'r')
    for j,(n,c,s) in enumerate([(37,mint,'טעויות שתוקנו'),(33,gold,'טעויות חדשות')]):
        y=402+j*64
        text(1195,y,s,28,pale,True,'r')
        text(935,y,str(n),31,c,True,'r')
        for k in range(round(n*ease((t-.8-j*.57)/1.35))):
            x=865-7.3*k
            rect(x-4,y-15,x,y+15,c,2)
    text(1195,566,'עוד 4 הצלחות. השיפור אינו מובהק.',34,gold,True,'r')
def colonies(t):
    chapter('הפער בין שתי המושבות')
    for i,(number,total,c) in enumerate([(726,760,mint),(1657,1973,cyan)]):
        y=273+i*171
        text(1190,y-16,'מושבה '+str(i+1),37,white,True,'r')
        text(1190,y+44,'{:,} / {:,}'.format(number,total),28,pale,True,'r')
        rect(335,y-19,880,y+19,dim,6)
        width=545*number/total*ease((t-.25-1.15*i)/1.45)
        rect(335,y-19,335+width,y+19,c,6)
        text(294,y,format(number/total,'.2%'),48,c,True,'r')
    x=335+545*.95
    for y in range(229,504,13):L([(x,y),(x,y+6)],gold,3)
    text(x,205,'יעד 95%',24,gold)
    note('במושבה 2 נוספו חמש הצלחות. במושבה 1 אבדה אחת.',pale,566,32)
def select(t):
    chapter('מה קורה כשאפשר לדלג על קריאה?')
    text(1195,228,'בסף ציון של 0.80',33,white,True,'r')
    x=86; k=1105; y=435
    widths=[1921,100,712]
    for i,(n,c) in enumerate(zip(widths,[mint,gold,slate])):
        w=k*n/2733
        rect(x,y,x+w-4,y+35,dim,5)
        rect(x,y,x+(w-4)*ease((t-.2-i*.5)/1.10),y+35,c,5)
        x+=w
    text(1190,322,'73.95%',63,cyan,True,'r')
    text(479,322,'95.05%',63,mint,True,'r')
    text(1190,386,'כיסוי של 2,021 קריאות',30,white,True,'r')
    text(479,386,'דיוק בין התשובות',30,white,True,'r')
    for x,s,c in [(265,'1,921 נכונות',mint),(714,'100 שגויות',gold),(1045,'712 ללא מענה',pale)]:
        text(x,518,s,29,c)
    note('הדיוק מחושב רק על הקריאות שקיבלו תשובה',white,591,31)
def missed(t):
    chapter('איפה כל השיטות טעו?')
    for j in range(197):
        x=110+32*(j%15);y=190+27*(j//15)
        c=gold if j<183 else cyan
        dot(x,y,7.7,mix(line,c,ease((t-.011*j)*3)))
    text(1195,269,'197 קריאות',69,white,True,'r')
    text(1195,365,'שכל 31 השיטות החמיצו',40,pale,True,'r')
    text(1195,461,'183 מהן במושבה 2',40,gold,True,'r')
    if t<4:
        text(332,585,'כל נקודה היא קריאה אחת',26,pale)
    else:note('87.19% דיוק כולל. עדיין דרושה בדיקה במושבה חדשה.',mint,592,34)
scenes=[hero,protocol,network,blend,result,colonies,select,missed]
names=['האתגר','מבחן ההעברה','רשת הרצף','שילוב המודלים','דיוק כולל','לפי מושבה','דיוק וכיסוי','טעויות משותפות']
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
def render(i):
    return frame(i).tobytes()
def export():
    outfile='batchat-v46-he.mp4'
    cmd=['ffmpeg','-y','-loglevel','warning','-f','rawvideo','-pixel_format','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-preset','fast','-crf','20','-movflags','+faststart','-metadata','title=BatChat v46 | זיהוי קריאות עטלפים',outfile]
    with get_context('fork').Pool(4) as pool:
        ff=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for b in range(0,FPS*DURATION,32):
            for frm in pool.imap(render,range(b,min(b+32,FPS*DURATION))):
                ff.stdin.write(frm)
            if b%192==0:print(f'{b/FPS:.0f}s rendered',flush=True)
        ff.stdin.close()
        assert ff.wait()==0
if __name__=='__main__':
    frame(int(1.7*FPS),True).save('batchat-v46-poster.jpg',quality=95,subsampling=0,optimize=True)
    sheet=Image.new('RGB',(1282,1446),'#000')
    for i,t in enumerate([2,11,18,26,38,47,54,64]):
        sheet.paste(frame(round(t*FPS)).resize((640,360)),(642*(i%2),362*(i//2)))
    sheet.save('proof.png')
    if '--proof' not in sys.argv:export()
