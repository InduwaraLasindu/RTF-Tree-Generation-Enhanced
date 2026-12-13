"""Geometry v2: species-aware voxel skeletons. Pure Python, deterministic, no game dependencies.
The legacy generator provides the block-state, NBT and validation primitives.
All positions are relative to a single ground anchor. The preview is not a game render.
"""
import math
import random
from generate import Tree, line, seed_for, signature, validate, encode

TIERS = [
    ("bush", 20, 2, 4), ("young", 30, 4, 7), ("small", 35, 7, 12),
    ("medium", 45, 12, 19), ("large", 35, 18, 26),
    ("old_growth", 20, 24, 34), ("deadfall", 10, 7, 17), ("rare", 5, 20, 31),
]
# crown spread, crown depth, branch origin, trunk thickness scale, crown style
SHAPES = {
    "round": (.34, .81, .40, 1.0, "broad"),
    "slender": (.20, 1.20, .49, .60, "broad"),
    "wide": (.47, .66, .32, 1.50, "broad"),
    "conifer": (.30, .68, .23, .75, "conifer"),
    "redwood": (.23, .79, .44, 1.55, "conifer"),
    "tropical": (.38, .61, .56, 1.25, "broad"),
    "savanna": (.47, .43, .40, .85, "broad"),
    "mangrove": (.38, .70, .45, 1.10, "broad"),
    "blossom": (.37, .79, .37, .90, "broad"),
    "willow": (.40, .76, .36, 1.15, "willow"),
    "palm": (.30, .35, .88, .40, "palm"),
    "baobab": (.37, .53, .62, 2.30, "broad"),
    "dead": (.29, .0, .32, 1.0, "dead"),
}
LOG, LEAF = "minecraft:oak_log", "minecraft:oak_leaves"

def point(x,y,z):
    return (max(-14,min(14,round(x))), max(0,min(38,round(y))), max(-14,min(14,round(z))))

def polar(p, angle, radius, rise):
    return point(p[0]+math.cos(angle)*radius,p[1]+rise,p[2]+math.sin(angle)*radius)

def curve(tree, a, control, b, start_width=0., end_width=0.):
    """Quadratic centerline, connected voxel steps, and tapered log cross-sections.
    No disconnected diagonal logs. Widths are radial block distances."""
    n=max(4, int(sum(abs(a[i]-b[i]) for i in range(3))*2))
    path=[a]
    for j in range(1,n+1):
        f=j/n
        p=point(*[(1-f)**2*a[i]+2*(1-f)*f*control[i]+f*f*b[i] for i in range(3)])
        path.extend(line(path[-1],p)[1:])
    for i,p in enumerate(path):
        t=i/max(1,len(path)-1)
        radius=start_width*(1-t)+end_width*t
        prev=path[max(0,i-1)];nxt=path[min(len(path)-1,i+1)]
        axis=max(range(3),key=lambda k:abs(nxt[k]-prev[k])) if prev!=nxt else 1
        tree.wood_at(p,"xyz"[axis])
        # Cross-section perpendicular to the dominant segment axis. Anchor at y=0 remains unique.
        if p[1]<2: continue
        others=[k for k in range(3) if k!=axis]
        reach=int(radius)
        for d1 in range(-reach,reach+1):
            for d2 in range(-reach,reach+1):
                if d1*d1+d2*d2>radius*radius:continue
                q=list(p);q[others[0]]+=d1;q[others[1]]+=d2
                if q[1]>=1 and max(abs(q[0]),abs(q[2]))<=14:tree.wood_at(tuple(q),"xyz"[axis])
    return path

def clump(tree,center,radius,depth,angle,seed):
    """Overlapping lobes rather than a single smooth sphere."""
    r=tree.r
    radius=max(1.3,min(4.6,radius))
    tree.foliage(center,radius,max(1.05,radius*depth),radius*r.uniform(.80,1.10),.96)
    for k in range(r.randint(2,4)):
        a=angle+k*2.39996+r.uniform(-.35,.35)
        tip=polar(center,a,radius*r.uniform(.45,.80),r.uniform(-.65,.75)*radius*depth)
        # Twig connects each major lobe. Avoid long woodless canopies that decay.
        curve(tree,center,point((center[0]+tip[0])/2,max(center[1],tip[1]),(center[2]+tip[2])/2),tip)
        q=radius*r.uniform(.48,.72)
        tree.foliage(tip,max(1.1,q),max(1.1,q*depth),max(1.1,q*r.uniform(.8,1.2)),.95)

