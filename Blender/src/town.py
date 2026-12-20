"""校外背景，单位米。校界依 5460 比例，校外只作航拍视差层，不作测绘依据。
5452：对齐白塔与烟囱；5454：南门公交站；5455、5449：厂房、住宅、山脉。
"""
from core import *
from random import Random
from math import *
import flora

R=Random(1952)
W,E,SOUTH,N=X(116),X(1270),Y(1878),Y(620)
_west,_east,_south,_north=-239.,227.3,-135.,408.

def _materials():
    # 远景窗洞在世界空间中生成。楼板以 3 m 为整层，体块附加楼梯间和凸窗。
    for key,hue in [('homes1','#c8bfae'),('homes2','#be9c8c'),('homes3','#cccec9'),
                    ('homes4','#aa9b86'),('homes5','#989ca1'),('homes6','#c49c69')]:
        palette[key]=hue
        m=material(key); nt=m.node_tree;b=nt.nodes.get('Principled BSDF').inputs
        g=node(nt,'ShaderNodeNewGeometry',-2210,0)
        p=node(nt,'ShaderNodeSeparateXYZ',-2000,360);connect(nt,g.outputs['Position'],p.inputs[0])
        n=node(nt,'ShaderNodeSeparateXYZ',-2000,-450);connect(nt,g.outputs['Normal'],n.inputs[0])
        def extent(a,step,x,y):
            uv=mathnode(nt,'DIVIDE',a,step,x,y)
            cell=mathnode(nt,'FRACT',uv,0,x+170,y)
            return mathnode(nt,'ABSOLUTE',mathnode(nt,'SUBTRACT',cell,.5,x+340,y),0,x+512,y)
        along=mathnode(nt,'ADD',p.outputs[0],p.outputs[1],-1810,580)
        u=extent(along,3.3,-1630,640);v=extent(p.outputs[2],3.,-1630,300)
        side=mathnode(nt,'LESS_THAN',n.outputs[2],.3,-840,-360)
        def mask(w,h,y):
            a=mathnode(nt,'LESS_THAN',u,w,-960,y)
            c=mathnode(nt,'LESS_THAN',v,h,-960,y-145)
            return mathnode(nt,'MULTIPLY',mathnode(nt,'MULTIPLY',a,c,-760,y),side,-575,y)
        frame=mask(.326,.307,702)
        pane=mask(.279,.268,260)
        div=mathnode(nt,'GREATER_THAN',u,.016,-733,-173)
        glass=mathnode(nt,'MULTIPLY',pane,div,-392,109)
        wear=noise(nt,g.outputs[0],.087,-1013,-620,3)
        plaster=mix(nt,.48,hue,wear,-591,-419,'MULTIPLY')
        color=mix(nt,frame,plaster,'#c9c5bb',-374,530)
        reflected=mix(nt,wear,'#23303e','#738499',-415,-216)
        connect(nt,mix(nt,glass,color,reflected,-166,276),b['Base Color'])
        connect(nt,mathnode(nt,'SUBTRACT',.78,mathnode(nt,'MULTIPLY',glass,.53,-285,-472),-91,-451),
                b['Roughness'])
    for i,(a,b) in enumerate([('#26382d','#677047'),('#304637','#596255'),('#384956','#566363')]):
        k='ruralHills'+str(i)
        palette[k]=a
        m=material(k);nt=m.node_tree;bsh=nt.nodes.get('Principled BSDF')
        geo=node(nt,'ShaderNodeNewGeometry',-1450,0)
        folds=noise(nt,geo.outputs[0],.017,-1150,430,5.3,.678)
        scrubs=noise(nt,geo.outputs[0],.13,-1030,-281,4,.54)
        base=mix(nt,folds,a,b,-760,410)
        connect(nt,mix(nt,.34,base,scrubs,-460,355,'MULTIPLY'),bsh.inputs['Base Color'])
        bump(nt,scrubs,1.369,.48,bsh)

def _flat(x,y,w,d,z,m):
    face([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)],m)

def _road(x,y,length,width,vertical=False,mark=True,z=.035):
    def strip(d,l,w,t,m,along=0):
        if vertical:_flat(x+d,y+along,w,l,z+t,m)
        else:_flat(x+along,y+d,l,w,z+t,m)
    strip(0,length,width,0,'road')
    if not mark:return
    for k in [-1,1]:
        strip(k*.132,length,.118,.0023,'amber')
        strip(k*(width/2-.63),length,.149,.0018,'mark')
        count=max(1,int(width/7.33))
        for i in range(1,count):
            d=k*(width/2-.63)*i/count
            for t in range(round(-length*.5+3),round(length*.5-2),9):
                strip(d,3.76,.134,.0023,'mark',t)

