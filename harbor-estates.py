"""Small harbor landmarks. Coordinates are in sixteenths, with y at the foot."""
import uuid

def porcelain():
    import struct,zlib
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    rows=[]
    for y in range(128):
        shade=228 if y//16==3 else 255
        rows.append(b'\0'+bytes([shade,shade,shade,255])*128)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',128,128,8,6,0,0,0))
            +chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b''))

def landmark(name,level):
    parts=[]
    tier=max(1,level)
    def b(label,x,y,z,w,h,d,c):
        parts.append((label,x,y,z,w,h,d,c))
    def stack(x,y,z,*layers):
        for width,h,depth,color in layers:
            b('叠层',x,y,z,width,h,depth,color)
            y+=h
    def tower(x,z,h,c,roof,w=4):
        stack(x,1,z,(w,h,w,c),(w+1,1,w+1,roof),(w-1,1,w-1,roof),(1,1,1,3))
        for s in (-1,1):
            b('灯窗',x, h-1,z+s*(w/2+.1),1,1.5,.2,31)
    def pine(x,z,h,c):
        stack(x,1,z,(1.5,h*.3,1.5,1),(5,h*.25,5,c),(3.5,h*.25,3.5,c),(2,h*.2,2,19))
    def spire(x,z,w,h,c):
        stack(x,1,z,(w,h*.65,w,c),(w*.72,h*.22,w*.72,c),(w*.4,h*.13,w*.4,24))
    def sail(x,z,h,c):
        b('桅杆',x,3,z,.7,h-1,.9,1)
        for k in range(4):
            w=(4-k)*1.15
            b('风帆',x+.4+w/2,3+k*(h-2)/4,z,w,(h-2)/4,.65,c)
    def arch(y,w,h,c):
        for s in (-1,1):b('桥柱',s*(w/2-1),y,0,2,h,4,c)
        b('横梁',0,y+h,0,w+1,1.5,4,c)
    def finial(x,y,z,c):
        stack(x,y,z,(1,2,1,3),(2,2,2,c))
    b('地台',0,0,0,14,1,12,[11,8,9,10][tiles.index(name)//16])
    if name=='海盐坊':
        for i in range(tier):
            stack([-3,3,0][i],1,[-2,-2,3][i],(6,1,5,2),(5,2+i,4,24),(3,2,2,12),(1,1,1,24))
    elif name=='松木场':
        for i in range(tier+1):
            b('原木',-2,1+2*i,3,9,2,2,1)
            b('年轮',2.7,1+2*i,3,.4,2,2,12)
        pine(4,-2,5+2*tier,11)
    elif name=='铜街':
        for i in range(tier):
            tower(-4+i*4,2-i*2,4+3*i,2,3,3)
    elif name=='鱼市':
        for s in (-1,1):b('棚柱',s*5,1,0,1,5+tier,1,1)
        for i in range(7):b('条纹篷',2*i-6,6+tier,0,2,1,8,20 if i%2 else 24)
        for i in range(tier):b('鱼筐',i*4-4,1,2.6,3,2,3.6,3)
    elif name=='贝壳滩':
        for i in range(-tier,tier+1):
            b('扇贝',2*i,1,-abs(i)*.6,2,4+tier*2-abs(i)*1.6,3,26 if i%2 else 24)
        b('珍珠',0,1,3,3,3,3,24)
    elif name in ('白帆巷','远帆港','浮船厂'):
        b('船腹',0,1,0,11,1,4,1)
        b('甲板',0,2,0,14,1,5,3)
        if name=='白帆巷':
            sail(-2,0,5+3*tier,24)
            if tier>1:b('舵楼',-4,3,0,3,tier,3,29)
        elif name=='远帆港':
            for i in range(tier):sail(-6+i*4,-2+i*2,9-i,13 if i%2 else 12)
            b('船首',6,3,0,2,2,3,3)
        else:
            b('吊机',-5,3,0,2,4+2*tier,1,17)
            b('横臂',-1,7+2*tier,0,11,1,2,17)
            b('吊索',4,5,0,.6,2+2*tier,.6,14)
            b('货箱',4,3,0,3,2,3,13)
    elif name=='蟹礁':
        b('蟹壳',0,2,0,7,2+tier,5,13)
        for s in (-1,1):
            b('螯',5*s,2,2,3,3+tier,3,16)
            b('眼',2*s,4+tier,1,1,1,1,14)
            for i in range(tier):b('足',4*s,1,-i*1.6,4,1,1,17)
    elif name=='晒盐场':
        for i in range(tier):
            stack(4*i-4,1,0,(4,1,10,12),(3.4,1,9,27),(2.4,1+i,3,24))
        b('水渠',0,1,5.5,13,1,1,20)
    elif name=='海螺湾':
        for i in range(3+tier*2):
            a=i*math.pi/2
            b('螺旋',math.cos(a)*(4-i*.4),1+i,math.sin(a)*(3-i*.3),5-i*.32,2,4-i*.25,26 if i%2 else 12)
    elif name in ('潮门','石桥','龙脊城'):
        if name=='潮门':
            arch(1,10,4+2*tier,8)
            b('潮纹檐',0,6.5+2*tier,0,14,1,6,20)
            finial(0,7.5+2*tier,0,27)
        elif name=='石桥':
            arch(1,12,2+tier,12)
            for i in range(-tier,tier+1):
                for s in (-1,1):b('石栏',2*i,4.5+tier,s*1.5,1,1.5,1,24)
        else:
            arch(1,9,4,28)
            for s in (-1,1):tower(5*s,-3,4+2*tier,13,3,3)
            for i in range(-2,3):b('龙脊',i*2,6.5,0,2,3-abs(i),3,3)
    elif name=='织坊':
        arch(1,11,7,1)
        for i in range(tier*2):
            b('织线',i-2.5,2,0,.9,6,1,[26,23,22][i%3])
        b('梭子',0,1,2,8,1,2,3)
    elif name in ('珊瑚湾','竹林','极光湾'):
        for i in range(-tier,tier+1):
            h=5+tier*2-abs(i)*2
            x=i*2
            if name=='珊瑚湾':
                b('珊瑚',x,1,i%2,1.5,h,2,26 if i%2 else 16)
                b('分枝',x,2+h*.4,i%2,1,1.75,5,23)
            elif name=='竹林':
                b('竹节',x,1,i%2*3-1,1,h,1,30)
                b('竹叶',x,h+.1,i%2*3-1,1.8,1,4,19)
            else:
                b('光幕',x,1,math.sin(i)*2,2,6+math.sin(i+1)*3+tier,1.5,[20,27,22,19][i%4])
    elif name in ('书院','青瓦巷','紫晶宫','王冠堡'):
        roof={'书院':11,'青瓦巷':29,'紫晶宫':22,'王冠堡':3}[name]
        for i in range(tier):
            w=12-i*3
            stack(0,1+4*i,0,(w-2,3,7-i,12 if roof!=22 else 9),(w,1,9-i,roof))
            for s in (-1,1):b('窗格',s*(w/2-2),2+i*4,3.6-i*.5,1,1.5,.2,31)
        y=1+4*tier
        if name=='书院':b('书脊',0,y,0,7,1.5,3,1)
        if name=='青瓦巷':
            for s in (-1,1):b('飞檐',s*(w/2-.5),y,0,1,1,9-tier,20)
        if name=='紫晶宫':finial(0,y,0,23)
        if name=='王冠堡':
            for i in (-2,0,2):b('冠尖',i,y,0,1.5,4-abs(i),3,18)
    elif name=='茶山':
        for i in range(tier+1):b('茶垄',0,1+2*i,-i,13-i*2,2,10-i*2,30 if i%2 else 19)
        b('茶亭',0,3+2*tier,-tier,4,2,3,1)
        b('亭顶',0,5+2*tier,-tier,6,1,4,13)
    elif name=='雨港':
        for i in range(tier):
            stack(i*4-4,1,i*2-2,(1,4+i*2,1,1),(4,1,5,21),(2,1,3,27))
        b('栈桥',0,1,4,13,1,2,2)
    elif name=='荷塘':
        for i in range(tier):
            x=i*4-4
            stack(x,1,0,(4,1,6,30),(2,1+i*2,2,11),(4,1,4,26),(2,2,2,23))
    elif name=='雾岬':
        spire(-3,0,6,4+2*tier,9)
        tower(2,0,5+3*tier,24,13)
        b('雾带',-1,3,4,11,1,1,27)
    elif name in ('瓷窑','铁港'):
        if name=='瓷窑':
            stack(0,1,0,(10,3,8,2),(8,2,6,13),(5,1,4,1),(3,2*tier,3,12))
            b('炉火',0,1,4.1,4,2,.2,17)
        else:
            b('铸厂',0,1,0,12,4,7,14)
            for i in range(tier):
                stack(i*4-4,5,0,(3,4+i,3,15),(3.5,1,3.5,13),(3,1,3,14))
    elif name=='云杉谷':
        for i in range(tier):pine(4*i-4,i%2*5-2,7+i*3,8)
        b('溪流',0,1,5,14,.5,1,27)
    elif name in ('金砂岛','银矿','琉璃坊','珍珠岛'):
        c={'金砂岛':18,'银矿':24,'琉璃坊':20,'珍珠岛':26}[name]
        for i in range(tier):
            x=i*4-4
            if c==18:stack(x,1,0,(4,2,9,12),(3,2+i*2,6,3),(2,1,4,18))
            if c==24:spire(x,0,4,5+i*3,9)
            if c==20:stack(x,1,0,(3,1,3,9),(4,3+i*2,4,20),(2,2,2,27),(3,1,3,3))
            if c==26:stack(x,1,0,(4,1+i,6,26),(3,3,3,24),(2,1,2,12))
        if c==24:b('矿轨',0,1,4,13,1,2,14)
    elif name=='钟楼':
        tower(0,0,5+3*tier,2,9,7)
        for s in (-1,1):
            b('钟面',0,2+3*tier,3.8*s,4,4,.45,24)
            b('指针',0,4+3*tier,4.1*s,.6,1.6,.15,14)
    elif name=='风车镇':
        tower(0,-1,5+2*tier,12,13,5)
        for s in (-1,1):
            b('风叶',s*3.5,4+2*tier,2.4,5,1.5,1,24)
            b('风叶',0,2.25+2*tier+s*3.5,2.4,1.5,5,1,24)
        b('轮轴',0,3.75+2*tier,2.3,2,2,1.6,3)
    elif name=='星港':
        for i in range(tier):
            x=i*4-4
            b('星轨',x,1,0,.8,4+i*3,1,9)
            b('星芒',x,6+i*3,0,4,1,1,31)
            b('星芒',x,5+i*3,0,1,3,2,18)
    elif name=='月湾':
        for i in range(5+2*tier):
            a=(i/(4+2*tier)-.5)*4.5
            b('弯月',-math.cos(a)*5,1+(math.sin(a)+1)*(3+tier),0,3.6,3.6,3+i*.06,4)
    elif name=='天文台':
        stack(0,1,0,(10,2*tier,9,9),(9,2,8,27),(7,2,6,20),(4,1,4,29))
        for i in range(3):b('镜筒',i*2,5.2+2*tier+i,0,2,2,2,3 if i==2 else 14)
    elif name=='金海岸':
        b('沙滩',0,1,0,13,1,9,4)
        b('椰树',0,2,0,2,3+2*tier,2,2)
        for s in (-1,1):
            b('椰叶',s*3,5+2*tier,0,6,1,2,30)
            b('椰叶',0,6+2*tier,s*2.5,2,1,5,19)
    elif name=='蓝鲸岛':
        b('鲸身',-1,1,0,10,4,6,21)
        b('鲸腹',-1,1,3.1,9,1,.2,24)
        b('尾鳍',5,4,0,3,1.5,9,20)
        b('眼',-4,3,3.1,1,1,.2,14)
        b('水柱',-2,5,0,1,2*tier,1,27)
        b('浪花',-2,5+2*tier,0,2+tier,1,3,24)
    else:raise ValueError(name)
    if level==0:
        return [(label,x*.86,y*.72,z*.86,w*.86,h*.72,d*.86,12 if c in (1,2,9,14,15) else 24)
                for label,x,y,z,w,h,d,c in parts]
    return parts

def export_estates():
    template=json.loads(bb['models']['house']['project'])
    white=porcelain()
    (assets/'textures/item/porcelain.png').write_bytes(white)
    (sources/'porcelain.png').write_bytes(white)
    for folder in (assets/'models/item',assets/'items',sources):(folder/'estate').mkdir()
    def export(key,title,parts):
        elements=[]
        cubes=[]
        for i,(label,x,y,z,w,h,d,c) in enumerate(parts):
            lo=[round(k,5) for k in (8+x-w/2,8+y,8+z-d/2)]
            hi=[round(k,5) for k in (8+x+w/2,8+y+h,8+z+d/2)]
            # Inset coincident exterior faces at joints to prevent depth flicker.
            for prior in elements:
                for axis in range(3):
                    if any(min(hi[k],prior['to'][k])<=max(lo[k],prior['from'][k]) for k in range(3) if k!=axis):continue
                    if lo[axis]==prior['from'][axis]:lo[axis]=round(lo[axis]+.01,5)
                    if hi[axis]==prior['to'][axis]:hi[axis]=round(hi[axis]-.01,5)
            assert all(0<=a<b<=limit for a,b,limit in zip(lo,hi,[16,28,16])),(title,label,lo,hi)
            u,v=c%4*4,c//4*2
            uv=[u+.25,v+.25,u+3.75,v+1.75]
            def faces(tex):return {k:dict(uv=uv,texture=tex) for k in template['elements'][0]['faces']}
            e={'name':label,'from':lo,'to':hi,'faces':faces('#0')}
            elements.append(e)
            cubes.append({**template['elements'][0],**e,'uuid':str(uuid.uuid5(uuid.NAMESPACE_URL,f'harbor/{key}/{i}')),'faces':faces(0)})
        project=dict(template,name=title,elements=cubes,outliner=[c['uuid'] for c in cubes])
        blank=key.endswith('_0')
        if blank:
            project['textures']=[dict(template['textures'][0],name='porcelain.png',
                source='data:image/png;base64,'+base64.b64encode(white).decode())]
        java=dict(format_version='26.2',textures={'0':'harbor:item/'+('porcelain' if blank else 'harbor'),'particle':'#0'},elements=elements)
        (sources/(key+'.bbmodel')).write_text(js(project),encoding='utf8')
        (assets/f'models/item/{key}.json').write_text(js(java),encoding='utf8')
        (assets/f'items/{key}.json').write_text(js(dict(model=dict(type='minecraft:model',model='harbor:item/'+key))),encoding='utf8')
    shapes=set()
    for j in plots:
        for l in range(4):
            parts=landmark(tiles[j],l)
            shapes.add(tuple(p[1:-1] for p in parts))
            export(estate_key(j,l),tiles[j]+[' · 空地',' · 一级',' · 二级',' · 三级'][l],parts)
    assert len(shapes)==160
    for i in range(9):
        c=15+i if i else 24
        export(f'estate/flag_{i}',f'归属旗 {i}',[
            ('旗座',0,0,0,12,1.5,7,c),('黄铜杆',-5,1.5,0,1,12,1,3),
            ('旗珠',-5,13.5,0,2,2,2,4),('旗面',0,6,0,9,7,1.2,c),
            ('燕尾',5.5,6,0,2,2,1.2,c),('燕尾',5.5,11,0,2,2,1.2,c)])
def estate_sheet():
    import re
    palette=re.findall(r"'(#[0-9a-f]{6})'",Path('harbor-model.js').read_text(encoding='utf8').split('const canvas')[0])
    assert len(palette)==32
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1620" height="2120" viewBox="0 0 1620 2120">',
         '<rect width="100%" height="100%" fill="#081e29"/>',
         '<g font-family="Microsoft YaHei, sans-serif" fill="#fff1d2">',
         '<text x="32" y="52" font-size="31" font-weight="bold">潮汐商港　/　40 座地标</text>',
         '<text x="1590" y="50" font-size="20" text-anchor="end" fill="#82dada">白色空地　→　购入显色　→　二级扩建　→　三级地标</text>']
    def render(parts,cx,cy,blank):
        # Project the three visible faces of each cube from above the right corner.
        def point(x,y,z):return f'{cx+4.1*(x-.52*z):.1f},{cy+4.1*(.22*x+.42*z-y):.1f}'
        bounds=[(x-w/2,y,z-d/2,x+w/2,y+h,z+d/2,c) for _,x,y,z,w,h,d,c in parts]
        while bounds:
            box=next((a for a in bounds if not any(
                any(b[i+3]<=a[i] for i in range(3)) and all(a[i+3]>b[i] for i in range(3))
                for b in bounds)),bounds[0])
            bounds.remove(box)
            x,y,z,X,Y,Z,c=box
            for shade,face in [
                (.67,[(X,y,z),(X,y,Z),(X,Y,Z),(X,Y,z)]),
                (.88,[(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]),
                (1,[(x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)])]:
                color=('#e4e4e4' if c==12 else '#ffffff') if blank else palette[c]
                fill='#'+''.join(f'{int(shade*int(color[i:i+2],16)):02x}' for i in (1,3,5))
                svg.append(f'<polygon fill="{fill}" stroke="{fill}" stroke-width=".45" points="'+' '.join(point(*p) for p in face)+'"/>')
    for k,j in enumerate(plots):
        x,y=24+(k//10)*396,85+(k%10)*202
        svg.append(f'<rect x="{x}" y="{y}" width="384" height="190" rx="10" fill="#123443"/>')
        svg.append(f'<text x="{x+18}" y="{y+31}" font-size="20">{j:02}　{tiles[j]}</text>')
        svg.append(f'<text x="{x+365}" y="{y+30}" font-size="16" text-anchor="end" fill="#edb859">{plots[j]} 币</text>')
        for l,caption in enumerate(('空地','一级','二级','三级')):
            cx=x+48+l*96
            render(landmark(tiles[j],l),cx,y+125,l==0)
            svg.append(f'<text x="{cx}" y="{y+176}" font-size="15" text-anchor="middle" fill="#a6cbd0">{caption}</text>')
    (out/'地产升级对照.svg').write_text('\n'.join(svg+['</g></svg>']),encoding='utf8')
export_estates()
estate_sheet()
