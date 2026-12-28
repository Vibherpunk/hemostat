#!/usr/bin/env python3
"""Hemostat+Circulation explainer renderer. Deterministic: frame = f(t) only."""
import hashlib, io, math, struct, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BG=(247,245,240); INK=(26,29,33); MUT=(105,110,118); RED=(192,57,43)
TEAL=(22,122,107); AMBER=(217,144,32); CARD=(255,255,255); LINE=(215,212,205)

def font(sz,bold=True): return ImageFont.truetype(FB if bold else FR, sz)
def clamp01(x): return max(0.0,min(1.0,x))
def ease(x): x=clamp01(x); return x*x*(3-2*x)
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw or not cur: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def text(d,xy,s,f,fill=INK,anchor="la",maxw=None,lh=1.25):
    x,y=xy
    lines=wrap(d,s,f,maxw) if maxw else [s]
    for i,l in enumerate(lines):
        d.text((x,y+i*f.size*lh),l,font=f,fill=fill,anchor=anchor)
    return len(lines)*f.size*lh
def rrect(d,box,r,fill,outline=None,width=2):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def card(d,x,y,w,h,title,sub,accent,scale,alpha=1.0,badge=None,badge_col=None):
    rrect(d,(x,y,x+w,y+h),int(18*scale),CARD,LINE,2)
    d.rounded_rectangle((x,y,x+int(10*scale),y+h),radius=int(5*scale),fill=accent)
    text(d,(x+int(28*scale),y+int(20*scale)),title,font(int(30*scale)),INK,maxw=w-int(50*scale))
    text(d,(x+int(28*scale),y+int(66*scale)),sub,font(int(22*scale),False),MUT,maxw=w-int(50*scale))
    if badge:
        f=font(int(20*scale)); bw=d.textlength(badge,font=f)+int(28*scale)
        bx=x+w-bw-int(18*scale); by=y+h-int(46*scale)
        rrect(d,(bx,by,bx+bw,by+int(34*scale)),int(17*scale),badge_col or TEAL)
        d.text((bx+bw/2,by+int(17*scale)),badge,font=f,fill=(255,255,255),anchor="mm")

# scene tables: (start,end,headline)
HERO=[(0,8,"AI can help run the work"),(8,18,"Paid twice? Sent too soon? Who said yes?"),
(18,30,"Hemostat stops risky work until you approve it"),(30,42,"Circulation shows the plan before work starts"),
(42,54,"Crash? It picks up without repeating the payment"),(54,65,"You get a receipt for every job"),
(65,75,"Hemostat + Circulation")]
CUT=[(0,4,"AI can help run the work"),(4,9,"Paid twice? Who said yes?"),
(9,15,"Hemostat stops risky work until you approve it"),(15,20,"Circulation shows the plan first"),
(20,25,"Crash? No second payment"),(25,28,"You get a receipt"),(28,30,"Hemostat + Circulation")]
CAP_HERO=[(0,4,"Say AI is helping run your business."),
(4,8,"It can prepare a vendor payment, send a customer notice, update a record, or send a robot to do a job."),
(8,13,"That help is useful. It is also where mistakes get expensive."),
(13,18,"You do not want the same bill paid twice. You do not want a notice sent before you approve it."),
(18,24,"Hemostat stops the work at the risky step."),
(24,30,"Nothing goes out until the right person says yes."),
(30,36,"Circulation shows the plan first."),
(36,42,"You can see each step, who approves it, and what happens if something fails."),
(42,48,"If the computer crashes halfway through, the work picks up where it left off."),
(48,54,"It does not pay the bill again."),
(54,60,"When the job ends, you get a receipt."),
(60,65,"It shows what was done, who approved it, and what was skipped."),
(65,75,"Hemostat and Circulation. AI does the legwork. You keep the final say.")]
CAP_CUT=[(0,4,"AI can prepare payments, notices, and robot jobs."),
(4,9,"You do not want the same bill paid twice."),
(9,15,"Hemostat stops risky work until you approve it."),
(15,20,"Circulation shows the plan first."),
(20,25,"Crash halfway? It resumes. No second payment."),
(25,28,"You get a receipt for every job."),
(28,30,"AI does the legwork. You keep the final say.")]

def scene_at(table,t):
    for i,(a,b,h) in enumerate(table):
        if a<=t<b: return i,(t-a)/(b-a),h
    return len(table)-1,1.0,table[-1][2]