def _car(x,y,direction=0,paint=None):
    c,s=cos(direction),sin(direction)
    def p(a,b,z):return x+a*c-b*s,y+a*s+b*c,z
    def q(a,b,z,w,d,h,m):box(*p(a,b,z),w,d,h,m,direction)
    mat=paint or R.choice(['#e6e7e4','#f5f1e4','dark','steel','#171a1f','#a4a2a3','#475668','#8c3632'])
    q(0,0,.571,4.38,1.781,.65,mat)
    q(0,0,.256,4.03,1.652,.185,'black')
    lo=[p(a,b,.86) for a,b in [(-1.83,-.853),(1.37,-.853),(1.37,.853),(-1.83,.853)]]
    hi=[p(a,b,1.465) for a,b in [(-1.108,-.683),(.655,-.683),(.655,.683),(-1.108,.683)]]
    face(hi,mat)
    for j in range(4):
        face([lo[j-1],lo[j],hi[j],hi[j-1]],'glass2')
    for k in [-1,1]:
        q(2.203,.573*k,.72,.024,.462,.18,'cream')
        q(-2.204,.551*k,.707,.037,.539,.19,'red')
        q(-.237,.805*k,1.072,.082,.073,.5,'black')
        for u in [-1.411,1.401]:
            # 低模车轮：两侧共用一根轴
            if k>0:beam(p(u,-.909,.357),p(u,.909,.357),.302,'black',8)

def _bus():
    # 5454 校门东侧的两组黄色折线雨篷
    for x in [51.8,74.24]:
        y=-117.36
        block(x,y,.069,22.18,4.68,.115,'stone')
        for a in [-1,1]:
            yy=y+1.573*a
            p=[(x+l,yy,h) for l,h in [(-10.81,3.52),(-6.35,3.52),(-4.83,4.237),(6.41,4.237),(10.62,.29)]]
            for u,v in zip(p,p[1:]):beam(u,v,.153,'#edbc32',8)
            beam(p[0],(x-9.7,yy,.167),.115,'#edbc32')
        block(x-.74,y,3.533,18.5,3.321,.164,'steel')
        for j in range(16):
            block(x-9.36+j*1.14,y,3.699,1.088,3.189,.061,'solar')
        for a in [-7.3,-3.65,0,3.65,7.3]:
            block(x+a,y+1.099,.171,.159,.206,3.44,'steel')
        for i in range(4):
            u=x-5.476+i*3.65
            block(u,y+1.115,.684,3.46,.144,1.964,'frame')
            block(u,y+1.031,.814,3.254,.06,1.734,('glass1','cream','teal','concrete')[i])
            block(u,y+.51,.595,2.54,.506,.146,'steel')
            for k in [-1,1]:block(u+.974*k,y+.51,.181,.086,.322,.425,'steel')
    for x in [40.12,86.71]:
        cyl(x,-119.4,1.67,.057,3.02,'steel')
        block(x,-119.4,2.366,.693,.128,.896,'#285e7a')
        block(x,-119.47,2.538,.536,.065,.453,'white')
    for i in range(-7,8):
        for sign in [-1,1]:
            a=i*4.3
            lo=max(-10.8,-14-a);hi=min(10.8,14-a)
            if hi>lo:
                box(a+(lo+hi)*.5,-135+sign*(lo+hi)*.5,.042,(hi-lo)*1.414,.127,.006,'amber',sign*pi*.25)
    for sign in [-1,1]:
        box(sign*14,-135,.042,.127,21.6,.006,'amber')
        box(0,-135+sign*10.8,.042,28,.127,.006,'amber')

def _gate_street():
    # 5454：西侧双排树池与车棚、白色石墩、临路非机动车、西端垂直停车。
    for i in range(39):
        x=-35.26+i*1.817
        if abs(x)<4.91:continue
        cyl(x,-117.48,.322,.161,.533,'granite',9,.118)
        cyl(x,-117.48,.479,.133,.056,'white',9)
    for x in [-35.21,-32.53]:_car(x,-119.71,-pi/2,'#d8dad9')
    for i,paint in enumerate(['#47474d','#a12d26','steel','#383d43','cityB','dark','#151e27']):
        _car(-27.8+i*5.39,-120.04,R.uniform(-.053,.053),paint)
    for a,b in [(-214,-43),(97,214)]:
        mid=(a+b)*.5;span=b-a
        block(mid,-113.73,.048,span,6.056,.244,'sill')
        block(mid,-113.73,.279,span-.468,5.66,.102,'grass')
        for i in range(round(span/6.8)):
            u=a+3.02+i*6.8
            _tree(u,-113.67+R.uniform(-1.5,1.5),R.uniform(5.83,10.586),.376)
            block(u,-116.19,.314,6.442,.425,R.uniform(.422,.613),'hedge')
        for i in range(4):
            u=b-6.-i*11.
            block(u,-115.43,.31,6.99,1.256,.474,'hedge')
            block(u,-115.43,.612,6.29,1.,.297,'privet')
    # 路边的电动车、车轮与把手，停车方向和涂装有少量差异。
    for j in range(79):
        x=-43.45-j*.852
        if R.random()<.164:continue
        y=-120.73+R.uniform(-.291,.388)
        m=R.choice(['dark','black','#6c3028','#2a4253','steel','#464c57'])
        block(x,y,.34,.449,1.442,.313,m)
        box(x,y+.212,.745,.47,.792,.175,'black')
        box(x,y-.615,.73,.159,.18,.776,'steel')
        box(x,y-.594,1.094,.611,.121,.106,'dark')
        for k in [-1,1]:
            beam((x-.054,y+.608*k,.302),(x+.054,y+.608*k,.302),.239,'black',7)
    block(-73.5,-107.37,2.793,17.8,2.441,.147,'steel')
    for i in range(7):
        block(-81.91+i*2.79,-107.178,.094,.134,.174,2.706,'steel')

