"""Pingdu No. 1 High School | instanced autumn arboretum.

All lengths internal to a prototype are fractions of its *total* height.
tree() is the placement function; positive Z is up. No external texture
files, particle state, geometry modifiers or alpha-shadow cards are used.
"""
from array import array
from math import sin, cos, sqrt, pi, tau
from random import Random

# Display names and sRGB leaf reflectance swatches; autumn leaves change hue
# between specimens, shoots and laminae, rather than tinting an entire grove.
_families = {
    'green': ('常绿与青梧', '597640 6a783c 456438 546c36 767e48 596632 838d43 6e753b'),
    'gold':  ('金秋梧桐', 'b68239 ac833c 9c7137 bc8842 dfa727 a48843 b58a41 966533 bd943b c08036'),
    'red':   ('枫香', '8f4930 854331 9c522b 954432 ba5226 873c2e 97462c a25f36 8a4d33 8f5236'),
    'dawn':  ('水杉', 'a05929 ac642f 8e4e2b 9a552d b56d34 a0502c a45930 924c2a'),
    'pine':  ('雪松', '385839 39572e 3c592f 385f3a 456744 426836'),
    'bush':  ('修剪黄杨', '546f21 4d722b 5b732a 52742b 668236 3d6a26 6e8629'),
    'far':   ('远景林', '556438 425d33 657037 4a6034 8a7036 73642c 7b7f43 915530'),
    'bare':  ('晚秋疏枝', '976525 b48224 8b4a19 936837 9d521c'),
}
# Reserve saturated trees for accents; by the end of autumn the dominant
# local colours in the aerial references are olive, umber and faded ochre.
_mixed = ('green',)*10 + ('gold',)*3 + ('bare',)*2 + ('red',)
_meshes, _groups, _mats = {}, {}, {}
_instances = []
_circle = {n: [(cos(j*tau/n), sin(j*tau/n)) for j in range(n)] for n in range(3,25)}
_phi = pi * (3.0 - sqrt(5))
bpy = V = None


def _begin():
    global bpy, V
    if bpy is None:
        import bpy
        from mathutils import Vector
        V = Vector
    if _groups and bpy.data.collections.get('林木 · 秋色') is None:
        _groups.clear(); _meshes.clear(); _mats.clear(); _instances.clear()
    if not _groups:
        root = bpy.data.collections.get('林木 · 秋色')
        if not root:
            root = bpy.data.collections.new('林木 · 秋色')
            bpy.context.scene.collection.children.link(root)
        for key, (name, _) in _families.items():
            group = bpy.data.collections.new('林木 | ' + name)
            root.children.link(group)
            _groups[key] = group


def _lin(hex_color):
    def f(v):
        c = v/255
        return c/12.92 if c < .04045 else ((c+.055)/1.055)**2.4
    return tuple(f(int(hex_color[j:j+2],16)) for j in (0,2,4)) + (1.,)


