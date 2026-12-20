"""West grounds | running oval, football, grandstands and hard courts.

The site is registered to IMG_5460 via core.P. The playing lines, structures
and hardware are separate batches to allow later survey corrections.
"""
from core import *

_RUN = '#e6b8ab'             # worn paint on red granulate
_WHITE = '#f3eee6'
_SOCK = '#d3c3ab'
_BLUE = '#9caece'
_PINK = '#dab5a8'
_RED = '#ad302f'
_COURT = '#b24d41'
_CX, _CY = P(316.5,895)
_RR = 36.5
_LEN = (400-2*pi*(_RR+.30))*.5
_FLOOR = .142


def _rect(x,y,w,d,z,m):
    a,b = w/2,d/2
    face(((x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)),m)


def _mark(x,y,w,d,z,t=.095,m=_WHITE):
    for s in (-1,1):
        _rect(x+s*w/2,y,t,d+t,z,m)
        _rect(x,y+s*d/2,w-t,t,z,m)


def _curve(x,y,r,z,w=.09,m=_WHITE,a=0,b=tau,n=72):
    ring = []
    for i in range(n+1):
        t = a+(b-a)*i/n
        for d in (r-w*.5,r+w*.5):
            ring.append((x+d*cos(t),y+d*sin(t),z))
    put(ring,[(j,j+1,j+3,j+2) for j in range(0,2*n,2)],m)


def _disk(x,y,r,z,m,n=36):
    face([(x+u*r,y+v*r,z) for u,v in circ(n)],m)


def _goal(x,y,orientation,small=False):
    # +1 faces north (south goal); -1 north end; +/-2 at side-lines.
    width,high,deep = (3.,2.,1.16) if small else (7.32,2.44,1.96)
    z0 = _FLOOR+.024; h=width*.5
    def p(u,v,w):
        if orientation==1: return x+u,y-v,z0+w
        if orientation==-1: return x-u,y+v,z0+w
        if orientation==2: return x-v,y+u,z0+w
        return x+v,y-u,z0+w
    def bar(a,b,r=.035): beam(p(*a),p(*b),r,'white',8)
    radius = .044 if small else .06
    for u in (-h,h):
        bar((u,0,0),(u,0,high),radius)
        bar((u,0,0),(u,deep,0))
        bar((u,deep,0),(u,deep*.61,high))
        bar((u,0,high),(u,deep*.61,high))
    bar((-h,0,high),(h,0,high),radius)
    bar((-h,deep,0),(h,deep,0))
    bar((-h,deep*.61,high),(h,deep*.61,high),.024)
    # Each cord is a slender double-sided strip. The net leans back and
    # hangs slightly in the middle rather than forming a solid rectangle.
    wn,hn,dn = round(width/.132),round(high/.132),round(deep/.132)
    def net(u,v):
        return p(u*h,(1-.39*v+.073*sin(pi*v)*(1-u*u))*deep,high*v)
    for i in range(wn+1):
        u=2*i/wn-1; r=.0037/h
        for j in range(4):
            a,b=j/4,(j+1)/4
            face((net(u-r,a),net(u+r,a),net(u+r,b),net(u-r,b)),_SOCK)
        face((p((u-r)*h,0,high),p((u+r)*h,0,high),net(u+r,1),net(u-r,1)),_SOCK)
    for i in range(1,hn+1):
        v=i/hn; e=.0035/high
        for j in range(6):
            a,b=j/3-1,(j+1)/3-1
            face((net(a,v-e),net(a,v+e),net(b,v+e),net(b,v-e)),_SOCK)
        for u in (-1,1):
            face((p(u*h,0,v*high-.0035),p(u*h,0,v*high+.0035),net(u,v+e),net(u,v-e)),_SOCK)
    for j in range(1,dn):
        d = j/dn*deep
        for u in (-h,h):
            face((p(u,d-.003,0),p(u,d+.003,0),p(u,d*.61+.003,high),p(u,d*.61-.003,high)),_SOCK)
        face((p(-h,d*.61-.003,high),p(h,d*.61-.003,high),
              p(h,d*.61+.003,high),p(-h,d*.61+.003,high)),_SOCK)


