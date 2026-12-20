from north import _site,_walls
zone('30 · 高塔与北区')
data=((970,979,1090,1024),(836,941,949,987),(966,875,1083,921),(997,775,1125,818),(833,775,944,819))
for k,r in enumerate(data,1):
    name='北区 05  ·  四层红砖公寓 / %02d'%k
    ob=bpy.data.objects.get(name)
    if ob:ob.name=name.replace('四层红砖公寓','学生宿舍')
    group('北苑 · 学生宿舍电话墙标牌 %02d'%k)
    for f in _walls(*_site(*r))[1::2]:
        f.b(0,.043,3.115,2.09,.068,.545,'brass')
        f.b(0,.08,3.115,2.065,.022,.518,'#214741')
        label('学生宿舍',*f.pos(0,.097,3.115),.356,'cream',f.rot,font='simhei.ttf',extrude=.004,spacing=1.16)
    flush()