def _material(key):
    if key in _mats:
        return _mats[key]
    names = {'paint':'树皮 · 石灰白刷','bark':'树皮 · 细枝','leaf':'叶片 · 透光'}
    m = bpy.data.materials.new(names[key]); m.use_nodes = True
    nodes = m.node_tree.nodes; nodes.clear()
    def node(kind,x,y):
        n = nodes.new('ShaderNode'+kind); n.location = (x,y); return n
    def wire(a,output,b,input_):
        m.node_tree.links.new(a.outputs[output],b.inputs[input_])
    out = node('OutputMaterial', 1040, 160)
    diffuse = node('BsdfDiffuse', 565, 220)
    diffuse.inputs['Roughness'].default_value = .38
    if key == 'leaf':
        m.diffuse_color = _lin('887036')
        obj = node('ObjectInfo',-630,310)
        attr = node('Attribute', -640,-20); attr.attribute_name = 'foliar'
        tone = node('ValToRGB',-360,-20)
        tone.color_ramp.elements[0].color = (.32,.23,.18,1)
        tone.color_ramp.elements[1].color = (1.40,1.57,1.23,1)
        tone.color_ramp.elements.new(.47).color = (.87,.82,.69,1)
        wire(attr,'Fac',tone,'Fac')
        pigment = node('MixRGB',0,210); pigment.blend_type = 'MULTIPLY'
        pigment.inputs[0].default_value = 1
        wire(obj,'Color',pigment,1); wire(tone,0,pigment,2)
        # Scale-independent mottling on foreground leaves and needle sprays.
        gp = node('NewGeometry',-630,-350)
        veining = node('TexNoise',-360,-350)
        veining.inputs['Scale'].default_value = 31.
        veining.inputs['Detail'].default_value = 1.6
        wire(gp,'Position',veining,'Vector')
        grain = node('Math',-45,-204); grain.operation = 'MULTIPLY_ADD'
        grain.inputs[1].default_value = 2.7; grain.inputs[2].default_value = -.28
        wire(veining,0,grain,0)
        textured = node('MixRGB',268,130); textured.blend_type = 'MULTIPLY'
        textured.inputs[0].default_value = 1
        wire(pigment,0,textured,1); wire(grain,0,textured,2)
        wire(textured,0,diffuse,'Color')
        trans = node('BsdfTranslucent',565,10)
        wire(textured,0,trans,'Color')
        mix = node('MixShader',800,180)
        mix.inputs[0].default_value = .33
        wire(diffuse,0,mix,1); wire(trans,0,mix,2); wire(mix,0,out,'Surface')
    elif key == 'paint':
        m.diffuse_color = _lin('67533f')
        # World space keeps the whitewashed stems level despite individual
        # heights. Irregular paint edges, dark fissures, rough ridged bark.
        g = node('NewGeometry',-1260,120)
        v = node('VectorMath',-1030,290); v.operation = 'MULTIPLY'
        v.inputs[1].default_value = (4.4,4.4,.72)
        wire(g,'Position',v,0)
        tex = node('TexNoise',-810,300); tex.noise_dimensions = '3D'
        tex.inputs['Scale'].default_value = 6.2
        tex.inputs['Detail'].default_value = 4
        tex.inputs['Roughness'].default_value = .72
        tex.inputs['Distortion'].default_value = .32
        wire(v,0,tex,'Vector')
        stain = node('ValToRGB',-490,375)
        ramp = stain.color_ramp
        ramp.elements[0].position = .30; ramp.elements[0].color = _lin('291d17')
        ramp.elements[1].position = .73; ramp.elements[1].color = _lin('9b8c74')
        ramp.elements.new(.5).color = _lin('554538')
        wire(tex,0,stain,0)
        lime = node('ValToRGB',-490,85)
        lime.color_ramp.elements[0].position = .28
        lime.color_ramp.elements[0].color = _lin('716557')
        lime.color_ramp.elements[1].position = .61
        lime.color_ramp.elements[1].color = _lin('f6f2eb')
        wire(tex,0,lime,0)
        height = node('SeparateXYZ',-770,-170)
        wire(g,'Position',height,0)
        wobble = node('Math',-480,-185); wobble.operation = 'MULTIPLY_ADD'
        wobble.inputs[1].default_value = .19
        wire(height,'Z',wobble,2); wire(tex,0,wobble,0)
        mask = node('Math',-230,-100); mask.operation = 'LESS_THAN'
        mask.inputs[1].default_value = 1.355; wire(wobble,0,mask,0)
        mix = node('MixRGB',15,320)
        wire(stain,0,mix,1); wire(lime,0,mix,2); wire(mask,0,mix,0)
        wire(mix,0,diffuse,'Color')
        bump = node('Bump',120,30)
        bump.inputs['Strength'].default_value = .42
        bump.inputs['Distance'].default_value = .025
        wire(tex,0,bump,'Height'); wire(bump,0,diffuse,'Normal')
        wire(diffuse,0,out,'Surface')
    else:
        m.diffuse_color = _lin('463527')
        diffuse.inputs['Color'].default_value = m.diffuse_color
        wire(diffuse,0,out,'Surface')
    _mats[key] = m
    return m


def _ray(a,r,z):
    return V((r*cos(a),r*sin(a),z))


def _along(path,t):
    x = t*(len(path)-1); j = min(len(path)-2,int(x))
    return path[j].lerp(path[j+1],x-j)