def _lamp(x,y,rot=0):
    c,s=cos(rot),sin(rot)
    def at(d,z):return x+c*d,y+s*d,z
    cyl(x,y,.536,.212,.935,'steel',7,.134)
    cyl(x,y,5.331,.116,9.431,'sill',7,.061)
    beam(at(0,9.91),at(2.13,10.683),.064,'steel',6)
    box(*at(2.516,10.69),1.146,.362,.195,'sill',rot)
    box(*at(2.516,10.59),1.05,.34,.08,'lamp',rot)

def _tree(x,y,h,zt=.096):
    t=flora.tree(x,y,h,'mix')
    t.location.z=zt
    c=t.color[:3];mean=.26*c[0]+.63*c[1]+.11*c[2]
    t.color=tuple(.72*v+.24*mean for v in c)+(1.,)

def _street():
    group('城市 · 01｜低位地形基底')
    _flat(0,0,10000,10000,-3.8,'#676f53')
    for u,v,d,b in [(-1057,-243,1665,2140),(1062,-243,1681,2140),
                     (0,-1002,449,1817.06),(0,497,449,213)]:
        _flat(u,v,d,b,-.07,'#918b7e')
    _road(0,-135,3500,24,False,False,-.032)
    _road(0,408,3600,27,False,False,-.031)
    _road(_west,10,3300,24,True,False,-.022)
    _road(_east,10,3000,13,True,False,-.021)
    for u in (-1092,-851,-635,-406,414,715,991,1204):
        _road(u,-307,2015,17,True,False,-.047)
    for v in [-850,-660,-395,-284,122,657]:
        if v==122:
            _road(872,v,1256,17,False,False,-.052)
            _road(-873,v,1237,17,False,False,-.052)
        else:_road(0,v,3198,17,False,False,-.052)
    group('城市 · 02｜校外道路与站台')
    for y,w in [(_south,24),(_north,27)]:
        _road(-5,y,440,w)
        _road(-638,y,762,w)
        _road(579,y,671,w)
    for x,w in [(_west,24),(_east,13)]:
        _road(x,156.25,517.85,w,True)
        _road(x,719,585,w,True)
        _road(x,-557,805,w,True)
    for x in [_west,_east]:
        for y in [_south,_north]:
            _flat(x,y,33,36,.034,'road')
            for sign in [-1,1]:
                for i in range(-12,13):
                    _flat(x+i*.84,y+sign*18, .407,3.914,.041,'mark')
                for i in range(-13,14):
                    _flat(x+sign*18,y+i*.84,3.93,.407,.041,'mark')
    # 北、东、西边人行铺装
    _flat(-225.8,149,2.55,485,.089,'pave')
    _flat(220.47,149,1.019,485,.089,'pave')
    _flat(-2.73,392.4,444.26,4.199,.089,'pave')
    _flat(-5,-153.86,440,13.72,.087,'pave')
    # 学校门前仅两侧作绿带；中部约74m由场地脚本另铺沥青。
    for a,b in [(W,X(602)),(X(795),E)]:
        x=(a+b)*.5;w=b-a
        _flat(x,-108.01,w,29.12,.068,'pave')
        block(x,-100.55,.069,w-.59,13.08,.173,'sill')
        block(x,-100.55,.224,w-.893,12.77,.122,'dry')
        block(x,-106.64,.301,w-.949,.591,.525,'hedge')
        for k in range(2):
            for i in range(round(w/5.711)):
                _tree(a+2.97+i*5.711,-97.44-k*6.63+R.uniform(-1,1),R.uniform(6.56,12.71),.345)
    _bus()
    for x in range(-208,221,33):
        if abs(x)>38 and not 36<x<97:_lamp(x,-119,-pi/2)
        _lamp(x,392,pi/2)
    for y in range(-82,390,38):
        _lamp(-226.1,y,pi)
        if y%76>33:_lamp(220,y,0)
    for x in [-255.1,-226.03,220.07,236.8]:
        for i in range(66):
            _tree(x+R.uniform(-.28,.28),-85.4+7.128*i,R.uniform(7.21,13.83))
    for y in [-151.72,392.45,425.67]:
        for i in range(58):
            _tree(-213.46+7.48*i,y+R.uniform(-.48,.48),R.uniform(6.2,11.79))
    _gate_street()
    for t in range(-70,71):
        x=t*2.91
        if R.random()<.35:_car(x,397.3,pi/2)
    for i in range(27):
        x=-204.9+i*15.55+R.uniform(-3.5,3.5)
        if abs(x)>24:
            s=R.choice([1,-1])
            _car(x,_south+s*R.choice([2.91,6.62,9.58]),pi if s>0 else 0)
        _car(R.choice([-247.7,-232.7,225.,229.6]),-97+i*16.92+R.uniform(-3.,4.),R.choice([pi/2,-pi/2]))
    for k in [-1,1]:
        for i in range(26):
            _flat(k*20,-146.5+i*.91,4.2,.433,.044,'mark')