def _football():
    group('足球场 · 双色草皮')
    x,y = _CX,_CY
    z = _FLOOR
    # 28 transverse mowing bands; centre and end line colours from 117.9s.
    block(x,y,.082,69.5,108,z-.082,'turf')
    for i in range(28):
        _rect(x,y+(i-13.5)*108/28,69.5,108/28,z+.002,'turf2' if i%2 else 'turf')
    group('足球场 · 边线 / 禁区 / 弧线')
    z += .009
    _mark(x,y,68,105,z,.113)
    _curve(x,y,9.15,z,.107)
    _disk(x,y,.166,z+.002,_WHITE)
    _rect(x,y,68,.108,z+.001,_WHITE)
    for sign in (-1,1):
        line = y+52.5*sign
        for depth,width in ((16.5,40.32),(5.5,18.32)):
            for side in (-1,1):
                _rect(x+width*.5*side,line-sign*depth*.5,.108,depth,z+.001,_WHITE)
            _rect(x,line-sign*depth,width+.108,.108,z+.002,_WHITE)
        kick = line-sign*11
        _disk(x,kick,.132,z,_WHITE)
        alpha = acos(5.5/9.15); a=-sign*pi/2
        _curve(x,kick,9.15,z,.108,_WHITE,a-alpha,a+alpha,30)
        for side in (-1,1):
            a=atan2(-sign,-side)
            _curve(x+34*side,line,1,z,.1,_WHITE,a-pi/4,a+pi/4,12)
    group('足球场 · 龙门与球网')
    for sign in (-1,1):
        _goal(x,y+sign*52.5,-sign)
        for off in (-26.,26.):
            _goal(x+33.85*sign,y+off,-2*sign,True)
    group('操场 · 旗台')
    fx=x-34.72
    block(fx,y,.131,2.49,3.32,.24,'granite')
    block(fx,y,.371,2.04,2.95,.16,'sill')
    cyl(fx,y,6.531,.109,12,'steel',12,.058)
    sphere(fx,y,12.542,.097,.097,.097,'gold')
    for side in (-1,1):
        for i in range(2):
            block(fx,y+side*(1.82+i*.27),.132,1.1,.27,.22-i*.11,'concrete')


def _oval():
    group('田径场 · 塑胶与投掷区')
    x,y = _CX,_CY
    half = _LEN/2
    # Locate extents independently of the running line: the red apron also
    # runs all the way to the north terrace and west grandstand.
    corners=[(174,651),(464,651),(464,1124),(455,1134),(176,1134)]
    poly([P(*p) for p in corners],.075,.051,'track')
    for sign in (-1,1):
        anchor = x+sign*1.25
        end = y-54.79
        pts=[(anchor,end)]
        for j in range(24):
            angle=.04+.73*j/23
            pts.append((anchor+sign*25.1*cos(angle),end-16.9*sin(angle)))
        pts.extend(((x+sign*9.5,end-17.36),(x+sign*4.26,end-16.57)))
        poly(pts,.129,0,'#dcae7d')
        cx = x+sign*24.7
        _disk(cx,end-.22,1.17,.132,'concrete')
        _curve(cx,end-.22,1.067,.134,.066,_WHITE)
        by=y+sign*45.4
        _rect(x+51.14,by,3.04,8.67,.131,'#d2a781')
        _mark(x+51.14,by,3.04,8.67,.132,.09,'#ac6e4b')
        _rect(x+51.14,by-sign*6.1,1.3,.3,.132,_WHITE)
        for s in (-1,1):
            _rect(x+51.14+.61*s,by-sign*19.4,.053,30.,.131,_RUN)
    group('田径场 · 400米八道与错位起跑线')
    for lane in range(9):
        radius = _RR+lane*1.22
        for sign in (-1,1):
            a = 0 if sign==1 else pi
            _curve(x,y+sign*half,radius,.134,.059,_RUN,a,a+pi,110)
            _rect(x+sign*radius,y,.059,_LEN,.134,_RUN)
    # Drain covers follow the inner edge, with dark expansion joints.
    for sign in (-1,1):
        a=0 if sign==1 else pi
        _curve(x,y+sign*half,_RR-.112,.133,.137,'#a6483d',a,a+pi,110)
        _rect(x+sign*(_RR-.112),y,.137,_LEN,.133,'#a6483d')
        for idx in range(155):
            q = a+idx*pi/155
            x1 = x+(_RR-.112)*cos(q); y1=y+sign*half+(_RR-.112)*sin(q)
            _rect(x1,y1,.075,.075,.135,'#71332c')
        for idx in range(110):
            _rect(x+sign*(_RR-.112),y+_LEN*(idx/110-.5),.075,.075,.135,'#71332c')
    for i in range(8):
        r = _RR+i*1.22
        # Stagger marks for the curve and full-lap starts.
        for dist in (pi,tau):
            theta=pi+dist*max(i*1.22-.1,0)/(r+.2)
            c,s=cos(theta),sin(theta)
            box(x+(r+.61)*c,y-half+(r+.61)*s,.137,1.205,.069,.003,_WHITE,theta)
        for j in range(3):
            for sign in (-1,1):
                _rect(x+sign*(r+.105),y+(j-1)*27+sign*i*.5,.21,.08,.136,'#d7ac6e')
    # Start / finish hatches in the west home straight.
    for j in range(5):
        _rect(x-_RR-4.88,y-half+1.9+j*.675,9.79,.045,.136,_RUN)
    for i in range(9):
        r = _RR+i*1.22
        _rect(x-r,y+half+7.85,.058,15.73,.134,_RUN)
    _rect(x-_RR-4.88,y+100.-half,9.79,.06,.136,_RUN)
    # Low padded hurdle units along the back straight.
    for j in range(4):
        xx,yy = x+50.13,y+(j-1.5)*5.0
        block(xx,yy,.13,1.08,2.32,.12,'steel')
        block(xx,yy,.25,1.11,2.34,.29,'#829bad')
        block(xx,yy,.54,1.13,2.38,.047,'white')