class _Sapling:
    def __init__(self,seed):
        self.rng = Random(seed)
        self.U = self.rng.uniform
        self.R = self.rng.random
        self.verts = []
        self.faces = []
        self.mats = array('i')
        self.tints = array('f')

    def bake(self,name,height_scale,width_scale):
        # One indexed mesh including trunk, branches and opaque leaf polygons.
        # Neither vertex count nor mesh memory grows on instantiation.
        verts = self.verts
        z = height_scale / max(p[2] for p in verts)
        x = y = z
        if width_scale:
            w = max(p[0] for p in verts)-min(p[0] for p in verts)
            d = max(p[1] for p in verts)-min(p[1] for p in verts)
            x = y = width_scale*2/(w+d)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(a*x,b*y,c*z) for a,b,c in verts],[],self.faces)
        for m in ('paint','bark','leaf'):
            mesh.materials.append(_material(m))
        mesh.polygons.foreach_set('material_index',self.mats)
        mesh.polygons.foreach_set('use_smooth',array('b',(m != 2 for m in self.mats)))
        att = mesh.attributes.new('foliar','FLOAT','FACE')
        att.data.foreach_set('value', self.tints)
        mesh.update()
        return mesh

    def tube(self,points,radii,n=5,mat=1,rough=.04):
        # Parallel-transported ring basis, continuous across knots and forks.
        vv,ff = self.verts,self.faces
        k = len(vv); rings = len(points)
        g = [self.U(1-rough,1+rough) for _ in range(n)]
        for i,p in enumerate(points):
            w = (points[min(i+1,rings-1)]-points[max(0,i-1)]).normalized()
            if not i: u = w.orthogonal().normalized()
            v = w.cross(u).normalized()
            u = v.cross(w)
            for j,(a,b) in enumerate(_circle[n]):
                vv.append(p+(u*a+v*b)*(radii[i]*g[j]))
            if i:
                a = k+n*(i-1)
                for j in range(n):
                    b = a+(j+1)%n
                    ff.append((a+j,b,b+n,a+j+n))
        count = (rings-1)*n
        self.mats.extend([mat]*count); self.tints.extend([0.]*count)

    def limb(self,p,q,r0,r1,n=5,bend=.13,droop=0.,m=1):
        u = self.U; delta = q-p
        side = delta.normalized().cross(V((0,0,1)))
        side *= delta.length*bend
        arch = V((0,0,droop))
        path = [p,p+delta*.29+side*u(-1,1)+arch*.65,
                p+delta*.68+side*u(-.88,.88)+arch,q]
        self.tube(path,[r0,r0*.75+r1*.25,r0*.37+r1*.63,r1],n,m)
        return path

    def blade(self,p,a,length,width,dip,tilt,tint,pattern=0):
        # Forward vector and rolled transverse axis of an individual leaf.
        # Varying silhouettes break up hard CG edges in backlit foliage.
        f = length/sqrt(1+dip*dip)
        ca,sa = cos(a),sin(a)
        dx,dy,dz = ca*f,sa*f,dip*f
        w = width*.5
        s,c = sin(tilt)*w,cos(tilt)*w
        ux,uy,uz = -sa*c-dip*ca*s*f/length,ca*c-dip*sa*s*f/length,s*f/length
        x,y,z = p
        vv = self.verts; j = len(vv)
        vv.append((x,y,z))
        if pattern == 0:
            vv.append((x+dx*.43+ux,y+dy*.43+uy,z+dz*.43+uz))
            vv.append((x+dx,y+dy,z+dz))
            vv.append((x+dx*.34-ux,y+dy*.34-uy,z+dz*.34-uz))
            self.faces.append((j,j+1,j+2,j+3))
        elif pattern == 1:
            vv.append((x+dx*.05+ux*.63,y+dy*.05+uy*.63,z+dz*.05+uz*.63))
            vv.append((x+dx*.59+ux,y+dy*.59+uy,z+dz*.59+uz))
            vv.append((x+dx*.5+ux*.35,y+dy*.5+uy*.35,z+dz*.5+uz*.35+length*.05))
            vv.append((x+dx,y+dy,z+dz))
            vv.append((x+dx*.52-ux*.39,y+dy*.52-uy*.39,z+dz*.52-uz*.39+length*.048))
            vv.append((x+dx*.56-ux,y+dy*.56-uy,z+dz*.56-uz))
            vv.append((x+dx*.09-ux*.67,y+dy*.09-uy*.67,z+dz*.09-uz*.67))
            self.faces.append((j,j+1,j+2,j+3,j+4,j+5,j+6,j+7))
        else:
            vv.append((x+dx+ux,y+dy+uy,z+dz+uz))
            vv.append((x+dx-ux,y+dy-uy,z+dz-uz))
            self.faces.append((j,j+1,j+2))
        self.mats.append(2); self.tints.append(tint)

    def broad(self,bare=False):
        u,r = self.U,self.R
        phase = u(0,tau); lean = _ray(phase,u(.008,.031),0)
        width = u(.015,.022)
        trunk = [V((0,0,-.014)),V((0,0,.012))]
        for z in (.055,.14,.205,.265,.322,.386,.47,.54):
            trunk.append(lean*z*2 + _ray(u(0,tau),u(.002,.008)*min(1,z*4),z))
        self.tube(trunk,[f*width for f in (1.52,1.19,1.05,1,.94,.94,.84,.72,.50,.20)],16,0,.12)
        for j in range(7):
            a = phase+_phi*j
            self.tube([trunk[2],_ray(a,width,.013),_ray(a,width*u(1.6,2.8),-.005)],
                      [width*.51,width*.36,width*.09],6,0)
        count = self.rng.choice((6,7,8))
        for j in range(count+2):
            top = j>=count
            rank = j/(count-1)
            base = trunk[5] if top else _along(trunk,.51+.35*rank)
            if top: base = trunk[-2] if j==count else trunk[-1]
            a = phase+_phi*j+u(-.29,.29)
            reach = u(.043,.095) if top else u(.143,.21)*(1.12-.28*rank)
            z = u(.655,.735) if top else .46+.184*rank+u(-.042,.047)
            tip = _ray(a,reach,z)+lean
            radius = (width*u(.33,.49)) if not top else .0058
            limb = self.limb(base,tip,radius,.0029,9,.16,-.016,0)
            # Each fork has a dominant growing leader and alternating sides.
            for k in range(5):
                progress = (.33,.52,.67,.83,1.)[k]
                b = a+(-1 if k%2 else 1)*u(.48,1.12)*(1.25-progress*.72) if k<4 else a+u(-.28,.28)
                p = _along(limb,progress)
                dz = u(.015,.116) if not top else u(.043,.101)
                if k==0 and not top: dz *= .36
                q = p+_ray(b,u(.088,.139)*( .64 if top else 1.), dz)
                secondary = self.limb(p,q,.0033 if k<4 else .003,.0013,6,.15,-.004)
                tint0 = u(.26,.73) + .13*(q.z-.48)
                for l in range(4):
                    c = b+(-1 if l%2 else 1)*u(.4,1.4) if l<3 else b+u(-.28,.28)
                    start = _along(secondary,(.33,.54,.76,1.)[l])
                    end = start+_ray(c,u(.055,.099),u(.015,.106) if k>0 else u(-.025,.075))
                    if end.z>.875: end.z = .875+u(-.01,.04)
                    tertiary = self.limb(start,end,.00165,.00046,4,.13,-.006)
                    leafiness = r()
                    for i in range(7):
                        angle = c+(-1 if i%2 else 1)*u(.31,1.73)
                        p0 = _along(tertiary,(i+.53)/7.54)
                        up = u(-.039,.06) + (end.z-start.z)*.13
                        p1 = p0 + _ray(angle,u(.05,.081),up)
                        self.tube([p0,p1],[.00056,.00017],3)
                        if bare:
                            for n in range(3):
                                pt = p0.lerp(p1,(n+1)*.32)
                                self.tube([pt,pt+_ray(angle+u(-1.2,1.2),u(.015,.045),u(.01,.047))],
                                          [.00025,.00006],3)
                            if r()>.103: continue
                        if leafiness<.059 or r()<.061: continue
                        tone = tint0+u(-.146,.146)
                        nleaf = self.rng.randint(18,27) if not bare else self.rng.randint(2,8)
                        for g in range(nleaf):
                            f = .07+.93*(g+r())/nleaf
                            root = p0.lerp(p1,f)
                            az = angle+g*_phi+u(-.32,.32)
                            length = u(.009,.022)
                            self.blade(root,az,length,length*u(.59,1.02),u(-1.24,.88),
                                       u(-1.20,1.20),tone+u(-.208,.208)+f*.072,
                                       1 if length>.015 and r()<.49 else 0)

    def conifer(self,pine):
        u,r = self.U,self.R
        lean = _ray(u(0,tau),u(.003,.017),0)
        thickness = u(.014,.02) if pine else u(.011,.015)
        trunk,rad = [],[]
        for j in range(26):
            t = j/25
            trunk.append(lean*t*t + _ray(u(0,tau),.0023*t,t-.007))
            rad.append(thickness*((1-t)**.84+.025+(.36 if j==0 else 0)))
        self.tube(trunk,rad,14,0,.094)
        phase = u(0,tau)
        tiers = 19 if pine else 29
        # Dawn redwood: a slender, spired silhouette with alternating sprays.
        # Cedar: larger, irregular horizontal plates and pendulous leaders.
        low = u(.141,.221) if pine else u(.187,.226)
        for j in range(tiers):
            layer = (j+u(-.28,.3))/tiers
            level = low+(.977-low)*layer
            count = self.rng.randint(4,6) if pine else self.rng.randint(3,5)
            phase += u(1.4,3.7)
            if pine:
                width = .304*u(.82,1.12)*((1-layer)**.57)*min(1,.78+layer*1.4)
            else:
                width = .15*u(.87,1.1)*((1-layer)**.68)*min(1,.76+layer*1.77)
            for k in range(count):
                a = phase+k*tau/count+u(-.32,.32)
                origin = _along(trunk,level+u(-.013,.012))
                radius = width*u(.71,1.23)
                lift = (u(-.033,.032)+layer*.058) if pine else u(-.037,.053)+layer*.069
                lift *= (1-.54*max(layer-.75,0))
                stop = origin+_ray(a,radius,lift)
                bough = self.limb(origin,stop,(.0035 if pine else .0023)*(1.17-layer*.75),
                                   .00048,5,.091, u(.004,.028) if pine else u(-.022,.008))
                tone0 = u(.24,.68) + .104*layer
                count2 = (21 if pine else 16)-int(8*layer)
                for i in range(count2+1):
                    t = .084+.915*(i+r())/(count2+1)
                    p0 = _along(bough,t)
                    b = a+(-1 if i%2 else 1)*u(.49,1.22)
                    length = radius*u(.27,.57)*(1-.62*t) + .011
                    if pine:
                        dz = u(-.029,.022) + .018*layer
                    else:
                        dz = u(-.04,.049) + .028*layer
                    p1 = p0 + _ray(b,length,dz)
                    self.tube([p0,p1],[.00062,.00019],3)
                    tone = tone0+u(-.178,.178)+.105*t
                    sprays = self.rng.randint(22,32) if pine else self.rng.randint(36,49)
                    for g in range(sprays):
                        t2 = (g+r())/sprays
                        pos = p0.lerp(p1,t2)
                        f = b+(-1 if g%2 else 1)*u(.18,1.96)
                        s = (u(.012,.034) if pine else u(.006,.020))*(1-.37*layer)
                        w = s*(u(.17,.44) if pine else u(.15,.33))
                        dip = u(-.95,.86) if pine else u(-1.55,1.13)
                        self.blade(pos,f,s,w,dip,u(-1.37,1.37),tone+u(-.18,.18),
                                   0 if r()>.19 else 2)

    def shrub(self):
        u,r = self.U,self.R
        base = V((0,0,-.035)); center = V((0,0,.436))
        self.tube([base,center],[.041,.022],8)
        outer = 161
        for j in range(outer):
            z = 1. - 1.85*(j+r())/outer
            a = j*_phi+u(-.11,.11)
            c = sqrt(1-z*z)
            v = _ray(a,c,z)
            tip = center+v*u(.416,.475)
            p = base.lerp(center,u(.40,.98))
            self.tube([p,tip],[.0063,.0025],3)
            tone = u(.29,.71)+z*.11
            for i in range(38):
                az = a+i*_phi
                twig = tip+_ray(az,u(.006,.059),u(-.06,.06))-v*(r()**2*.166)
                length = u(.035,.087)
                self.blade(twig,az,length,length*u(.49,.87),u(-1.25,1.38),
                           u(-1.23,1.23),tone+u(-.26,.209))

    def distant(self):
        # Low-cost, irregular clumps for trees beyond the perimeter roads.
        u,r = self.U,self.R
        root,top = V((0,0,-.008)),V((0,0,.73))
        self.tube([root,top],[.023,.008],6)
        for k in range(16):
            t = k/15
            a = k*_phi+u(-.38,.38)
            p = _ray(a,u(.15,.263)*(1-t*t),.41+.414*t+u(-.036,.039))
            self.tube([top*u(.35,.57),p],[.012,.004],3)
            tone = u(.23,.68)
            for i in range(154):
                d = u(-1.,1.)
                twig = p + _ray(i*_phi,sqrt(1-d*d),d)*u(.058,.153)
                length = u(.034,.084)
                self.blade(twig,u(0,tau),length,length*u(.68,1.2),u(-1.32,1.32),
                           u(-1.5,1.5),tone+u(-.25,.25),0)