def variant(shape, index, attempt=0):
    if shape not in SHAPES or not 0<=index<200:raise ValueError((shape,index))
    offset=0
    for tier,count,low,high in TIERS:
        if index<offset+count:break
        offset+=count
    r=random.Random(seed_for("geometry-v2",shape,index,attempt))
    spread,depth,origin,width,style=SHAPES[shape]
    t=Tree(LOG,None if shape=="dead" else LEAF,r,shape)
    h=r.randint(low,high)
    if shape in ("conifer","redwood","slender"):h=min(35,round(h*1.12))
    if shape in ("wide","baobab","savanna"):h=max(3,round(h*.86))
    phase=r.uniform(0,math.tau)
    if tier=="deadfall":
        if index%4<2:
            end=point(r.randint(5,min(13,max(5,h))),r.randint(1,3),r.randint(-3,3))
            p=curve(t,(0,0,0),(end[0]//2,1,end[2]//2),end,1.1 if h>12 else 0)
            for k in range(2,5):
                a=p[len(p)*k//5];b=polar(a,phase+k*2.4,r.randint(1,3),r.randint(1,4))
                curve(t,a,polar(a,phase+k*2.4,1,1),b)
                if index%4==1 and shape!="dead":t.foliage(b,1.6,1.2,1.6)
        else:
            end=polar((0,0,0),phase,r.randint(0,2),max(3,h//2))
            p=curve(t,(0,0,0),(0,h//4,0),end,1.3 if h>12 else 0)
            for k in range(1,4):
                a=p[len(p)*k//4];b=polar(a,phase+k*2.4,r.randint(1,3),r.randint(1,3))
                curve(t,a,polar(a,phase+k*2.4,1,0),b)
        return tier,t.finish()
    lean=0 if tier=="bush" else r.uniform(0,min(5,h*.23))
    if style=="palm":lean=r.uniform(0,min(6,h*.32))
    if shape=="savanna":lean=max(1,lean)
    top=polar((0,0,0),phase,lean,h)
    elbow=polar((0,0,0),phase+r.uniform(-.8,.8),lean*r.uniform(-.4,.5),h*.55)
    rad=min(3.3,max(0,(h-7)*.075*width))
    if shape=="baobab" and h>=12:rad=max(2.3,rad)
    path=curve(t,(0,0,0),elbow,top,rad,.0)
    def at(y):return min(path,key=lambda p:abs(p[1]-y))
    if tier=="bush":
        if shape=="dead":
            for j in range(3):curve(t,at(1),at(1),polar(at(1),phase+j*2.4,1,1))
        else:
            for j in range(r.randint(3,5)):
                a=at(1);b=polar(a,phase+j*2.4,r.uniform(.8,2),r.uniform(.4,1.6))
                curve(t,a,a,b);clump(t,b,r.uniform(1.2,1.8),.8,phase+j,index)
            t.foliage(top,1.7,1.5,1.7)
        return tier,t.finish()
    if h>=9:
        # Buttress roots rise into the trunk and meet ground at y=1; RTF terrain adapter must ground them.
        for j in range(r.randint(3,6)):
            a=at(max(2,round(h*.16)));angle=phase+j*math.tau/5+r.uniform(-.27,.27)
            reach=r.uniform(2,5) if shape in ("tropical","mangrove","wide","baobab") else r.uniform(1.2,3)
            end=polar((0,1,0),angle,reach,0)
            mid=polar((0,1,0),angle,reach*.45,max(1,a[1]*.35))
            curve(t,a,mid,end,min(1.45,rad*.7),0)
    if style=="conifer":
        # Uneven whorls, drooping then lifting branch tips, narrow terminal spire.
        start=max(2,round(h*origin));step=max(2,h//9)
        for y in range(start,h,step):
            a=at(y);relative=(h-y)/max(1,h-start)
            length=max(1.4,h*spread*relative*r.uniform(.7,1.05))
            whorl=r.randint(3,6);rotate=r.uniform(0,math.tau)
            for j in range(whorl):
                angle=rotate+j*math.tau/whorl+r.uniform(-.22,.22)
                end=polar(a,angle,length*r.uniform(.65,1.18),r.uniform(-.5,1.1))
                mid=polar(a,angle,length*.55,-.6)
                curve(t,a,mid,end,.9 if h>20 and y<.6*h else 0)
                for f in (.5,1.):
                    p=polar(a,angle,length*f,max(0,(end[1]-a[1])*f))
                    t.foliage(p,max(1.15,length*.26),max(1.15,length*.22),max(1.15,length*.26),.96)
        t.foliage(top,1.4,2.1,1.4)
    elif style=="palm":
        for j in range(r.randint(5,9)):
            angle=phase+j*2.39996
            reach=min(7,max(2,h*.29*r.uniform(.8,1.2)))
            mid=polar(top,angle,reach*.48,1.3);end=polar(top,angle,reach,-max(1,reach*.45))
            for p in curve(t,top,mid,end):t.foliage(p,1.2,1.1,1.2)
    else:
        # Main limbs alternate heights and azimuths, secondary forks give silhouette detail.
        count=max(3,min(11,round(h/3)+r.randint(1,4)))
        for j in range(count):
            f=origin+(j/max(1,count-1))*(.89-origin)+r.uniform(-.10,.08)
            a=at(max(2,min(h-1,round(h*f))))
            angle=phase+j*2.39996+r.uniform(-.45,.45)
            reach=min(10,max(1.8,h*spread*r.uniform(.63,1.14)*(1-.25*j/count)))
            rise=r.uniform(.10,.45)*reach if shape in ("savanna","tropical","baobab") else r.uniform(.35,.85)*reach
            b=polar(a,angle,reach,rise);mid=polar(a,angle+r.uniform(-.22,.22),reach*.50,rise*.24)
            main=curve(t,a,mid,b,min(1.65,rad*.70),0)
            if style=="dead":continue
            size=min(4.1,max(1.55,h*.17*r.uniform(.82,1.21)))
            clump(t,b,size,depth,angle,index)
            if h>=9:
                for k in range(r.randint(1,3)):
                    anchor=main[max(0,len(main)-1-(k+1)*len(main)//4)]
                    theta=angle+r.choice([-1,1])*r.uniform(.55,1.45)
                    end=polar(anchor,theta,reach*r.uniform(.30,.60),r.uniform(.15,.50)*reach)
                    curve(t,anchor,polar(anchor,theta,reach*.23,0),end,min(.9,rad*.4))
                    clump(t,end,size*r.uniform(.55,.77),depth,theta,index)
            if style=="willow":
                # Drooping branchlets keep long foliage curtains connected to living wood.
                for k in range(r.randint(2,4)):
                    theta=angle+k*2.4
                    out=polar(b,theta,r.uniform(.8,2.6),.2)
                    end=polar(out,theta,r.uniform(.1,1.4),-min(b[1]-2,r.uniform(2,h*.29+2)))
                    for p in curve(t,b,out,end):
                        t.foliage(p,1.35,1.6,1.35,.94)
        if style!="dead":clump(t,top,min(4.3,max(1.8,h*.17)),depth,phase,index)
    return tier,t.finish()

def build_shape(shape):
    """Yield 200 rotation/mirror-distinct, validated structures. No missing index fallback."""
    seen=set()
    for i in range(200):
        for attempt in range(24):
            tier,b=variant(shape,i,attempt)
            try:
                raw=encode(b);dims=validate(b,LOG,LEAF,raw)
                sig=signature(b,LOG,LEAF)
                if sig in seen:continue
            except AssertionError:
                continue
            seen.add(sig)
            yield i,tier,b,raw,dims,sig
            break
        else:raise RuntimeError(f"Could not generate valid unique {shape}/{i}")