def _chimney():
    group('城市 · 03｜红白烟囱')
    # 以 (0,-119,6) 为投影中心，塔影到白塔的深度比约 2.265。
    x,y=-109.57,560.
    def radius(z):return 5.12-.0247*z
    cyl(x,y,5.55,5.94,12.9,'concrete',32,4.934)
    z=11.79
    for stop,m in [(89.8,'#a5abb0'),(94.8,'#be2915'),(99.8,'white'),(104.8,'#be2915'),(109.8,'white'),(114.8,'#be2915')]:
        cyl(x,y,(stop+z)*.5,radius(z),stop-z,m,36,radius(stop))
        z=stop
    for z in (31.5,59.69,86.7,113.88):
        r=radius(z)
        cyl(x,y,z,r+.56,.333,'steel',28)
        for i in range(20):
            t=tau*i/20
            def pt(a,h):return (x+(r+.481)*cos(a),y+(r+.481)*sin(a),z+h)
            beam(pt(t,0),pt(t,1.083),.042,'dark',5)
            for h in [.627,1.06]:beam(pt(t,h),pt(t+tau/20,h),.031,'steel',5)
    cyl(x,y,114.826,radius(114.82)+.063,.141,'steel',32)
    cyl(x,y,114.907,radius(114.82)-.193,.064,'black',32)
    for sign in [-1,1]:
        beam((x+sign*.384,y-radius(2)-.21,2),(x+sign*.384,y-radius(114)-.21,114),.055,'steel',6)
    for i in range(303):
        z=i*.369+2.027
        beam((x-.442,y-radius(z)-.21,z),(x+.442,y-radius(z)-.21,z),.037,'steel',5)

def _power():
    _chimney()
    group('城市 · 04｜北侧厂区')
    # 仓储屋顶与厂区道路
    for i,(u,v,a,b) in enumerate([(136,117,356,209),(90,271,165,369),(221,273,389,380),
                                  (204,396,392,464),(410,115,565,240),(408,297,518,363),
                                  (432,368,572,463),(885,384,991,527),(1171,122,1272,230)]):
        x,y=P((u+a)/2,(v+b)/2)
        w,d=S(a-u),S(b-v);top=R.uniform(6.39,13.3)
        block(x,y,-.77,w,d,top+.77,'cityB')
        block(x,y,top,w+.462,d+.351,.386,('#506a8f','#b5b7b1','#527897')[i%3])
        for j in range(1,int(w/6)):
            box(x-w/2+6*j,y,top+.442,.25,d,.133,'cityW')
        for k in [-1,1]:
            block(x,y+k*d/2,top-2.33,w-.6,.114,1.127,'cityW')
    block(-162,465,-.8,62,24,24.8,'homes3')
    block(-162,465,23.96,63,24.39,.72,'cream')
    block(-162,465,24.49,47,19.64,2.747,'cityC')
    for i in range(7):
        block(-192.34+i*10.061,452.851,1.84,.848,.611,22.23,'cream')
    for xx,yy,ww,dd,h in [(-133,546,28,29,33),(-171,526,50,56,19),
                         (-90,494,29,31,11),(-79,549,37,45,21),(-173,592,68,27,14)]:
        block(xx,yy,-.87,ww,dd,h+.87,'concrete')
        block(xx,yy,h-.023,ww+.61,dd+.119,.542,'#61829f')
        block(xx,yy-dd/2,h-4.9,ww,.235,2.531,'cityW')
        for j in range(4):box(xx-ww/2+(j+.5)*ww*.25,yy,h+1.85,4.566,5.291,3.142,'steel')
    for i in range(7):
        xx=-147+i*8.67
        cyl(xx,512,6.42,3.099,13.87,'steel',13)
        cyl(xx,512,13.863,3.16,1.044,'concrete',13,.546)
        beam((xx,512,13.8),(xx,512,17.),.333,'steel')
    for i in range(3):
        yy=511+i
        beam((-187,yy,16.94),(-69,yy,16.94),.262,'steel')
        beam((-69,yy,16.94),(-69,yy,1.1),.262,'steel')
    # 农田间点缀的小型红屋顶、路边停车场
    for u,v,w,d in [(661,389,34,11),(666,418,12,14),(53,113,18,31)]:
        x,y=P(u,v)
        block(x,y,-.54,w,d,6.634,'cityC')
        hip(x,y,6.1,w+.54,d+.54,1.766,'cityR')
    for i in range(13):
        _tree(-32.64+i*5.599,432.95,R.uniform(6.36,10.55),-.067)

