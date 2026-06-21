#!/usr/bin/env python3
"""Regenerate BinKode PWA icons. Requires Pillow:  pip install pillow
Run:  python3 make-icons.py   -> writes icon-192.png, icon-512.png, icon-512-maskable.png
The art is a small binary fork-tree on the navy board, with the red marble
having dropped down a highlighted (blue) path — matching the game's look.
"""
from PIL import Image, ImageDraw
import math

NAVY=(14,27,46); NAVY2=(26,47,77); RAIL=(159,179,207)
BLUE=(31,111,196); RED=(255,59,48); WHITE=(255,255,255)

def radial_bg(size):
    img=Image.new("RGB",(size,size),NAVY)
    px=img.load()
    cx,cy=size*0.5,size*0.3
    maxd=math.hypot(size,size)
    for y in range(size):
        for x in range(size):
            d=math.hypot(x-cx,y-cy)/maxd
            t=max(0,1-d*1.6)
            px[x,y]=(int(NAVY[0]+(NAVY2[0]-NAVY[0])*t),
                     int(NAVY[1]+(NAVY2[1]-NAVY[1])*t),
                     int(NAVY[2]+(NAVY2[2]-NAVY[2])*t))
    return img

def draw_tree(d, size, pad, leaf_y, top_y):
    W=size; n=8
    cx=lambda lo,hi: pad + (lo+hi+1)/2/n*(W-2*pad)
    rowh=(leaf_y-top_y)/3
    taken=[1,0,1]                       # a nice diagonal path
    level=[(0,n-1)]; onpath={(0,n-1)}; pts=[(cx(0,n-1),top_y)]
    for depth in range(3):
        y=top_y+depth*rowh; cy2=top_y+(depth+1)*rowh; nxt=[]; nexton=set()
        for (a,bb) in level:
            mid=(a+bb+1)//2
            xL=cx(a,mid-1); xR=cx(mid,bb); xN=cx(a,bb)
            on=(a,bb) in onpath; goR= taken[depth]==1
            d.line([(xN,y),(xL,cy2)], fill=(BLUE if (on and not goR) else RAIL),
                   width=(11 if (on and not goR) else 4))
            d.line([(xN,y),(xR,cy2)], fill=(BLUE if (on and goR) else RAIL),
                   width=(11 if (on and goR) else 4))
            if on and not goR: nexton.add((a,mid-1))
            if on and goR: nexton.add((mid,bb))
            nxt+=[(a,mid-1),(mid,bb)]
        level=nxt; onpath=nexton
        onp=list(onpath)
        if onp:
            a,bb=onp[0]; pts.append((cx(a,bb), cy2))
    ex,ey=pts[-1]; r=size*0.075
    d.ellipse([ex-r,ey-r,ex+r,ey+r], fill=RED, outline=WHITE, width=max(2,int(size*0.012)))

def make(size, maskable=False):
    img=radial_bg(size); d=ImageDraw.Draw(img)
    inset = size*0.16 if maskable else size*0.10   # maskable keeps art in safe zone
    draw_tree(d, size, pad=inset, leaf_y=size-inset, top_y=inset*1.3)
    return img

if __name__=="__main__":
    make(192).save("icon-192.png")
    make(512).save("icon-512.png")
    make(512, maskable=True).save("icon-512-maskable.png")
    print("wrote icon-192.png, icon-512.png, icon-512-maskable.png")