def draw_frame(t,mode,W,H):
    table=HERO if mode=="hero" else CUT
    caps=CAP_HERO if mode=="hero" else CAP_CUT
    idx,p,headline=scene_at(table,t)
    s=min(W/1280,H/720) if W>=H else W/720
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img,"RGBA")
    # header
    text(d,(W*0.06,H*0.055),headline,font(int(40*s)),INK,maxw=W*0.88)
    d.line((W*0.06,H*0.16,W*0.94,H*0.16),fill=LINE,width=3)
    cy=H*0.24; cw=W*0.27 if W>=H else W*0.84; ch=H*0.30 if W>=H else H*0.13
    gap=W*0.035
    jobs=[("Pay vendor","Invoice #1042 — $2,400",TEAL),("Send customer notice","Lobby hours change",AMBER),
          ("Send robot to clean lobby","Tonight, 9:00 PM",RED)]
    def job_cards(dup=False,warn=False,slide=0):
        for i,(ti,su,ac) in enumerate(jobs):
            if W>=H: x=W*0.06+i*(cw+gap); y=cy+ (1-ease(slide))*40*s
            else: x=W*0.08; y=cy+i*(ch+H*0.025)
            badge=None; bc=None
            if warn and i==0: badge,bc="PAID TWICE?",RED
            if warn and i==1: badge,bc="SENT — NO APPROVAL",RED
            if warn and i==2: badge,bc="WHO SAID YES?",AMBER
            card(d,x,y,cw,ch,ti,su,ac,s,badge=badge,badge_col=bc)
        if dup:
            x=W*0.06+30*s; y=cy+ch*0.55
            card(d,x,y,cw,ch,"Pay vendor","Invoice #1042 — $2,400",RED,s,badge="DUPLICATE",badge_col=RED)
    if idx==0:
        job_cards(slide=p*1.4)
    elif idx==1:
        job_cards(dup=p>0.25,warn=p>0.45)
    elif idx==2:
        # payment line + clamp
        y=H*0.48; x0,x1=W*0.08,W*0.92
        d.line((x0,y,x1,y),fill=MUT,width=int(6*s))
        card(d,x0,y-H*0.16,W*0.34 if W>=H else W*0.55,H*0.20,"Pay vendor","Invoice #1042 — $2,400",TEAL,s)
        cx=W*0.58; close=ease(p*2) if p<0.6 else 1-ease((p-0.6)/0.4)*0.85
        jaw=int(90*s*close)+int(14*s)
        for sgn in (-1,1):
            yy=y+sgn*jaw
            d.polygon([(cx-70*s,yy),(cx+70*s,yy),(cx+30*s,y+sgn*8*s),(cx-30*s,y+sgn*8*s)],fill=RED)
        d.ellipse((cx-16*s,y-16*s,cx+16*s,y+16*s),fill=INK)
        text(d,(cx,y+H*0.17),"HEMOSTAT",font(int(26*s)),RED,anchor="ma")
        if p>0.45:
            bx,by=W*0.70,H*0.62; bw,bh=W*0.20,H*0.09
            rrect(d,(bx,by,bx+bw,by+bh),int(16*s),TEAL if p>0.62 else CARD,TEAL,3)
            d.text((bx+bw/2,by+bh/2),"✓ Approved by Maria" if p>0.62 else "Approve",font=font(int(24*s)),fill=(255,255,255) if p>0.62 else TEAL,anchor="mm")
        if p>0.7:
            px=x0+(x1-x0)*ease((p-0.7)/0.3)
            d.ellipse((px-14*s,y-14*s,px+14*s,y+14*s),fill=TEAL)
    elif idx==3:
        steps=["Check bill","Manager approves","Pay vendor","Receipt"]
        n=len(steps)
        for i,st in enumerate(steps):
            if W>=H: x=W*0.06+i*(W*0.235); y=H*0.36; w=W*0.20; h=H*0.20
            else: x=W*0.14; y=H*0.22+i*H*0.13; w=W*0.72; h=H*0.095
            on=p*n>i
            rrect(d,(x,y,x+w,y+h),int(18*s),CARD if on else (238,236,230),TEAL if on else LINE,3 if on else 2)
            text(d,(x+w/2,y+h/2),st,font(int(27*s)),INK if on else MUT,anchor="mm",maxw=w-20*s)
            if i<n-1 and on:
                if W>=H: d.text((x+w+W*0.017,y+h/2),"→",font=font(int(36*s)),fill=TEAL,anchor="mm")
                else: d.text((x+w/2,y+h+H*0.017),"↓",font=font(int(32*s)),fill=TEAL,anchor="mm")
        if p>0.55:
            y=H*0.66 if W>=H else H*0.76
            rrect(d,(W*0.06,y,W*0.94,y+H*0.10),int(16*s),(253,243,226),AMBER,2)
            text(d,(W*0.09,y+H*0.028),"If the bill does not match → notify manager. No payment goes out.",font(int(25*s),False),INK,maxw=W*0.82)
    elif idx==4:
        job_cards()
        if 0.3<p<0.55:
            d.rectangle((0,0,W,H),fill=(12,12,16,235))
            text(d,(W/2,H*0.45),"⚡  Computer crashed",font(int(42*s)),(255,255,255),anchor="ma")
        elif p>=0.55:
            bx,by=W*0.06,H*0.62; bw=W*0.55 if W>=H else W*0.84
            rrect(d,(bx,by,bx+bw,by+H*0.11),int(16*s),(230,245,240),TEAL,3)
            text(d,(bx+24*s,by+H*0.03),"✓ Payment already sent — not sent again",font(int(27*s)),TEAL,maxw=bw-40*s)
    elif idx==5:
        x,y,w,h=W*0.24,H*0.21,W*0.52,H*0.56
        if W<H: x,w=W*0.08,W*0.84; h=H*0.52
        rrect(d,(x,y,x+w,y+h),int(14*s),CARD,LINE,2)
        text(d,(x+w/2,y+24*s),"RECEIPT",font(int(30*s)),INK,anchor="ma")
        lines=[("✓","Vendor paid once",TEAL),("✓","Approved by Maria",TEAL),
               ("—","Customer notice skipped",MUT),("✓","Robot job completed",TEAL),
               ("✓","No duplicate payment",TEAL)]
        for i,(m,l,c) in enumerate(lines):
            if p*len(lines)>i:
                yy=y+90*s+i*(h-120*s)/len(lines)
                text(d,(x+36*s,yy),m,font(int(28*s)),c)
                text(d,(x+80*s,yy),l,font(int(27*s),False),INK,maxw=w-110*s)
    else:
        job_cards(slide=1)
        text(d,(W/2,H*0.66),"AI does the legwork. You keep the final say.",font(int(38*s)),INK,anchor="ma",maxw=W*0.9)
    # captions
    cap=next((c for a,b,c in caps if a<=t<b),caps[-1][2])
    f=font(int(27*s),False); lines=wrap(d,cap,f,W*0.86)
    bh=len(lines)*int(36*s)+int(24*s); by=H-bh-H*0.03
    rrect(d,(W*0.05,by,W*0.95,by+bh),int(14*s),(20,22,26,225))
    for i,l in enumerate(lines):
        d.text((W/2,by+int(12*s)+i*int(36*s)),l,font=f,fill=(255,255,255),anchor="ma")
    # progress
    total=table[-1][1]
    d.rectangle((0,H-6,W*t/total,H),fill=RED)
    return img