def _low(x,y,w,d,n,material_key,near=False):
    h=3*n
    block(x,y,-.4,w,d,h+.4,material_key)
    # 近处坡屋面，远处红瓦面；保持低多层住宅的狭长天际线。
    if near:
        block(x,y,h,w+.23,d+.38,.392,'cream')
        p=[(x+k*(w/2+.38),y+t*(d/2+.387),h+.386) for k,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        a=(x-w/2+2,y,h+2.96);b=(x+w/2-2,y,h+2.96)
        mat=R.choice(['cityR','#83473d','#995542','#894539','#b16c56'])
        for shp in [[p[0],p[1],b,a],[p[1],p[2],b],[p[2],p[3],a,b],[p[3],p[0],a]]:
            face(shp,mat)
        for k in range(round(w/13.5)):
            t=x-w*.5+(k+.5)*w/round(w/13.5)
            block(t,y+d*.5,-.061,3.24,2.1,h+.4,'homes3')
            block(t,y+d*.5,h+.24,3.36,2.17,1.34,mat)
            for side in [-1,1]:
                q=t+2.993*side
                block(q,y-d*.5,.173,3.577,1.85,h-.563,material_key)
                for z in range(3,h+1,3):
                    _flat(q,y-d*.5-.64,3.717,1.22,z-.172,'cream')
                    fp=y-d*.5-.931
                    face([(q-1.81,fp,z-2.981),(q+1.81,fp,z-2.981),(q+1.81,fp,z-2.17),(q-1.81,fp,z-2.17)],'cityB')
                    _flat(q,y-d*.5-.91,3.721,.364,z-2.18,'cream')
                block(q,y-d*.5,h-.38,3.766,2.184,.344,'sill')
                if (q*31.7)%1>.32:
                    block(q+.1,y-1.99,h+2.128,2.28,1.926,.454,'solar')
                    block(q+.254,y-.691,h+2.89,2.16,.383,.38,'cityA')
        for side in [-1,1]:
            xside=x+side*w*.5
            block(xside,y+d*.12,.04,.276,d*.46,h+.103,('cityC' if material_key!='homes2' else 'cityD'))
            for edge in [-1,1]:
                block(xside,y+edge*d*.466,.03,.351,.93,h-.271,'cityA')
            block(xside,y,-.03,.414,d,h*.119,'cityB')
            box(x,y+side*d*.5,3.02,w,1.044,.311,'sill')
        block(x,y,-.15,w+.23,d+.18,.881,'cityB')
    else:
        _flat(x,y,w+.65,d+.65,h+.027,R.choice(['cityR','#9e6855','#834939','#858082']))

def _tower(x,y,w,d,n,mat,near=True):
    h=3*n
    block(x,y,-.715,w,d,h+.718,mat)
    block(x,y,h,w+.713,d+.64,.741,'cityA')
    block(x,y+.81,h+.679,w*.552,d*.828,3.24,'cityB')
    block(x,y+.81,h+3.91,w*.584,d*.876,.37,'cream')
    if not near:
        accent=R.choice(['homes4','homes1','homes2','homes5'])
        for s in [-1,1]:
            block(x+s*w*.47,y,-.5,w*.094,d+1.38,h+.94,accent)
            block(x-.24*w,y+s*d*.5,.02,w*.276,1.818,h+1.1,'homes5')
            block(x+w*.18,y+s*d*.5,.02,w*.228,2.216,h+.147,'homes3')
        block(x,y,h-3,w+.564,d+1.011,.585,accent)
        return
    for j in [-1,1]:
        for k in [-1,1]:
            block(x+k*w*.465,y+j*d*.49,-.41,2.516,1.015,h+1.21,'cityC')
            block(x+k*w*.26,y+j*d*.518,-.226,w*.193,2.281,h-.15,'homes3')
        block(x,y+j*d*.53,-.29,2.14,1.312,h+2.695,'cityB')
        block(x+w*.5*j,y,-.115,1.12,d*.502,h+.886,'cityC')
        for i in range(1,n):
            edge=y+j*(d*.518+1.142)
            for k in [-1,1]:
                _flat(x+w*.26*k,edge,w*.193+.313,.885,i*3+.024,'cream')
                yy=edge+.387*j
                a=x+w*.26*k;ww=w*.0965
                face([(a-ww,yy,i*3),(a+ww,yy,i*3),(a+ww,yy,i*3+.6),(a-ww,yy,i*3+.6)],'cityW')
    block(x,y+1,h+4.08,w*.245,d*.356,1.62,'cityA')

def _urban():
    group('城市 · 05｜西侧高层与街坊')
    # 5455 的福州路西侧和 5453 的烟囱左侧：高层住宅在低层楼群之后成组出现。
    for x,y,n in [(-371,332,26),(-429,337,26),(-495,344,25),(-363,389,23),(-449,382,24),
                  (-539,386,24),(-654,257,21),(-620,328,20),(-581,376,25),
                  (406,543,22),(482,558,21),(558,581,22),(657,525,20),
                  (662,382,22),(714,363,24),(676,294,19)]:
        _tower(x,y,R.uniform(32.5,42.64),R.uniform(16,21),n,R.choice(['homes6','homes4','homes1']))
    for i in range(14):
        yy=-109+i*35
        if 102<yy<138:continue
        for x in [-294,-379,-470,-549]:
            if x<-338 and yy>=298:continue
            _low(x+R.uniform(-7.33,6.21),yy+R.uniform(-3,3),R.uniform(40,68),14,R.choice([5,6,6]),R.choice(['homes1','homes2','homes3']),True)
    group('城市 · 06｜门前与湖东居民楼')
    # 5460 南侧住宅首排与校门错开，中部保留南北通道
    for i in range(9):
        yy=-179-i*31.1
        if i in (3,7):continue
        for j in range(8):
            xx=-234+j*64.3
            if j==4:continue
            _low(xx,yy+R.uniform(-1.,1.),R.uniform(52,58),14,5+i%2,
                 ('homes2','homes3','homes1','homes2','homes2','homes3','homes1','homes1')[j],i<5)
    for j in range(6):
        xx=296+j*79.5
        phase=R.uniform(-10.42,10.45)
        for i in range(17):
            yy=-179+i*33.4+phase
            if abs(yy-122)<15 or abs(yy+135)<19:continue
            if xx>610 and yy>270:continue
            if i in [4,12] and (j+i)%3:continue
            _low(xx+R.uniform(-6.9,6.9),yy+R.uniform(-3.,3.),R.uniform(42.1,63.5),R.uniform(13.09,16.11),
                 R.choice([4,5,5,6,6,6,7]),R.choice(['homes3','homes3','homes1','homes2']),j<5)
    for k in range(10):
        y=158+k*21
        for j in range(12):
            _tree(314+j*17+R.uniform(-4,4),y+R.uniform(-2,2),R.uniform(5.39,10.36),-.071)
    for xx in [-256,-333,249,329]:
        for i in range(49):
            _tree(xx,-106+10.07*i,R.uniform(6.44,11.48),-.07)
    group('城市 · 07｜远郊街廓')
    for i in range(-17,18):
        x=i*80.
        for j in range(-28,17):
            y=j*37.
            if -600<x<758 and y>-448:continue
            if abs(y+135)<21 or abs(y-408)<21:continue
            if abs(x)>1100 and y>187:continue
            if x<-546 and y>175:continue
            if R.random()<.137:continue
            n=R.choice([4,5,5,6,6,7])
            _low(x+R.uniform(-5,5),y+R.uniform(-3,3),R.uniform(41,62),R.uniform(13.,17.),n,
                 R.choice(['homes1','homes3','homes2','homes4','homes5']))
    for u,v,k in [(-795,-230,21),(-918,-601,26),(863,-210,22),(983,229,19),
                   (-226,-885,26),(493,-784,22),(-569,-678,26),(822,589,26),
                   (1075,-683,27),(-1002,32,21),(156,-990,23),(1370,162,18)]:
        for dx in [-.75,.55,1.85]:
            for dy in [-.55,.7]:
                _tower(u+dx*58+R.uniform(-8,9),v+dy*58+R.uniform(-12,9),38.74,19.4,k+R.randint(-4,1),
                       R.choice(['homes4','homes3','homes5']),False)

def _country():
    group('城市 · 08｜城北田带与公路')
    for i in range(-17,18):
        for j in range(14):
            x=i*95.37;y=669.68+j*57.38
            if j==0:y+=1
            _flat(x,y,95.103,56.942,-.139,
                  R.choice(['#947850','#797747','#827b48','#a0976b','#637142','#777d43','#4c673c']))
            if R.random()<.267:
                _flat(x-42.09,y,7.521,56.96,-.127,'#555c36')
    for j in range(5):
        yy=754+128*j
        _flat(0,yy,3315,8.49,-.096,'#5e6154')
        _flat(0,yy+5,3315,2.79,-.097,'#393f2a')
    for i in range(150):
        _tree(-589+i*8.174,632.34+R.uniform(-3.3,3.3),R.uniform(9.9,16.8),-.13)
    for i in range(13):
        x=-639+i*148.2
        y=R.randrange(844,1213)
        for j in range(6):
            dx=x+R.uniform(-48,48);dy=y+R.uniform(-20,20)
            block(dx,dy,-.342,24.67,12.4,5.716,'cityA')
            _flat(dx,dy,24.9,12.8,5.53,R.choice(['cityR','#727e8e','#4e6075']))
    # 西北方向低大平屋顶厂房
    for xx,yy,w,d in [(-575,550,136,82),(-517,710,120,65),(-484,531,45,75),(-378,593,82,54)]:
        block(xx,yy,-.81,w,d,14.7,'cityB')
        block(xx,yy,13.77,w+.875,d+.675,.56,'#6a788a')
        for i in range(-3,4):
            block(xx+w*i/8,yy,14.23,.414,d,.344,'cityA')
        for k in [-1,1]:
            block(xx,yy+k*d*.5,11.1,w,.218,1.819,'cityW')
    for x in [-1064,-893,903]:
        y=R.uniform(1750,1990)
        h=R.uniform(48,68)
        cyl(x,y,h*.5-1.8,1.63,h+4,'#808480',8,.629)
        beam((x,y-2,h),(x,y+2.1,h),1.22,'#888c87',7)
        t=R.uniform(0,tau)
        for j in range(3):
            a=t+j*tau/3
            p=(x,y-2.44,h)
            q=(x+24*cos(a),y-2.44,h+24*sin(a))
            face([p,(x+7*cos(a)-1.35*sin(a),y-2.44,h+7*sin(a)+1.35*cos(a)),q],'#8b8c8b')

def _mountains():
    group('城市 · 09｜远山')
    # 同心起伏山脊。北向轮廓较高；南向在城市楼群背后渐降。
    steps=1096;radial=11
    for idx,(middle,amp) in enumerate([(1890,29),(2510,56),(3510,103)]):
        phase=[R.uniform(0,tau) for _ in range(6)]
        points=[];faces=[]
        for j in range(steps):
            a=tau*j/steps
            north=.21+.79*max(0,sin(a)*.72+.28)
            e=sum(sin(a*l+phase[k])*v for k,(l,v) in enumerate([(4,.18),(8,.134),(19,.105),(34,.089),(93,.035),(171,.019)]))
            v=amp*(.87+e+R.uniform(-.027,.027))*north
            r=middle+89*sin(a*4+idx)+38*sin(20*a-idx)
            for k in range(radial):
                d=r+(k-7)*72+R.uniform(-4.7,4.7)
                z=(-5.9 if k in (0,10) else v*(0,.09,.23,.419,.584,.784,.892,1,.85,.38,0)[k]
                   +(2.65*sin(29*a+idx+.36*k)+1.52*sin(83*a+.56*k)+R.uniform(-1.2,1.2))*north)
                points.append((d*cos(a),d*sin(a),z))
        for i in range(steps):
            u,v=((i-1)%steps)*radial,i*radial
            for k in range(radial-1):
                faces.append((u+k,u+k+1,v+k+1,v+k))
        put(points,faces,'ruralHills'+str(idx))
    terrain=flush().data
    terrain.polygons.foreach_set('use_smooth',np.ones(len(terrain.polygons),dtype=np.bool_))
    terrain.update()

def _grove(x,y,height,offset=-.05):
    # 田埂和街坊均复用枝叶实例，避免鸟瞰轮廓呈团块。
    _tree(x,y,height,offset)

def _fringe():
    group('城市 · 10｜工业区远景细部')
    R.seed(20051)
    for y in [447.45,468.92,550.3]:
        for a,b in [(18,139),(183,244)]:
            _flat((a+b)/2,y,b-a,12.18,-.022,'road')
            for i in range(12):
                _flat(a+4+i*(b-a)/12,y,3.17,.152,-.016,'mark')
    # 停车坪，远景车辆仅保留车身和深色窗带
    for x,y,n in [(-37,428,30),(-37,445,30),(14,464,13),(84,435,11),(-199,432,15)]:
        for i in range(n):
            u=x+3.19*i
            _flat(u,y,.097,5.032,.011,'mark')
            if R.random()<.685:
                v=y+R.uniform(-.445,.445);c=R.choice(['white','steel','cityA','dark','white'])
                block(u+1.54,v,-.058,1.814,4.321,.961,c)
                block(u+1.54,v,.89,1.71,2.784,.616,'cityW')
                _flat(u+1.54,v,1.645,2.09,1.517,c)
    for i,(x,y,w,d,h) in enumerate([(10,505,39,21,8),(55,492,32,33,12),(80,544,53,34,12),
                                     (176,453,29,30,8),(248,530,64,19,7),(318,583,87,36,11),
                                     (-284,488,89,44,18),(-344,538,90,33,22),(-305,625,100,36,13),
                                     (-44,574,31,34,12),(67,578,42,22,15),(-363,639,82,24,12),
                                     (162,596,100,36,17),(207,525,35,67,12)]):
        block(x,y,-.86,w,d,h+.855,'cityB')
        mat=R.choice(['#52657b','#6e8d98','#65769a','cityA'])
        block(x,y,h,w+.58,d+.83,.462,mat)
        for j in range(int(w/5.05)):
            box(x-w/2+2.64+5.05*j,y,h+.512,.126,d+.77,.141,'steel')
        for s in [-1,1]:
            box(x,y+s*d*.5,h-2.416,w-2.183,.194,1.377,'cityW')
            box(x+s*w*.5,y,h-2.416,.194,d-1.328,1.377,'cityW')
        for j in range(4):
            t=x+(j-1.5)*w*.229
            box(t,y-d/2,2.795,w*.109,.201,5.747,'steel')
            box(t,y-d/2-.788,5.795,w*.111+1,1.671,.154,mat)
            box(t,y-d*.286,h+.762,2.857,2.697,.957,'cityA')
    for k in range(9):
        p=-191.1+k*7.2
        block(p,451.78,21.951,3.17,.239,1.146,'#993527')
        block(p,449.87,-.075,.24,.63,5.558,'cityA')
    block(-162,450.08,5.361,60.95,6.059,.33,'cityC')
    block(-161,449,23.4,55,1.417,.541,'sill')
    for x,y in [(-129,571),(-110,483),(-61,517),(-146,520)]:
        cyl(x,y,10.149,3.14,21.6,'concrete',19)
        for z in [6,13,19]:cyl(x,y,z,3.28,.239,'steel',19)
        cyl(x,y,21.56,3.19,1.264,'steel',19,.615)
    # 平行厂管与厂房的深色开窗带
    for j in range(6):
        y=485+j*6.4
        beam((-198,y,8.842),(-173,y,8.842),.296,'steel',7)
        beam((-198,y,8.842),(-198,y,1.281),.296,'steel',7)
    group('城市 · 11｜防护林与街坊绿带')
    for i in range(135):
        x=-227+i*3.361
        _grove(x,423.4+R.uniform(-2.8,2.8),R.uniform(6.3,12.1))
        _grove(x*1.65,608.9+R.uniform(-4.1,4.1),R.uniform(5.86,11.2))
    for i in range(173):
        x=-701+i*8.55
        for y in [767,955,1234]:
            _grove(x+R.uniform(-3,3),y+R.uniform(-6,6),R.uniform(9,18.4))
    for y in [-166.7,-195,-225,-255,-325,-356]:
        for i in range(87):
            _grove(-260+i*6.+R.uniform(-1,1),y+R.uniform(-.94,.94),R.uniform(4.78,9.54))
    for j in range(11):
        y=R.choice([-1,1])*R.uniform(54,62)
        for i in range(41):
            _grove(R.choice([-1,1])*R.uniform(281,580),-111+i*11+y,R.uniform(6.3,10.79))
    for xx in [-317,-394,374,463,554]:
        for i in range(65):
            _grove(xx+R.uniform(-1.3,1.33),-96+i*7.3,R.uniform(5.37,11.2))
    for i in range(530):
        x=R.uniform(-1230,1282);y=R.uniform(655,1448)
        _grove(x,y,R.uniform(7.34,15.32))
    # 北郊林带疏密过渡，在高层住宅之间保留断续视线。
    for i in range(366):
        x=-983+i*5.47
        for y in (703,1066):
            _grove(x+R.uniform(-2,2),y+11*sin(.034*x)+R.uniform(-5,5),R.uniform(9.9,18.7))
    for x0 in [-836,-586,322,405,478,598]:
        for i in range(68):
            _grove(x0+R.uniform(-4,5),-166+i*8.67,R.uniform(9.8,16.6))
    # 平行铁路及高架桥墩，远景强调平行透视。
    group('城市 · 12｜远处干线')
    for y in [754,766]:
        block(0,y,4.36,1820,9.7,1.192,'cityB')
        _flat(0,y,1819,9.1,5.564,'road')
        for j in range(-32,33):
            block(j*28,y,-.524,1.530,6,.4+4.94,'cityC')
            block(j*28,y,3.411,4.714,8.427,.963,'cityC')
        for k in [-1,1]:block(0,y+4.69*k,5.54,1820,.321,.579,'sill')

def _outskirts():
    """城乡边缘的低层居住、街巷、沿街小店与工棚，打散远处的规则阵列。"""
    group('城市 · 13｜城郊村居和街巷')
    R.seed(5453)
    roofs=['#786a61','#985f4c','#704b3e','#8b463b','#536a7a','#8c6248']
    def cottage(x,y,w,d):
        h=R.choice([3.72,4.16,5.82,6.17,7.39])
        block(x,y,-.91,w,d,h+.917,R.choice(['homes1','homes2','homes4','homes5']))
        a,b=w*.5+.26,d*.5+.26
        for s in [-1,1]:
            face([(x-s*a,y+s*b,h),(x+s*a,y+s*b,h),(x+s*a,y,h+1.39),(x-s*a,y,h+1.39)],R.choice(roofs))
            face([(x+s*a,y-s*b,h),(x+s*a,y+s*b,h),(x+s*a,y,h+1.39)],'cityB')
    for px,py,n,m in [(-1177,243,17,8),(-959,467,12,8),(-1249,-162,12,4),
                      (-529,-257,11,4),(-521,-373,10,4),(-1232,39,8,5),
                      (359,635,14,3),(826,534,7,3),(1056,541,9,5),
                      (762,444,8,4),(1388,-37,6,9),(-1588,283,12,6)]:
        w=n*22.8;d=m*18.72
        _flat(px+w*.5,py+d*.5,w+18,d+26,-.063,R.choice(['#847d66','#686b58','#827761']))
        _flat(px+w*.5,py-8.84,w+10,5.67,-.041,'#595857')
        for i in range(n):
            if i%4==0:
                _flat(px+i*22.8-10.65,py+d*.5,4.72,d+17,-.026,'#4f4e49')
                for j in range(0,m*2,2):
                    _tree(px+i*22.8-7.3,py+j*9.19,R.uniform(8.59,14.08),-.057)
            for j in range(m):
                if R.random()>.13:
                    cottage(px+22.8*i+R.uniform(-1.5,1.5),py+18.72*j+R.uniform(-2,2),
                            R.uniform(11.5,17.1),R.uniform(7.,10.9))
                else:
                    _tree(px+22.8*i,py+18.72*j,R.uniform(8.8,16.6),-.064)
    for x in [-627,-608]:
        for i in range(17):
            y=i*18.09-107.35
            if 112<y<135:continue
            cottage(x,y+R.uniform(-1,1),14.422,9.791)
    for a,b in [(-1150,-622),(-594,-341),(254,792)]:
        for i in range(2):
            y=405.83+R.uniform(-1.5,1.5)+(-19 if i==0 else 18)
            for j in range(round((b-a)/8.591)):
                _tree(a+8.59*j+R.uniform(-2,2),y+R.uniform(-1.8,1.8),R.uniform(7.25,14.6),-.056)
    # 高层之间的园路与丁香绿地。
    for xx,yy,ww,dd in [(536,530,332,91),(-461,363,309,97),(658,328,142,133),
                        (-677,293,105,102),(-813,-210,218,152),(893,-198,248,166)]:
        _flat(xx,yy,ww,dd,-.057,'#5d6539')
        _flat(xx,yy,ww+11.34,8.319,-.024,'road')
        for k in [-1,1]:
            _flat(xx,yy+k*dd/2,ww+8,6.33,-.025,'road')
            for i in range(round(ww/8.64)):
                _tree(xx-ww/2+8.64*i,yy+k*(dd*.5-6.79),R.uniform(7.305,12.138),-.054)
    for x,y,w,d in [(-694,544,72,31),(-623,479,65,30),(-613,595,74,38),
                    (-773,407,71,21),(-828,434,84,30),(654,584,82,37)]:
        block(x,y,-.637,w,d,11.46,'cityB')
        _flat(x,y,w+.88,d+.77,10.88,R.choice(['#778799','#758487','cityC']))
        for s in [-1,1]:
            block(x,y+s*d*.5,6.913,w-.37,.132,2.056,'cityW')

def build():
    zone('70 · 城市远景')
    R.seed(1952)
    _materials()
    _street()
    _power()
    _urban()
    _country()
    _mountains()
    _fringe()
    _outskirts()
    flush()