def _rail(p,q,z,h=.94,m='white',spacing=1.74,bars=False):
    x,y=p; a,b=q
    n=max(1,ceil(hypot(a-x,b-y)/spacing))
    for i in range(n+1):
        cyl(x+(a-x)*i/n,y+(b-y)*i/n,z+h*.5,.032,h,m,6)
    for level in (.40,1.):
        beam((x,y,z+h*level),(a,b,z+h*level),.028,m,6)
    if bars:
        cnt=ceil(hypot(a-x,b-y)/.21)
        for i in range(cnt):
            box(x+(a-x)*i/cnt,y+(b-y)*i/cnt,z+h*.515,.022,.022,h*.95,m)


def _canopy(x,y,z,w,d,index):
    # Six nearly square hipped bays; white ribs and projecting rolled fascia.
    group('主看台 · 罩棚 %02d'%(index+1))
    block(x,y,z-.36,w,d,.37,'white')
    block(x,y,z-.21,w+.08,d+.07,.075,'steel')
    h = 3.32
    w2,d2 = w/2,d/2; cap=.72
    peak = [(x+i*cap,y+j*cap,z+h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    base = [(x+i*w2,y+j*d2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for j in range(4):
        a,b = base[j],base[(j+1)%4]; q,p=peak[j],peak[(j+1)%4]
        face((a,b,p,q),'#c32831')
        beam(a,q,.162,'white',8)
        beam(a,b,.127,'white',8)
        # Crisp horizontal folded sheet laps and raised aluminium seams.
        av,bv,pv,qv=map(Vector,(a,b,p,q))
        for l in range(1,22):
            k=l/22
            beam(av.lerp(qv,k),bv.lerp(pv,k),.021,'#922433',4)
        for l in range(1,10):
            k=l/10
            beam(av.lerp(bv,k),qv.lerp(pv,k),.019,'#d04b4a',4)
    block(x,y,z+h,1.63,1.63,.17,'cream')
    block(x,y,z+h+.17,1.29,1.29,.069,'#b88671')
    for edge in (-1,1):
        sx = x-w2+1.28; sy=y+edge*(d2-.45)
        block(sx,sy,9.3,.47,.56,z-9.35,'white')
        if edge<0 or index==5:
            for rail in (-.36,.36):
                beam((sx,sy+rail,z-1.23),(x+w2-.2,sy+rail,z-.48),.08,'white')
                beam((sx,sy+rail,z-.46),(x+w2-.2,sy+rail,z-.46),.07,'white')
                for l in range(8):
                    k=l/8
                    p0=sx+(w-1.48)*k;p1=sx+(w-1.48)*(k+.125)
                    beam((p0,sy+rail,z-1.23+.75*k),(p1,sy+rail,z-.46),.046,'white',6)
            beam((sx,sy,9.93),(sx+5.96,sy,z-.9),.134,'white')


def _grandstands():
    group('主看台 · 红砖基座与内廊')
    x0,x1 = X(124),X(181)
    y = _CY; length = S(402)
    top = 3.15; width=x1-x0
    block((x0+x1)/2,y,.04,width,length,top-.04,'brick')
    block((x0+x1)/2,y,top,width+.32,length+.27,.26,'white')
    block((x0+x1)/2,y,top+.26,width+.23,length+.24,.061,'concrete')
    for idx in range(26):
        yy=y+length*((idx+.5)/26-.5)
        for x,side in ((x0,-1),(x1,1)):
            if idx%3==1:
                block(x+.019*side,yy,.13,.071,1.98,2.52,'dark')
                for k in (-1,1):
                    block(x+.067*side,yy+.49*k,.18,.035,.914,2.37,'#63292a')
                    block(x+.097*side,yy+.49*k,1.51,.026,.78,.87,'glass')
                block(x+.212*side,yy,2.68,.53,2.4,.108,'sill')
            else:
                block(x+.027*side,yy,1.64,.076,2.17,1.019,'glass1')
                block(x+.086*side,yy,1.56,.18,2.28,.09,'sill')
                for k in range(4):
                    block(x+.079*side,yy+(k-1.5)*.724,1.64,.037,.056,1.02,'frame')
            block(x+.061*side,yy-length/52,.085,.19,.42,3.03,'brick')
    for sign in (-1,1):
        _rail((x1+.02,y+sign*1.1),(x1+.02,y+sign*(length/2-.1)),top+.32,bars=True)
    # Raked bleachers with intervening aisles and a central red review bay.
    group('主看台 · 台阶与分区色带')
    pitch=.88; rise=.36; rows=17; run=rows*pitch
    xfront=x1-2.54
    cuts=[-.5,-.316,-.119,.119,.316,.5]
    colors=[_PINK,_BLUE,_RED,_BLUE,_PINK]
    elev=top+.32
    for j in range(rows):
        x=xfront-(j+.5)*pitch
        z=elev+rise*(j+1)
        block(x,y,elev-.04,pitch,length,z-elev+.04,'concrete')
        for k,color in enumerate(colors):
            lo=cuts[k]*length;hi=cuts[k+1]*length
            yy=y+(lo+hi)/2; span=hi-lo-1.52
            block(x,yy,z,pitch-.01,span,.051,color)
            block(x+pitch*.5,yy,z-rise,.043,span,rise+.035,color)
            block(x+.38,yy,z+.051,.072,span,.009,'sill')
            if j%4==0:
                for seat in range(1,ceil(span/.54)):
                    _rect(x-.065,yy-span/2+seat*.54,.56,.017,z+.054,'#998e8d')
        for cut in cuts:
            yy=y+cut*(length-1.1)
            block(x+.60,yy,z-rise+.06,pitch/2,1.06,rise/2,'white')
    xx=xfront-run
    block((x0+xx)/2,y,elev,xx-x0,length,rows*rise,'brick')
    block((x0+xx)/2,y,elev+rows*rise,xx-x0+.14,length,.17,'white')
    for sign in (-1,1):
        yy=y+sign*length*.5
        beam((xfront,yy,elev+1.16),(xx,yy,elev+rows*rise+1.16),.049,'white')
        for j in range(rows):
            cyl(xfront-pitch*(j+.5),yy,elev+(j+1)*rise+.5,.029,1.0,'white',7)
        _rail((x0,y+sign*length*.5),(xx,y+sign*length*.5),elev+rows*rise+.17)
    _rail((x0,y-length*.5),(x0,y+length*.5),elev+rows*rise+.17,bars=True)
    # The west wall is visible from the road.
    for j in range(28):
        yy=y+length*((j+.5)/28-.5)
        block(x0-.065,yy-length/56,elev,.2,.404,rows*rise,'brick')
        block(x0-.062,yy,elev+2.56,.162,3.53,1.76,'cream')
        block(x0-.155,yy,elev+2.67,.064,3.31,1.54,'glass')
        for u in (-1,0,1):
            block(x0-.20,yy+u*.81,elev+2.67,.046,.056,1.54,'frame')
    group('主看台 · 主席台与通道')
    block(x0+1.63,y,9.67,3.24,37.34,3.58,'brick')
    block(x0+1.63,y,13.24,3.46,37.48,.18,'sill')
    for s in (-1,1):
        block(x0+1.63+1.66*s,y,10.47,.10,34.78,1.48,'glass2')
        for k in range(24):
            block(x0+1.63+1.73*s,y+(k-11.5)*1.48,10.46,.07,.063,1.54,'frame')
    for k in range(18):
        block(x1-.37+.315*(k+.5),y,.115,.315,2.12,(18-k)*.185,'white')
    for s in (-1,1):
        beam((x1-.38,y+1.09*s,4.23),(x1+5.29,y+1.09*s,.909),.037,'steel')
        for k in range(7):
            cyl(x1-.36+.93*k,y+1.09*s,3.83-.55*k,.028,.90,'steel',6)
    for j in range(6):
        _canopy(X(148),y+(j-2.5)*S(44),14.28,S(47),S(44)-.046,j)
    # North open terrace.
    group('北看台 · 露天阶梯')
    left,right=X(184),X(444); w=right-left; x=(right+left)/2
    yn=Y(656)
    for j in range(9):
        yc=yn+j*.899; z=.83+j*.35
        block(x,yc,.077,w,.90,z-.077,'concrete')
        for i in range(3):
            xx = x+(i-1)*w/3
            block(xx,yc,z,w/3-1.36,.898,.054,'#d6bbae')
            block(xx,yc-.45,z-.345,w/3-1.36,.049,.364,'#d6bbae')
    _rail((left,yn+7.61),(right,yn+7.61),3.67,bars=True)
    for xx in (left,right):
        beam((xx,yn-.4,1.78),(xx,yn+7.64,4.68),.054,'white')
        for k in range(9):cyl(xx,yn+k*.899,1.32+k*.35,.036,.98,'white',6)
    # Dark side-on timing board at the north-east return.
    for xx in (-2.55,2.55):
        block(X(456)+xx,Y(652),.08,.38,.38,3.17,'steel')
    block(X(456),Y(652),2.02,7.21,.37,4.21,'dark')
    block(X(456),Y(652)-.21,2.17,6.88,.09,3.92,'#1b2024')


def _screen(pa,pb,h=3.68,base=.1,mesh='mesh',step=.115):
    # Thin welded wire is modelled as double-sided strips between thicker
    # support posts. It remains open to the view, including in shadows.
    x,y = pa; dx,dy=pb[0]-x,pb[1]-y
    dist = hypot(dx,dy); a=atan2(dy,dx)
    if dist<.03: return
    n = ceil(dist/3.08)
    for i in range(n+1):
        xx=x+i*dx/n; yy=y+i*dy/n
        cyl(xx,yy,base+h*.5,.061,h+.168,mesh,8)
        block(xx,yy,base-.029,.216,.216,.17,'concrete')
    for z in (.045,1.21,h):
        if z<=h:
            box(x+dx*.5,y+dy*.5,z+base,dist,.053,.051,mesh,a)
    # Slightly wider than physical wires to survive antialiasing at distance.
    def p(t,z):
        return (x+t*dx,y+t*dy,z+base)
    e = .0041
    nf,ng=ceil(dist/step),ceil(h/step)
    for i in range(1,nf):
        u=i/nf; w=e/dist
        face((p(u-w,0),p(u+w,0),p(u+w,h),p(u-w,h)),mesh)
    for i in range(1,ng):
        z=h*i/ng
        face((p(0,z-e),p(1,z-e),p(1,z+e),p(0,z+e)),mesh)


def _fence(points,h=3.68):
    for a,b in zip(points,points[1:]):
        _screen(P(*a),P(*b),h)


def _flood(x,y,az,height=19.,large=True):
    # Braced twin racks, with one or two rows of tilt-adjusted floodlights.
    c,s=cos(az),sin(az)
    def p(i,j,z):
        return (x+c*i-s*j,y+s*i+c*j,z)
    foot=.58 if large else .35
    block(x,y,.073,foot*1.6,foot*1.6,.37,'concrete')
    block(x,y,.443,foot*1.25,foot*1.25,.08,'steel')
    cyl(x,y,.5+height*.5,foot*.39,height,'steel',12,foot*.18)
    cyl(x,y,1.45,foot*.44,1.91,'#adada6',12,foot*.37)
    for ix in (-1,1):
        for iy in (-1,1):
            cyl(x+.47*ix*foot,y+.47*iy*foot,.55,.034,.09,'dark',6)
    rows = 2 if large else 1
    count = 5 if large else 3
    for j in range(rows):
        z=height-(rows-1-j)*1.01
        radius = .77*count*.5
        beam(p(0,-radius,z),p(0,radius,z),.068,'steel')
        for side in (-1,1):
            beam(p(0,0,z-1.34),p(0,side*radius*.8,z),.039,'steel')
        for k in range(count):
            offset=.769*(k-(count-1)/2)
            b=p(.11,offset,z+.14); t=p(.36,offset,z-.034)
            beam(b,t,.289,'dark',12)
            beam(t,p(.389,offset,z-.053),.269,'lamp',12)
            for edge in (-1,1):
                beam(p(0,offset+edge*.301,z),p(.231,offset+edge*.301,z+.057),.023,'steel')


def _rim(x,y,z,s):
    # One freestanding basket with forward cantilever, pale backboard, bent
    # support stays, padded post, rim, throat and tapered white cord net.
    q = y+1.62*s; b = y-1.20*s
    block(x,q,z,.867,1.33,.33,'mesh')
    block(x,q,z+.33,.796,1.19,.167,'#315647')
    block(x,q,z+.45,.264,.318,2.16,'mesh')
    block(x,q-.10*s,z+.63,.35,.355,1.26,'#28604d')
    beam((x,q,z+1.94),(x,b,z+3.34),.095,'mesh')
    beam((x,q,z+2.63),(x,b,z+3.55),.104,'mesh')
    for side in (-1,1):
        beam((x,q,z+2.39),(x+side*.64,b,z+3.34),.038,'mesh',6)
        beam((x+side*.64,b,z+3.34),(x,b,z+3.5),.038,'mesh',6)
    block(x,b,z+2.90,1.81,.055,1.059,'#c0cfcb')
    for w,h,level in ((1.80,1.05,2.9),(.59,.45,3.041)):
        for side in (-1,1):
            block(x+(w-.042)*side*.5,b-.041*s,z+level,.042,.035,h,'white')
        for zz in (level,level+h-.043):
            block(x,b-.041*s,z+zz, w,.038,.043,'white')
    cy=y-1.575*s
    block(x,b-.118*s,z+2.994,.165,.24,.063,'#ba5525')
    for i in range(16):
        a,beta=i*tau/16,(i+1)*tau/16
        beam((x+.232*cos(a),cy+.232*sin(a),z+3.05),
             (x+.232*cos(beta),cy+.232*sin(beta),z+3.05),.013,'#d8501a',5)
        for k in range(2):
            aa=a+(k-.5)*.48
            beam((x+.221*cos(a),cy+.221*sin(a),z+3.039),
                 (x+.135*cos(aa),cy+.135*sin(aa),z+2.656),.0048,'white',3)


def _basket(x,y):
    _rect(x,y,15.83,29.57,.136,'sport')
    paint=.147
    _disk(x,y,1.82,.142,_COURT)
    _mark(x,y,15.,28.,paint,.068)
    _curve(x,y,1.80,paint,.067)
    _rect(x,y,15.35,.068,paint+.001,_WHITE)
    for sign in (-1,1):
        end = y+14*sign
        mid = end-sign*5.8
        _rect(x,end-2.90*sign,4.9,5.8,.142,_COURT)
        _disk(x,mid,1.8,.1428,_COURT)
        _curve(x,mid,1.8,paint,.062)
        _rect(x,mid,4.95,.066,paint+.001,_WHITE)
        # Official long arc tangent to side segments.
        cy = end-sign*1.575
        a = asin(6.6/6.75); b = -sign*pi/2
        _curve(x,cy,6.75,paint,.067,_WHITE,b-a,b+a,55)
        _curve(x,cy,1.25,paint,.064,_WHITE,b-pi/2,b+pi/2,24)
        dy=1.575+sqrt(6.75**2-6.6**2)
        for side in (-1,1):
            _rect(x+side*6.6,end-sign*dy*.5,.062,dy,paint,_WHITE)
            _rect(x+side*2.45,end-sign*2.9,.064,5.8,paint+.001,_WHITE)
            for f in (1.75,2.60,3.40,4.25,5.1):
                _rect(x+side*2.55,end-sign*f,.18,.052,paint,_WHITE)
        _rim(x,end,.136,sign)


def _volley(x,y,w=9.,d=18.,small=False):
    z=.144
    _rect(x,y,w+.71,d+1.37,z,'sport2')
    _mark(x,y,w,d,z+.005,.082)
    height=1.55 if small else 2.37
    for sign in (-1,1):
        _rect(x,y+(2.02 if small else 3.)*sign,w,.068,z+.004,_WHITE)
        sx=x+sign*(w*.5+.51)
        cyl(sx,y,z+height/2,.054,height+.148,'white',8)
        cyl(sx,y,z+.43,.082,.884,'#446986',8)
        block(sx,y,z,.43,.55,.072,'concrete')
        if small:
            _rect(x+sign*(w*.5-.46),y,.048,d,z+.004,_WHITE)
            _rect(x,y+sign*(d*.5-.76),w,.048,z+.004,_WHITE)
            _rect(x,y+sign*(d*.25+1.01),.048,d*.5-2.02,z+.004,_WHITE)
    if not small:_rect(x,y,w,.068,z+.004,_WHITE)
    top = z+height; wid=w+.99; net=.73 if small else .96
    box(x,y,top,wid,.031,.061,'white')
    box(x,y,top-net,wid,.02,.032,'white')
    for i in range(1,ceil(wid/.091)):
        px=x-wid*.5+i*.091
        face(((px-.004,y,top-net),(px+.004,y,top-net),(px+.004,y,top),(px-.004,y,top)),'dark')
    for i in range(1,ceil(net/.091)):
        zz=top-net+i*.091
        face(((x-wid/2,y,zz),(x+wid/2,y,zz),(x+wid/2,y,zz+.008),(x-wid/2,y,zz+.008)),'dark')


def _courts():
    group('篮球区 · 红色地胶基层')
    poly([P(*p) for p in ((139,1192),(365,1192),(365,1438),(139,1438))],.077,.054,'track')
    for j in range(3):
        group('篮球区 · 第%d列五场'%(j+1))
        for i in range(5):
            _basket(X(161.6+i*45.2),Y(1233+j*82))
    group('排球与羽球区 · 蓝色地胶')
    poly([P(*p) for p in ((366,1192),(469,1192),(469,1252),
                           (415,1334),(398,1334),(398,1360),(368,1404),(366,1404))],
         .079,.053,'track')
    for u in (384.2,417.2,450.2): _volley(*P(u,1226))
    _volley(*P(388.6,1298))
    _volley(*P(422.5,1286),6.10,13.40,True)
    _volley(*P(379.8,1363),6.10,13.40,True)
    group('球场 · 墨绿围网')
    _fence([(365,1195),(365,1250)])
    _fence([(365,1256),(365,1329)])
    _fence([(365,1336),(365,1408),(356,1439)])
    _fence([(365,1191),(412,1191)])
    _fence([(418,1191),(470,1191),(470,1252),(415,1335),(398,1335),(398,1361),(368,1407)])
    _fence([(365,1259),(409,1259)])
    _fence([(416,1259),(465,1259)])
    _fence([(365,1335),(391,1335)])
    _fence([(139,1193),(139,1440),(355,1440)],2.6)
    group('篮球区 · 灯架')
    for u,az in ((137,0),(366,pi)):
        for v in (1203,1274,1356,1433):
            _flood(X(u),Y(v),az,9.6,False)
    for u,v in ((469,1191),(433,1296),(398,1353)):
        _flood(X(u),Y(v),pi,8.2,False)


def build():
    zone('体育场 · 田径与足球')
    _oval()
    _football()
    _grandstands()
    group('田径场 · 边网与灯塔')
    _fence([(465,650),(465,916)],2.57)
    _fence([(465,951),(465,1074)],2.57)
    _fence([(465,1098),(465,1136),(325,1136)],2.57)
    _fence([(290,1136),(164,1136),(164,1106)],2.57)
    for u,v,az in ((159,683,-.62),(161,1105,.67),(461,684,-2.45),
                   (461,1110,2.45),(461,885,pi)):
        _flood(X(u),Y(v),az,19.6)
    zone('体育场 · 篮排与羽球')
    _courts()
    flush()