def _get_mesh(category,index):
    key = (category,index)
    if key not in _meshes:
        seed = {'broad':715,'bare':196,'pine':973,'dawn':624,'bush':335,'far':917}[category] + 67*index
        s = _Sapling(seed)
        if category in ('broad','bare'):
            s.broad(category=='bare')
            spread = (.77,.88,.69,.81,.79,.73)[index]
        elif category in ('pine','dawn'):
            s.conifer(category=='pine')
            spread = (.57,.64,.59,.52)[index] if category=='pine' else (.31,.345,.286,.325)[index]
        elif category == 'bush':
            s.shrub(); spread = 1.15
        else:
            s.distant(); spread = (.74,.84,.64,.68)[index]
        _meshes[key] = s.bake('Plant.%s.%02d'%(category,index+1),1.,spread)
    return _meshes[key]


def tree(x,y,h,kind='mix',seed=None):
    """Link one tree; x/y are in metres, h is actual height in metres.

    Kinds: mix, green, gold, red, dawn, pine, bush, bare and far.
    Changing placement order does not change the palette or the silhouette.
    """
    if h<=0: raise ValueError('Tree height should be positive')
    _begin()
    if seed is None:
        seed = (round(x*100)*73856093) ^ (round(y*100)*19349663) ^ (round(h*50)*83492791)
    rng = Random(seed)
    if kind=='mix':
        kind = rng.choice(_mixed)
    category = 'broad' if kind in ('green','gold','red') else kind
    count = {'broad':6,'bare':2,'dawn':3,'pine':3,'bush':3,'far':4}[category]
    idx = rng.randrange(count)
    mesh = _get_mesh(category,idx)
    label,palette = _families[kind]
    o = bpy.data.objects.new(label,mesh); _groups[kind].objects.link(o)
    o.location = (float(x),float(y),.095)
    o.rotation_euler.z = rng.random()*tau
    o.scale = (h*rng.uniform(.91,1.09),h*rng.uniform(.92,1.09),h)
    c = _lin(rng.choice(palette.split()))
    gain = rng.uniform(.87,1.13)
    o.color = tuple(min(1.,v*gain) for v in c[:3])+(1.,)
    if kind not in ('far','bush'):
        _instances.append(o)
    return o