def music(path,dur):
    sr=44100; chords=[(220,261.6,329.6),(174.6,220,261.6),(261.6,329.6,392),(196,246.9,293.7)]
    clicks={24.0,65.0} if dur>40 else {12.0,28.0}
    with wave.open(path,"wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        frames=bytearray()
        for n in range(int(sr*dur)):
            tt=n/sr; ch=chords[int(tt//4)%4]
            v=sum(math.sin(2*math.pi*f*tt) for f in ch)/3*0.10
            v+=math.sin(2*math.pi*ch[0]/2*tt)*0.05
            fade=min(1,tt/1.5,(dur-tt)/2)
            for c in clicks:
                if 0<=tt-c<0.07: v+=math.sin(2*math.pi*1800*(tt-c))*0.25*(1-(tt-c)/0.07)
            s16=int(max(-1,min(1,v*fade))*32767)
            frames+=struct.pack("<hh",s16,s16)
        wf.writeframes(bytes(frames))

def render(mode,W,H,out,fps=24):
    dur=(HERO if mode=="hero" else CUT)[-1][1]
    wav=f"/tmp/music-{mode}.wav"; music(wav,dur)
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),
         "-i","-","-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",
         "-c:a","aac","-b:a","128k","-shortest",out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i in range(int(dur*fps)):
        proc.stdin.write(draw_frame(i/fps,mode,W,H).tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode: raise SystemExit(f"ffmpeg failed {out}")

if __name__=="__main__":
    import os
    os.makedirs("out",exist_ok=True)
    if len(sys.argv)>1 and sys.argv[1]=="framehash":
        for tt in (5.0,20.0,35.0,60.0):
            a=draw_frame(tt,"hero",1280,720).tobytes(); b=draw_frame(tt,"hero",1280,720).tobytes()
            print(tt,hashlib.sha256(a).hexdigest(),a==b)
    else:
        render("hero",1280,720,"out/hemostat-hero-16x9.mp4")
        render("hero",720,1280,"out/hemostat-hero-9x16.mp4")
        render("cut",1280,720,"out/hemostat-cut30-16x9.mp4")
        render("cut",720,1280,"out/hemostat-cut30-9x16.mp4")
        print("done")