def breeze(frames=120,strength=1.):
    """Optional seamless loop; share a few very subtle wind actions.

    Object-space delta tilt keeps all tree meshes and acceleration data
    shared, the crowns moving centimetres while the roots stay in place.
    """
    if frames<8: raise ValueError('Use at least eight frames for the breeze')
    actions = {}; frames = int(frames)
    rng = Random(31416)
    for o in _instances:
        k = rng.randrange(12)
        if k in actions:
            o.animation_data_create().action = actions[k]
            continue
        phase = k*tau/12; amp = .00235*strength*(.73+.38*sin(phase*5))
        for i in range(17):
            a = tau*i/16; f = 1+round(i*frames/16)
            dx = amp*(.65*sin(a+phase)+.21*sin(3*a-.7*phase)+.10*cos(5*a+phase))
            dy = amp*(.56*cos(a+phase)+.28*sin(2*a+2*phase)+.13*sin(4*a))
            o.delta_rotation_euler = (dx,dy,0)
            o.keyframe_insert(data_path='delta_rotation_euler',frame=f)
        action = o.animation_data.action
        action.name = '微风 · %02d'%(k+1)
        for fc in action.fcurves:
            fc.modifiers.new('CYCLES')
        actions[k] = action
    if _instances:
        scene = bpy.context.scene
        scene.frame_set(scene.frame_current)


def statistics():
    return {m.name: (len(m.vertices),len(m.loop_triangles),m.users) for m in _meshes.values()}
