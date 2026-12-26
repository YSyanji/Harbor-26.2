from pathlib import Path
import json, shutil, base64, math, itertools

root=Path('build/harbor')
if root.exists(): shutil.rmtree(root)
def write(p,s):
    p=root/p
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s+'\n',encoding='utf8')
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def fn(name,*cmd):
    lines=list(filter(None,cmd))
    # Stamp each batch of newly summoned pieces before it can unload.
    batches=[n for n,line in enumerate(lines) if '"hb.fresh"' in line]
    if batches:lines.insert(batches[-1]+1,'function harbor:board/stamp')
    write('data/harbor/function/'+name+'.mcfunction','\n'.join(lines))
def f(name):return 'function harbor:'+name
def setv(k,n):return f'scoreboard players set #{k} hb {n}'
def add(k,n):return f'scoreboard players {"add" if n>=0 else "remove"} #{k} hb {abs(n)}'
def op(a,b,s='='):return f'scoreboard players operation #{a} hb {s} #{b} hb'
def cond(t,c):
    return 'execute '+' '.join(('unless' if a.startswith('!') else 'if')+' score #'+a.lstrip('!').replace(':',' hb matches ') for a in t.split())+' run '+c
def call(t,k):return cond(t,'return run '+f(k))
def target(tag):return '@e[tag=hb.'+tag+',distance=..7,limit=1]'
def score(k):return {'score':{'name':'#'+k,'objective':'hb'}}
def text(*parts):return js(['',*parts])
def show(tag,*parts):
    if tag in ['status','news','clock','title','current']:
        return 'execute as @e[type=text_display,tag=hb.live,tag=hb.'+tag+',distance=..4] run data modify entity @s text set value '+text(*parts)
    return 'data modify entity '+target(tag)+' text set value '+text(*parts)
def msg(*parts):return show('news',*parts)
def sound(s):return 'playsound minecraft:'+s+' block @a[distance=..12] ~ ~ ~ 0.65 1.2'
def xyz(*v):return ' '.join('~'+str(round(i,4)) for i in v)
def spawn(kind,pos,tag,nbt):
    tags=['hb.all','hb.fresh']+['hb.'+t for t in tag.split()]
    return f'summon {kind} {xyz(*pos)} {{Tags:{js(tags)},{nbt}}}'
def scale(*v):return 'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:['+','.join(str(i)+'f' for i in v)+']}'
def item_scale(s):
    # 26.2 ItemDisplayRenderer rotates the mesh by pi around Y after its transform.
    return scale(s,s,s).replace('right_rotation:[0f,0f,0f,1f]','right_rotation:[0f,1f,0f,0f]')
display_light=''
read_light='brightness:{block:14,sky:15},'
def box(x,y,z,w,h,d,b,tag=''):
    return spawn('block_display',(x-w/2,y,z-d/2),tag,'block_state:{Name:"minecraft:'+b+'"},'+display_light+scale(w,h,d))
def label(x,y,z,size,title,tag='',flat=False):
    return spawn('text_display',(x,y,z),tag,'text:'+js(title)+',line_width:600,shadow:1b,background:0,'+read_light+'Rotation:[0f,'+('-90f' if flat else '0f')+'],'+scale(size,size,size))
write('pack.mcmeta',js(dict(pack=dict(min_format=[107,1],max_format=[107,1],description='潮汐商港 · 2–8 人地产桌游'))))
for k in ['load','tick']:write('data/minecraft/tags/function/'+k+'.json',js({'values':['harbor:'+k]}))
S=range(1,9)
colors='red orange yellow lime cyan blue purple pink'.split()
names='红橙黄绿青蓝紫粉'
rgb='ff6767 ff9933 ffe040 96ff54 42eeee 769aff d186ff ff95be'.split()
def seat(i):return dict(text=str(i)+'号',color='#'+rgb[i-1],bold=True)
center='@e[type=marker,tag=hb.center,limit=1]'
fn('load','scoreboard objectives add hb dummy','scoreboard objectives add hb.seat dummy','scoreboard objectives add hb.game dummy',
   'scoreboard objectives add hb.use minecraft.used:minecraft.carrot_on_a_stick','scoreboard objectives add hb.menu dummy',
   'scoreboard objectives add hb.board dummy','scoreboard players add #exists hb 0','scoreboard players add #serial hb 0',setv('sweep',0))
fn('board/stamp','scoreboard players operation @e[tag=hb.fresh,tag=hb.all] hb.board = #serial hb',
   'tag @e[tag=hb.fresh,tag=hb.all] remove hb.fresh')
fn('board/sweep',setv('sweep',20),
   'execute as @e[tag=hb.all,type=!player] unless score @s hb.board = #serial hb run kill @s')
fn('board/clear',f('unseat'),f('reclaim'),'execute as @a[tag=hb.card] run '+f('cards/take'),
   'kill @e[tag=hb.all,type=!player]',add('serial',1),add('game',1),setv('exists',0),setv('phase',0),
   'data remove storage harbor:board pos','data remove storage harbor:die active')
fn('remove',f('board/clear'),'tellraw @s "已解除棋盘占用。未加载的旧棋子会在区块加载后清理，可立即重新摆桌。"')
fn('board/check','$execute in minecraft:overworld if loaded $(x) $(y) $(z) unless entity @e[type=marker,tag=hb.center] run function harbor:board/clear')
fn('create','execute unless dimension minecraft:overworld run return run tellraw @s "请回到主世界后再摆桌。收桌可在任意维度执行。"',
   cond('serial:1..',f('board/sweep')),
   'execute if score #exists hb matches 1 if data storage harbor:board pos run function harbor:board/check with storage harbor:board pos',
   'execute if score #exists hb matches 1 unless data storage harbor:board pos unless entity @e[tag=hb.center] run '+f('board/clear'),
   cond('exists:1','return run tellraw @s "已有商港棋盘。可在任意位置执行 /function harbor:remove 结束旧局，再重新摆桌。"'),
   'execute align xz positioned ~0.5 ~ ~0.5 run '+f('place'),
    cond('exists:1','return run tellraw @s "右键空椅入座，快捷栏留 3 格。单人可按「人机＋」添加对手。准星指向格子可查看详情。"'),
   'tellraw @s "未能放置棋盘。请在主世界已加载的平地重试。"')
fn('tick','execute as @a[tag=hb.issued] unless score @s hb.ticket = #ticket hb run '+f('take'),
   'execute as @a[tag=hb.tools] unless score @s hb.menu = #menu hb run '+f('tools/clear'),
   'execute as @a[tag=hb.card] unless score @s hb.game = #game hb run '+f('cards/take'),
   cond('serial:1..',add('sweep',-1)),cond('serial:1.. sweep:..0',f('board/sweep')),
   'execute if score #serial hb matches 1.. as @e[tag=hb.center,type=marker] unless score @s hb.board = #serial hb run kill @s',
    cond('exists:1','execute in minecraft:overworld at '+center+' if entity @a[distance=..12] run '+f('loop')))
def model(name,x,y,z,s,tag):
    item='item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"harbor:'+name+'"}}'
    light=read_light if name.startswith('card_') or name in ('die','tide','guild') else display_light
    return spawn('item_display',(x,y,z),tag,item+',item_display:"none",'+light+item_scale(s))
zoom=.78
def oriented(cmd,yaw,pitch=0):
    return cmd.replace('Rotation:[0f,0f],','').replace('Tags:',f'Rotation:[{yaw}f,{pitch}f],Tags:')
def floating(cmd):
    return cmd.replace('Tags:', 'billboard:"vertical",Tags:').replace('background:0','background:-804246768')
place=[add('serial',1),spawn('marker',(0,0,0),'center','data:{}'),
       'execute unless entity @e[type=marker,tag=hb.center,distance=..0.1] run return run '+f('board/clear'),
       *[f'execute store result storage harbor:board pos.{k} int 1 run data get entity @e[type=marker,tag=hb.center,distance=..0.1,limit=1] Pos[{i}] 1' for i,k in enumerate('xyz')],
        model('table',0,.78,0,2*zoom,'table')]
bb=json.loads(Path('build/hb-model.json').read_text(encoding='utf8'))
route=bb['route']
length=len(route)
assert length==64 and all(abs(x-u)+abs(z-v)==1 for (x,z),(u,v) in zip(route,route[1:]+route[:1]))
assert all([x,z] in route for x in range(-5,6) for z in range(-5,6) if max(abs(x),abs(z))==5)
tiles=('母港 海盐坊 风信 松木场 铜街 风信 鱼市 贝壳滩 风信 白帆巷 蟹礁 风信 晒盐场 海螺湾 风信 潮门 '
       '灯塔 织坊 风信 珊瑚湾 书院 风信 茶山 竹林 风信 雨港 石桥 风信 荷塘 青瓦巷 风信 雾岬 '
       '船坞 瓷窑 风信 云杉谷 金砂岛 风信 钟楼 风车镇 风信 银矿 铁港 风信 浮船厂 琉璃坊 风信 远帆港 '
       '庆典 星港 风信 紫晶宫 龙脊城 风信 月湾 天文台 风信 珍珠岛 金海岸 风信 王冠堡 极光湾 风信 蓝鲸岛').split()
assert len(tiles)==length and all((name=='风信')==(j%16 in bb['wind']) for j,name in enumerate(tiles))
stops={0:0,16:160,32:-120,48:200}
plots={}
coords=[]
def estate_key(j,l):return f'estate/{j:02}_{l}'
def estate_pos(j,flag):
    x,z=coords[j]
    return (x+(-.067 if flag else .061),.7995,z+.061)
for j,name in enumerate(tiles):
    a,b=divmod(j,16)
    x,z=route[j]
    x*=.26*zoom;z*=.26*zoom
    coords.append((x,z))
    special=('+240' if not j else f'{stops[j]:+}') if j in stops else '?' if name=='风信' else ''
    price=180+60*a
    if not special:plots[j]=price
    place.append(label(x,.801,z,.186,name+'\n'+(special or str(price)),('home' if j==0 else 'tile')+f' focus focus{j}',flat=True).replace('Tags:', 'billboard:"vertical",Tags:').replace('translation:[0f,0f,0f]','translation:[0f,-0.046f,0f]'))
    if not special:
        place.append(box(x,.796,z+.089*zoom,.21*zoom,.003,.018*zoom,'white_concrete','lot'+str(j)))
        place.append(model(estate_key(j,0),*estate_pos(j,False),.062,f'house{j}_2'))
        place.append(model('estate/flag_0',*estate_pos(j,True),.048,f'house{j}_3'))
def local(side,x,z):
    return [(x,z),(-z,x),(-x,-z),(z,-x)][side]
lift=.15
chair_scale=round(.86+lift*16/13.25,6)
chair_tr=item_scale(.86).replace('scale:[0.86f,0.86f,0.86f]',f'scale:[0.86f,{chair_scale}f,0.86f]')
for i in S:
    side=(i-1)//2
    yaw=90*side
    offset=-.604 if i%2 else .604
    x,z=local(side,offset,2.58)
    place.extend([spawn('marker',(0,.52,0),f'anchor{i}','data:{}'),
        oriented(model('chair',x,0,z,.86,f'chair{i}').replace(item_scale(.86),chair_tr),yaw),
        spawn('interaction',(x,.12,z),f'hit mount chairhit{i} k{20+i}',f'width:0.76f,height:{.82+lift}f,response:1b')])
    fn(f'sit/{i}','ride @s dismount','tp @s '+xyz(x,.72+lift,z)+f' {yaw+180+(13 if i%2 else -13)} 45',
        'ride @s mount '+target(f'chairhit{i}'))
    u,v=local(side,offset,1.504)
    place.append(oriented(model(f'panel{i}',u,.795,v,1.2,f'plaque plaque{i}'),yaw))
    u,v=local(side,offset-.458,1.353)
    place.append(oriented(model('gold1',u,.804,v,0,f'coins{i}'),yaw))
    for tag,dx,d,size in [(f'line{i}',.025,1.304,.252),('clock',.434,1.304,.224),
                          (f'cash{i}',.10,1.399,.233),(f'stats{i}',.10,1.484,.193),
                          ('status',0,1.592,.238),('news',0,1.679,.198),
                          ('title',0,1.766,.183),('current',.093,1.486,.16)]:
        u,v=local(side,offset+dx,d)
        place.append(oriented(label(u,.801,v,size,'',tag+f' panel{i}'),yaw,-90))
    fn(f'vacate/{i}',f'tag @e[tag=hb.panel{i}] remove hb.live',
       f'execute as @e[tag=hb.panel{i}] run data modify entity @s text set value ""',
       show(f'line{i}',seat(i),' · 空席'),show(f'cash{i}','右键椅子入座'))
place.append(label(0,.794,.80,.24,'','route',flat=True).replace('Tags:', 'billboard:"vertical",Tags:'))
decks={'tide':('潮汐',-0.398,[1,3,4,6,7,8,9,10,11,12,16,17,18,21,31,32,33,35,37,40]+list(range(41,61,2)))}
decks['guild']=('商会',.398,[n for n in range(1,61) if n not in decks['tide'][2]])
for deck,(name,x,ids) in decks.items():
    place.extend([model(deck,x*zoom,.799,.011,.48*zoom,deck),
                  label(x*zoom,.806,.407,.265,name+'牌',deck+'label',flat=True).replace('Tags:', 'billboard:"vertical",Tags:')])
rows={
    0:[(3,'设置','orange'),(16,'人机＋','blue'),(17,'人机－','red'),(2,'开局','cyan')],
    5:[(6,'重置','purple')],
    9:[(7,'换项','cyan'),(8,'−','red'),(9,'+','lime'),(10,'默认','orange'),(11,'取消','gray'),(12,'保存','green')]
}
keys=sorted({k for row in rows.values() for k,_,_ in row}|{20+i for i in S})
for p,row in rows.items():
    pitch=.18 if p==9 else .27
    width=.16 if p==9 else .195
    cmds=['kill @e[tag=hb.control,distance=..4]',setv('panel',p),setv('guard',7)]
    for i in S:
        side=(i-1)//2
        offset=-.604 if i%2 else .604
        u,v=local(side,offset,1.691)
        eligible=f'editor:{i}' if p==9 else f'human{i}:1' if p==5 else f'in{i}:1 bot{i}:0'
        cmds.append(cond(eligible,f(f'row/{p}_{i}')))
        controls=[box(u,.802,v,.199 if side%2 else 1.10,.011,1.10 if side%2 else .199,'stripped_dark_oak_log','control')]
        for n,(k,title,c) in enumerate(row):
            x,z=local(side,offset+(n-(len(row)-1)/2)*pitch,1.691)
            a,b=local(side,offset+(n-(len(row)-1)/2)*pitch,1.722)
            locked={2:('count:..1','等人'),16:('count:8','已满'),17:('bots:0','人机－')}.get(k)
            if locked:
                controls.extend([cond(locked[0],box(x,.813,z,width,.018,width,'gray_concrete','control')),
                                 cond(locked[0],oriented(label(a,.835,b,.216,locked[1],'control'),side*90,-90))])
            for cmd in [box(x,.813,z,width,.018,width,c+'_concrete','control'),
                        oriented(label(a,.835,b,.223 if k in (16,17) else .25,title,f'control button{k}'),side*90,-90),
                        spawn('interaction',(x,.808,z),f'control hit k{k} ownerseat{i}',f'width:{width:.3f}f,height:0.04f,response:1b')]:
                controls.append(cond('!'+locked[0],cmd) if locked else cmd)
        fn(f'row/{p}_{i}',*controls)
    fn(f'row/{p}',*cmds)
fn('row/idle','kill @e[tag=hb.control,distance=..4]',setv('panel',-1))
fn('row',*[cond(f'phase:{p} !panel:{p}',f(f'row/{p}')) for p in rows],
   cond('!panel:-1 '+' '.join('!phase:'+str(p) for p in rows),f('row/idle')))
settings=[('maxround','对局轮数','轮',16,1,100,1),('capital','初始资金','币',1200,500,5000,100),
          ('seconds','操作限时','秒',45,10,120,5),('wage','母港奖励','币',240,0,600,20),
          ('rate','基础租金倍率','%',100,50,200,25)]
place.append(spawn('marker',(0,.825,0),'surface','data:{}'))
place.extend(f'scoreboard players set {target("focus"+str(j))} hb {j}' for j in range(length))
place.extend(f'scoreboard players set {target("plaque"+str(i))} hb {100+i}' for i in S)
# 64-tile lobbies from the previous release have no surface marker or bot scores.
fn('board/upgrade64',
   'execute store result score #loadedSeats hb if entity @e[tag=hb.plaque,distance=..3]',
   'execute store result score #loadedCells hb if entity @e[tag=hb.tile,distance=..3]',
   'execute unless score #loadedSeats hb matches 8 run return 0',
   'execute unless score #loadedCells hb matches 63 run return 0',
   *[f'execute positioned {xyz(x,.801,z)} run tag @e[type=text_display,tag=hb.{"tile" if j else "home"},distance=..0.025,limit=1] add hb.focus{j}' for j,(x,z) in enumerate(coords)],
   'tag @e[tag=hb.tile,distance=..3] add hb.focus','tag @e[tag=hb.home,distance=..3] add hb.focus',
   *place[-(length+len(S)+1):],setv('bots',0),setv('scan',0),setv('sequence',0),
   *[cmd for i in S for cmd in [op(f'human{i}',f'in{i}'),setv(f'bot{i}',0),setv(f'look{i}',0)]],
   setv('panel',-2),f('status'),'tellraw @a[distance=..12] "潮汐商港已升级至人机版，右键蓝色「人机＋」添加对手。"')
fn('place','execute if score #exists hb matches 1 run return 0',*place,'tag '+center+' add hb.estates',
   'execute unless entity @e[tag=hb.table,distance=..1] run return run '+f('board/clear'),
   *[setv(k,default) for k,_,_,default,*_ in settings],setv('panel',-2),f('reset'),setv('exists',1))
fn('settings/apply',op('limit','seconds'),op('limit','second','*='),setv('hundred',100),
    show('home','母港\n+',score('wage')),show('route','途经母港 +',score('wage')),
   *[cond(f'in{i}:1',cmd) for i in S for cmd in [op(f'money{i}','capital'),show(f'cash{i}',score('capital'))]],
   msg(score('maxround'),' 轮 · 初始 ',score('capital'),' · ',score('seconds'),' 秒 · 租金 ',score('rate'),'%'))
fn('settings/open','scoreboard players operation #editor hb = @s hb.seat',setv('phase',9),setv('field',1),
   *[cond(f'in{i}:1',show(f'stats{i}','')) for i in S],
   *[op('draft'+k,k) for k,*_ in settings],f('row'),f('settings/preview'))
fn('settings/preview',setv('timer',0),show('title',score('editor'),' 号正在设置 · ',score('field'),' / 5'),
   *[cond(f'field:{i}',show('status',name,'   ',score('draft'+k),' ',unit,f'    ({lo}–{hi})')) for i,(k,name,unit,_,lo,hi,step) in enumerate(settings,1)],
    msg('换项切换 · 加减调整 · 保存后生效'),
    *[cond(f'editor:{i}',f('cover/'+str(i))) for i in S],
    show('current',score('draftmaxround'),'轮  初始',score('draftcapital'),'  ',score('draftseconds'),'秒  母港+',score('draftwage'),'  租',score('draftrate'),'%'),
    show('clock','租 ',score('draftrate'),'%'),
   sound('block.note_block.hat'))
fn('settings/close',setv('phase',0),setv('timer',0),show('title','◆ 潮 汐 商 港 ◆'),show('current',''),f('settings/apply'),f('status'))
fn('settings/save',*[op(k,'draft'+k) for k,*_ in settings],sound('block.note_block.pling'),f('settings/close'))
fn('settings/input','execute unless score @s hb.seat = #editor hb run return 0',
   call('key:11','settings/close'),call('key:12','settings/save'),
   cond('key:7',add('field',1)),cond('field:6',setv('field',1)),
   setv('factor',1),'execute if predicate {condition:"minecraft:entity_properties",entity:"this",predicate:{flags:{is_sneaking:true}}} run '+setv('factor',5),
   *[cond(f'field:{i}',cmd) for i,(k,_,_,_,lo,hi,step) in enumerate(settings,1)
     for cmd in [setv('change',step),op('change','factor','*='),cond('key:8',op('draft'+k,'change','-=')),
                 cond('key:9',op('draft'+k,'change','+=')),cond(f'draft{k}:..{lo-1}',setv('draft'+k,lo)),cond(f'draft{k}:{hi+1}..',setv('draft'+k,hi))]],
   *[cond('key:10',setv('draft'+k,default)) for k,_,_,default,*_ in settings],f('settings/preview'))
def move(i,j):
    x,z=coords[j]
    return 'tp '+target(f'anchor{i}')+' '+xyz(x,.802,z)
def hide(i):return f(f'hide/{i}')
fn('arrange',*[cond(f'in{i}:1',f(f'pack/{i}')) for i in S])
for i in S:
    pawn=target(f'p{i}')
    fn(f'hide/{i}','effect give '+pawn+' invisibility infinite 0 true','tp '+pawn+' ~ ~0.53 ~','tp '+target(f'base{i}')+' ~ ~0.53 ~')
    place_pawn=spawn('mannequin',(0,.43,0),f'p{i} avatar',
       'immovable:1b,hide_description:1b,NoGravity:1b,Invulnerable:1b,Silent:1b,attributes:[{id:"minecraft:scale",base:0.085d}]')
    fn(f'skin/{i}','execute unless entity '+pawn+' run '+place_pawn,
       'execute unless entity '+target(f'base{i}')+' run '+box(0,.43,0,.052,.006,.052,colors[i-1]+'_concrete',f'base{i}'),
       'effect clear '+pawn+' invisibility',
       cond(f'bot{i}:1','return run data modify entity '+pawn+' profile set from entity @s profile'),
       'data modify storage harbor:skin player.id set from entity @s UUID',
       'data modify entity '+pawn+' profile set from storage harbor:skin player')
    layout=[setv('crowd',0),setv('idx',0)]
    for other in S:
        same=f'execute if score #in{other} hb matches 1 if score #pos{other} hb = #pos{i} hb run '
        layout.append(same+add('crowd',1))
        if other<i:layout.append(same+add('idx',1))
    for n in S:
        size=[.087,.076,.0625,.0625,.0625,.0625,.0625,.0625][n-1]
        for idx in range(n):
            cols=2 if n==4 else min(n,3)
            row=idx//cols
            dx=(idx%cols-(min(cols,n-row*cols)-1)/2)*(.078 if cols==2 else .063)
            dz=.032 if n<=3 else (row-((n-1)//cols)/2)*.056
            layout.append(call(f'crowd:{n} idx:{idx}',f'placepawn/{i}_{n}_{idx}'))
            at='execute at '+target(f'anchor{i}')+' run tp '
            fn(f'placepawn/{i}_{n}_{idx}',f'attribute {pawn} minecraft:scale base set {size}',
               at+pawn+' '+xyz(dx,.006,dz)+f' {90*((i-1)//2)} 0',
               at+target(f'base{i}')+' '+xyz(dx-.026,0,dz-.026))
    fn(f'pack/{i}',*layout)
def estate_item(j,slot,key):
    return 'data modify entity '+target(f'house{j}_{slot}')+' item.components."minecraft:item_model" set value "harbor:'+key+'"'
def paint(j,i):
    color=colors[i-1] if i else 'white'
    return ['data merge entity '+target(f'lot{j}')+' {block_state:{Name:"minecraft:'+color+'_concrete"}}',
            estate_item(j,3,f'estate/flag_{i}')]
def clear(j):return [*paint(j,0),estate_item(j,2,estate_key(j,0)),setv(f'level{j}',0),setv(f'owner{j}',0)]
def estate_sync(j):return f(f'estate/sync{j}')
for j in plots:
    fn(f'estate/sync{j}',
       *[cond(f'owner{j}:{i}',cmd) for i in range(9) for cmd in paint(j,i)],
       *[cond(f'level{j}:{l}',estate_item(j,2,estate_key(j,l))) for l in range(4)])
fn('board/estates',
   'execute store result score #loadedCells hb if entity @e[tag=hb.focus,distance=..3]',
   'execute unless score #loadedCells hb matches 64 run return 0',
   *[cmd for j in plots for flag in (False,True) for cmd in [
       'tp '+target(f'house{j}_{2+flag}')+' '+xyz(*estate_pos(j,flag)),
       'data merge entity '+target(f'house{j}_{2+flag}')+' {'+item_scale(.048 if flag else .062)+'}']],
   *[estate_sync(j) for j in plots],'tag '+center+' add hb.estates')
effects=['shield','coupon','boost','wind','fog','port']
fn('unseat',f('tools/end'),'execute as @e[tag=hb.mount] on passengers if entity @s[type=player] run ride @s dismount',
   'execute as @e[tag=hb.robot] run '+f('bot/despawn'),'execute as @a[tag=hb.reading] run '+f('view/clear'))
reset=[f('unseat'),f('reclaim'),f('cards/clear'),f('shuffle'),add('game',1),setv('phase',0),setv('opening',0),setv('count',0),setv('turn',0),setv('round',1),show('title','◆ 潮 汐 商 港 ◆'),show('current',''),show('clock',''),setv('second',20),
       *[setv(k+str(i),0) for i in S for k in effects]]
reset.extend([setv('bots',0),setv('scan',0),setv('sequence',0)])
for i in S:reset.extend([setv('in'+str(i),0),setv(f'bot{i}',0),setv(f'human{i}',0),setv(f'look{i}',0),hide(i),f(f'vacate/{i}')])
for j in plots:reset.extend(clear(j))
fn('reset',*reset,f('settings/apply'),f('status'))
fn('status',f('row'),f('stats'),f('tools/sync'),cond('phase:0',show('status','入座 ',score('count'),'/8   人机 ',score('bots'),'   满 2 人开局')),
   cond('phase:0',msg(score('maxround'),' 轮 · 初始 ',score('capital'),' · ',score('seconds'),' 秒 · 租金 ',score('rate'),'%')),
   cond('phase:0',show('title','潮汐商港  ·  右键面前的按钮')),
   *[cond(f'phase:0 human{i}:1',f('cover/'+str(i))) for i in S],
    show('clock',''),cond('phase:1',f('clock')),cond('phase:3',f('clock')),cond('phase:8',f('clock')),
      *[cond(f'phase:{p}',show('status','第 ',score('round'),' / ',score('maxround'),' 轮   ',score('turn'),' 号  ·  ',s)) for p,s in enumerate(['','手持骰子按 Q','航行中','右键绿宝石 / 屏障','交接中','','投掷中','风信 · 改道','右键绿 / 红染料','','快捷栏选牌','阅读事件牌']) if s],
     cond('phase:10',f('clock')),cond('opening:1 phase:1',show('status','定序 · ',score('turn'),' 号手持骰子按 Q')),
     cond('opening:1 phase:6',show('status','定序 · ',score('turn'),' 号投掷中')),
     *[cond(f'turn:{i} bot{i}:1 !phase:0 !phase:9',f('bot/status')) for i in S])
fn('clock',op('ticks','limit'),op('ticks','timer','-='),add('ticks',19),op('ticks','second','/='),show('clock',score('ticks'),' 秒'))
exec(Path('harbor-seats.py').read_text(encoding='utf8'))
die_match='minecraft:paper[minecraft:custom_data~{harbor_die:1b}]'
die_item='minecraft:paper[minecraft:custom_data={harbor_die:1b},minecraft:item_model="harbor:die",minecraft:max_stack_size=1,minecraft:custom_name={text:"商港骰子 · 按 Q 投出",italic:false,color:"gold"}]'
drop='@e[type=item,distance=..14,tag=!hb.flying,nbt={Item:{id:"minecraft:paper",components:{"minecraft:custom_data":{harbor_die:1b}}}}]'
fn('take','clear @s '+die_match,'tag @s remove hb.issued')
fn('reclaim',add('ticket',1),'execute as @a[tag=hb.issued] run '+f('take'),'kill @e[type=item_display,tag=hb.spin]')
fn('deal','execute as @a[distance=..10,gamemode=!spectator] if score @s hb.game = #game hb if score @s hb.seat = #turn hb run '+f('equip'))
fn('equip','tag @s add hb.issued','scoreboard players operation @s hb.ticket = #ticket hb',
   'data modify storage harbor:die active set from entity @s UUID',
   'execute if items entity @s hotbar.* '+die_match+' run return run '+msg('选中快捷栏里的骰子，朝空地按 Q 投出'),
   'execute if items entity @s weapon.offhand '+die_match+' run return run '+msg('请把副手骰子切换到主手，按 Q 投出'),
   'execute if items entity @s inventory.* '+die_match+' run return run '+msg('请把商港骰子移到快捷栏，按 Q 投出'),
   *['execute unless items entity @s '+slot+' * run return run item replace entity @s '+slot+' with '+die_item for slot in ['weapon.mainhand']+[f'hotbar.{i}' for i in range(9)]],
   msg('请在快捷栏留一个空位领取骰子'))
fn('thrown','execute unless data entity @s Thrower run return run kill @s',
   'execute unless data storage harbor:die active run return run kill @s',
   'data modify storage harbor:die actual set from entity @s Thrower',
   'execute store success score #different hb run data modify storage harbor:die actual set from storage harbor:die active',
   'execute unless score #different hb matches 0 run return run kill @s',
   'execute store result score #die hb run random value 1..6',
   'execute at @s run '+model('die',0,0,0,.32,'spin'),
   'execute at @s rotated as @a[tag=hb.issued,limit=1] run tp @e[type=item_display,tag=hb.spin,limit=1] ~ ~ ~ ~ 0',
   setv('phase',6),setv('timer',0),sound('entity.snowball.throw'),f('status'),msg('骰子已投出'),'kill @s')
# Quaternion animation in the thrower's horizontal frame. The final tilt presents
# the selected face to the thrower. Roll only once, before the flight.
def axis(k,degrees):
    a=math.radians(degrees)/2
    return tuple(math.sin(a) if j==k else 0 for j in range(3))+(math.cos(a),)
def mul(p,q):
    x,y,z,w=p
    a,b,c,d=q
    return (w*a+x*d+y*c-z*b,w*b-x*c+y*d+z*a,w*c+x*b-y*a+z*d,w*d-x*a-y*b-z*c)
up=[axis(0,0),axis(0,-90),axis(2,90),axis(2,-90),axis(0,90),axis(0,180)]
def animate(y,z,s,q,duration=2):
    quat=','.join(f'{v:.6f}f' for v in q)
    tr=item_scale(s).replace('left_rotation:[0f,0f,0f,1f]',f'left_rotation:[{quat}]').replace('translation:[0f,0f,0f]',f'translation:[0f,{y:.5f}f,{z:.5f}f]')
    return 'data merge entity @e[type=item_display,tag=hb.spin,limit=1] {start_interpolation:0,interpolation_duration:'+str(duration)+','+tr+'}'
frames=[]
for k in range(1,10):
    t=k/9
    frames.append(cond(f'timer:{2*k-1}',animate(1.85*t*(1-t)-.37*t,.98*t,.32+.24*t,mul(axis(0,540*t),axis(2,360*t)))))
for d,face in enumerate(up,1):
    for tick,h,dist,pitch in [(19,-.27,1.03,-26),(22,-.39,1.07,-51),(25,-.355,1.08,-55)]:
        frames.append(cond(f'timer:{tick} die:{d}',animate(h,dist,.56,mul(axis(0,pitch),face),3)))
fn('flight',add('timer',1),*frames,cond('timer:19',sound('block.wooden_button.click_on')),
   cond('timer:26',msg(score('turn'),' 号掷出 ',score('die'),' 点')),cond('timer:26',sound('block.note_block.pling')),call('timer:40..','roll'))
fn('miss',f('reclaim'),cond('opening:1',setv('die',0)),call('opening:1','order/record'),msg(score('turn'),' 号超时，本回合跳过'),f('endturn'))
def expired(p,action):
    return f'execute if score #phase hb matches {p} if score #timer hb >= #limit hb run return run '+f(action)
fn('board/refresh',
   'execute unless entity @e[tag=hb.surface,distance=..1] run return 0',
   'execute store result score #tilesLoaded hb if entity @e[tag=hb.focus,distance=..3]',
   'execute store result score #chairsLoaded hb if entity @e[tag=hb.mount,distance=..4]',
   'execute unless score #tilesLoaded hb matches 64 run return 0',
   'execute unless score #chairsLoaded hb matches 8 run return 0',
   *['execute as @e[tag=hb.all,type='+kind+',distance=..5] run data remove entity @s brightness' for kind in ['item_display','block_display']],
   'execute as @e[tag=hb.all,type=text_display,distance=..5] run data merge entity @s {brightness:{block:14,sky:15}}',
   *['data merge entity '+target(tag)+' {brightness:{block:14,sky:15}}' for tag in ('tide','guild','spin','reveal')],
   'execute as @e[tag=hb.focus,distance=..3] run data merge entity @s {Rotation:[0f,-90f],billboard:"vertical",'+scale(.186,.186,.186).replace('translation:[0f,0f,0f]','translation:[0f,-0.046f,0f]')+'}',
   *['data merge entity '+target(f'chair{i}')+' {'+chair_tr+'}' for i in S],
   'execute as @e[tag=hb.mount,distance=..4] run data merge entity @s {height:0.97f}',
   'tag '+center+' add hb.raised')
fn('loop',cond('phase:0','execute unless entity @e[tag=hb.surface,distance=..1] run '+f('board/upgrade64')),
   'execute unless entity @e[tag=hb.center,tag=hb.raised,distance=..1] run '+f('board/refresh'),
   'execute unless entity @e[tag=hb.center,tag=hb.estates,distance=..1] run '+f('board/estates'),
   cond('guard:1..',add('guard',-1)),'execute as @e[tag=hb.hit,distance=..6] if data entity @s interaction run '+f('click'),
   add('scan',1),cond('scan:4..',f('view/tick')),
   *[cond(f'turn:{i} bot{i}:1',f('bot/think')) for i in S],
   cond('wait:1..',add('wait',-1)),
   'execute as @a[scores={hb.use=1..},tag=hb.tools,distance=..5,gamemode=!spectator] run '+f('tools/use'),
   'kill @e[type=item,distance=..10,nbt={Item:{components:{"minecraft:custom_data":{harbor_action:1b}}}}]',
   'execute as @a[tag=hb.card] if items entity @s weapon.mainhand minecraft:paper[minecraft:custom_data~{harbor_card:1b}] run '+f('cards/look'),
   cond('phase:3 rem:0',f('tools/retry')),cond('phase:8 rem:0',f('tools/retry')),cond('phase:10..11 rem:0',f('tools/retry')),
   'kill @e[type=item,distance=..14,nbt={Item:{components:{"minecraft:custom_data":{harbor_card:1b}}}}]',
   cond('phase:9',add('timer',1)),call('phase:9 timer:1200..','settings/close'),
   cond('phase:10..12',add('timer',1)),cond('phase:10..11',op('rem','timer')),cond('phase:10..11',op('rem','second','%=')),
   cond('phase:11 rem:0',f('cards/deliver')),
   cond('phase:10 rem:0',f('clock')),expired(10,'cards/auto'),call('phase:11 timer:120..','resolve'),
   call('phase:12 timer:50..','next'),
   'execute as '+drop+' if score #phase hb matches 1 run '+f('thrown'),
   'execute unless score #phase hb matches 1 run kill '+drop,
   call('phase:6','flight'),
   cond('phase:1..4',add('timer',1)),cond('phase:1..3',op('rem','timer')),cond('phase:1..3',op('rem','second','%=')),
   cond('phase:1 rem:0',f('clock')),cond('phase:1 rem:0',f('deal')),cond('phase:3 rem:0',f('clock')),
    expired(1,'miss'),expired(3,'skip'),
   cond('phase:7..8',add('timer',1)),cond('phase:8',op('rem','timer')),cond('phase:8',op('rem','second','%=')),
    cond('phase:8 rem:0',f('clock')),expired(8,'choice/red'),
   call('phase:7 timer:55..','land'),call('phase:4 timer:35..','next'),call('phase:2 timer:6..','step'))
fn('click',*[f'execute if entity @s[tag=hb.k{k}] run '+setv('key',k) for k in keys],
   setv('buttonseat',0),*[f'execute if entity @s[tag=hb.ownerseat{i}] run '+setv('buttonseat',i) for i in S],
   'execute on target if entity @s[type=player,distance=..5,gamemode=!spectator] run '+f('press'),'data remove entity @s interaction')
fn('press',call('buttonseat:0','input'),cond('guard:1..','return 0'),
   'execute unless score @s hb.game = #game hb run return 0',
   'execute unless score @s hb.seat = #buttonseat hb run return 0',setv('guard',5),f('input'))
fn('input',
    'execute unless score @s hb.game = #game hb run scoreboard players set @s hb.seat 0',
    *[call(f'key:{20+i}',f'chair/{i}') for i in S],
   *[f'execute if score #phase hb matches 0 if score #key hb matches 0 if score @s hb.seat matches 0 if score #in{i} hb matches 0 run return run '+f(f'join/{i}') for i in S],
   'execute unless score @s hb.seat matches 1..8 run return 0',
    call('key:6 phase:5','reset'),
    call('phase:0 key:16','bot/add'),call('phase:0 key:17','bot/remove'),
   call('phase:9','settings/input'),call('phase:0 key:3','settings/open'),
   *[f'execute if score #phase hb matches 0 if score #key hb matches 1 if score @s hb.seat matches {i} run return run '+f(f'leave/{i}') for i in S],
   call('key:2 phase:0 count:2..','start'),
   'execute unless score @s hb.seat = #turn hb run return 0',
   call('phase:10 key:13','cards/tide'),call('phase:10 key:14','cards/guild'),call('phase:11 key:15','resolve'),
   call('phase:8 key:4','choice/green'),call('phase:8 key:5','choice/red'),
   call('phase:3 key:4','buy'),call('phase:3 key:5','skip'))
fn('skip',msg(score('turn'),' 号放弃本次交易'),f('endturn'))
for i in S:
    fn(f'join/{i}',f'scoreboard players set @s hb.seat {i}','scoreboard players operation @s hb.game = #game hb',
        setv(f'in{i}',1),add('count',1),op(f'money{i}','capital'),setv(f'land{i}',0),setv(f'pos{i}',0),f(f'skin/{i}'),move(i,0),f('arrange'),
        f'tag @e[tag=hb.panel{i}] add hb.live',setv('panel',-2),
        cond(f'bot{i}:0',setv(f'human{i}',1)),'tag @s add hb.joining',show(f'line{i}',seat(i),' ',{'selector':'@a[tag=hb.joining,limit=1]'}),'tag @s remove hb.joining',show(f'cash{i}',score('capital')),sound('block.note_block.pling'),f('status'),
        'execute if entity @s[type=player] run '+f(f'sit/{i}'))
    fn(f'leave/{i}',setv(f'in{i}',0),setv(f'human{i}',0),add('count',-1),'scoreboard players set @s hb.seat 0',hide(i),f('arrange'),show(f'line{i}',seat(i),' · 空席'),show(f'cash{i}',''),f('status'),
       'execute if score #bots hb matches 1.. if score #count hb = #bots hb run return run '+f('reset'),
       f(f'vacate/{i}'),f('row/0'),'execute as '+target(f'chairhit{i}')+' on passengers run ride @s dismount')
fn('start',setv('opening',1),setv('turn',0),op('seats','count'),setv('cursor',0),
   show('title','开局定序 · 点数高者先行'),
   *[cmd for i in S for cmd in [setv(f'roll{i}',-1),setv(f'order{i}',0),cond(f'in{i}:1',show(f'cash{i}','待投'))]],f('order/prompt'))
fn('order/prompt',add('turn',1),call('turn:9','order/sort'),
   *[call(f'turn:{i} in{i}:0','order/prompt') for i in S],
   setv('phase',1),setv('timer',0),'data remove storage harbor:die active',
   sound('block.note_block.chime'),f('status'),msg('本次只定顺序，不移动棋子'),f('deal'))
fn('order/record',*[cond(f'turn:{i}',cmd) for i in S for cmd in [op(f'roll{i}','die'),show(f'cash{i}',score('die'),' 点')]],f('order/prompt'))
for i in S:
    fn(f'order/rank{i}',setv('rank',1),
       *[f'execute if score #roll{j} hb {">=" if j<i else ">"} #roll{i} hb run '+add('rank',1) for j in S if j!=i],
       *[cond(f'rank:{j}',setv(f'order{j}',i)) for j in S])
fn('order/sort',*[cond(f'in{i}:1',f(f'order/rank{i}')) for i in S],
   *[cond(f'seats:{n}',show('title','顺序  ',score('order1'),*[part for r in range(2,n+1) for part in [' › ',score('order'+str(r))]])) for n in range(2,9)],
   setv('phase',12),setv('opening',0),setv('timer',0),show('clock',''),show('current',''),
   show('status','定序完成 · 即将开始第一轮'),msg('同点按座号从小到大，超时记 0 点'))
fn('next',call('count:..1','finish'),add('cursor',1),
   'execute if score #cursor hb > #seats hb run '+add('round',1),
   'execute if score #cursor hb > #seats hb run '+setv('cursor',1),
   'execute if score #round hb > #maxround hb run return run '+f('finish'),
   *[cond(f'cursor:{r}',op('turn',f'order{r}')) for r in S],
   *[call(f'turn:{i} in{i}:0','next') for i in S],
   'execute as @a[tag=hb.card] if score @s hb.seat = #turn hb run '+f('cards/take'),
   *[cond(f'in{i}:1',show(f'cash{i}',score(f'money{i}'))) for i in S],
   *[cond(f'turn:{i}',op(k,f'{k}{i}')) for i in S for k in ['money','land','pos']],
      setv('notice',0),
    setv('phase',1),setv('timer',0),'data remove storage harbor:die active',sound('block.note_block.chime'),f('status'),msg('选中快捷栏里的骰子，朝空地按 Q 投出'),f('deal'))
fn('roll',f('reclaim'),call('opening:1','order/record'),f('sail'))
def active_effect(key,cmd):
    return [cond(f'turn:{i} {key}{i}:1..',cmd(i)) for i in S]
fn('sail',op('left','die'),setv('phase',2),setv('timer',-14),
   *active_effect('wind',lambda i:add('left',2)),*active_effect('wind',lambda i:add('wind'+str(i),-1)),
   *active_effect('fog',lambda i:add('left',-1)),*active_effect('fog',lambda i:add('fog'+str(i),-1)),
   cond('left:..0',setv('left',1)),msg(score('turn'),' 号掷出 ',score('die'),' 点 · 前进 ',score('left'),' 格'),f('status'))
fn('salary',op('bonus','wage'),*active_effect('port',lambda i:add('bonus',200)),
   *active_effect('port',lambda i:add('port'+str(i),-1)),op('money','bonus','+='),setv('pos',0),
   msg('途经母港，领取 ',score('bonus'),' 币'))
fn('move',*[cond(f'turn:{i}',cmd) for i in S for cmd in [op(f'pos{i}','pos'),f(f'move/{i}')]],f('arrange'))
fn('land',*[call(f'pos:{j}',f'tile/{j}') for j in range(length)])
fn('step',setv('timer',0),add('pos',1),add('left',-1),cond(f'pos:{length}',f('salary')),
   f('move'),sound('block.note_block.hat'),call('left:0','land'))
for i in S:fn(f'move/{i}',*[cond(f'pos:{j}',move(i,j)) for j in range(length)])
fn('rent',op('rent','rate','*='),op('rent','hundred','/='))
for j,name in enumerate(tiles):
    if j not in plots:
        delta=stops.get(j)
        if delta is None:fn(f'tile/{j}',f('event'))
        else:fn(f'tile/{j}',add('money',delta),msg(name+f'  {delta:+} 币') if j else '',f('endturn'))
        continue
    price=plots[j]
    fn(f'tile/{j}',op('owner',f'owner{j}'),op('level',f'level{j}'),setv('price',price),setv('rent',price//2),
       cond('level:2',setv('rent',price)),cond('level:3',setv('rent',price*2)),f('rent'),
       'execute unless score #owner hb matches 0 unless score #owner hb = #turn hb run return run '+f('pay'),
       cond('level:3',msg(name+' 已满级')),call('level:3','endturn'),
        cond('level:1..',setv('price',price//2)),cond('level:1',setv('rent',price)),cond('level:2',setv('rent',price*2)),cond('level:1..',f('rent')),
        *active_effect('coupon',lambda i:add('price',-80)),
        'execute if score #money hb < #price hb run '+msg(name+' 余额不足，需要 ',score('price'),' 币'),
       'execute if score #money hb < #price hb run return run '+f('endturn'),
       setv('phase',3),setv('timer',0),f('save'),f('status'),
       *[cond(f'level:{l}',msg(name+' · '+s+' ',score('price'),' 币  |  新租金 ',score('rent'))) for l,s in enumerate(['买地','建二级','建三级'])])
    fn(f'build/{j}',op(f'owner{j}','turn'),op(f'level{j}','level'),
        cond('level:1',setv(f'basis{j}',0)),op(f'basis{j}','price','+='),*[cond(f'level:{l}',op(f'cost{j}_{l}','price')) for l in [2,3]],
       estate_sync(j),
       msg(score('turn'),' 号 · '+name+' 升至 ',score('level'),' 级，花费 ',score('price')))
fn('buy',*active_effect('coupon',lambda i:add(f'coupon{i}',-1)),op('money','price','-='),op('land','price','+='),add('level',1),
   *[cond(f'pos:{j}',f(f'build/{j}')) for j in plots],sound('block.amethyst_block.chime'),f('endturn'))
fn('waive',*active_effect('shield',lambda i:add(f'shield{i}',-1)),msg('免租通行证生效 · 免付 ',score('rent'),' 币'),f('endturn'))
fn('pay',*active_effect('shield',lambda i:'return run '+f('waive')),
   *[cond(f'owner:{i} boost{i}:1..',cmd) for i in S for cmd in [op('rent','rent','+='),add(f'boost{i}',-1)]],
   op('paid','rent'),op('paid','money','<'),op('money','rent','-='),
   *[cond(f'owner:{i}',op(f'money{i}','paid','+=')) for i in S],
   msg(score('turn'),' 号向 ',score('owner'),' 号付租 ',score('paid'),' 币'),sound('entity.experience_orb.pickup'),f('endturn'))
exec(Path('harbor-events.py').read_text(encoding='utf8'))
exec(Path('harbor-library.py').read_text(encoding='utf8'))
exec(Path('harbor-bots.py').read_text(encoding='utf8'))
exec(Path('harbor-view.py').read_text(encoding='utf8'))
fn('save',*[cond(f'turn:{i}',op(k+str(i),k)) for i in S for k in ['money','land','pos']],
   *[cond(f'in{i}:1',show(f'cash{i}',score(f'money{i}'))) for i in S])
fn('endturn',f('save'),cond('money:..-1',f('bust')),setv('phase',4),setv('timer',0),cond('notice:1',setv('timer',-50)),f('status'))
fn('bust',add('count',-1),msg(score('turn'),' 号破产，名下土地重新开放'),
    *[cond(f'turn:{i}',cmd) for i in S for cmd in [setv(f'in{i}',0),hide(i),show(f'cash{i}','破产'),show(f'stats{i}','')]],
    f('arrange'),
   *[f'execute if score #owner{j} hb = #turn hb run '+cmd for j in plots for cmd in clear(j)])
fn('finish',setv('phase',5),setv('best',-1),
   *[cond(f'in{i}:1',cmd) for i in S for cmd in [op('value',f'money{i}'),op('value',f'land{i}','+='),
       'execute if score #value hb > #best hb run '+setv('winner',i),op('best','value','>'),show(f'cash{i}',score('value'))]],
      f('row'),f('tools/end'),f('stats'),show('current',''),show('clock',''),sound('ui.toast.challenge_complete'),show('status','冠军 · ',score('winner'),' 号    总资产 ',score('best')),msg('已显示总资产  ·  重置保留本桌设置'),
      *[cond(f'human{i}:1',f('cover/'+str(i))) for i in S])
for i in S:
    fn(f'cover/{i}',*[f'data modify entity @e[tag=hb.panel{i},tag=hb.{tag},limit=1] text set value ""' for tag in ['title','news']],
       cond('phase:0',show(f'stats{i}',score('maxround'),'轮  初始',score('capital'),'  ',score('seconds'),'秒  租',score('rate'),'%')))

out=Path('成品/潮汐商港')
out.mkdir(parents=True,exist_ok=True)
shutil.make_archive(str(out/'Harbor-26.2'),'zip',root)
rp=Path('build/harbor-resources')
sources=Path('build/harbor-sources')
for folder in (rp,sources):
    if folder.exists():shutil.rmtree(folder)
    folder.mkdir()
(rp/'pack.mcmeta').write_text(js(dict(pack=dict(min_format=[88,0],max_format=[88,0],description='潮汐商港 · 八席方桌 · 64 格海湾棋盘'))),encoding='utf8')
assets=rp/'assets/harbor'
shutil.copytree('harbor-skins',assets/'textures/entity/crew')
shutil.copyfile('harbor-credits.txt',rp/'skin-credits.txt')
shutil.copyfile('build/crew-preview.png',out/'人机皮肤预览.png')
for path in ['textures/item','items','models/item']:(assets/path).mkdir(parents=True)
texture=base64.b64decode(bb['png'].split(',')[1])
(assets/'textures/item/harbor.png').write_bytes(texture)
(sources/'harbor.png').write_bytes(texture)
chart=base64.b64decode(bb['chart'].split(',')[1])
(assets/'textures/item/chart.png').write_bytes(chart)
(sources/'chart.png').write_bytes(chart)
assert len(bb['models'])==28 and len(coords)==len(set(coords))==length
for key,files in bb['models'].items():
    project=json.loads(files['project'])
    java=json.loads(files['java'])
    assert project['textures'][0]['source']==bb['png']
    assert java['textures']['0']=='harbor:item/harbor'
    assert all(face['texture'] in (['#0','#1'] if key=='table' else ['#0']) for e in java['elements'] for face in e['faces'].values())
    assert all(0<=v<=16 for e in java['elements'] for face in e['faces'].values() for v in face['uv'])
    assert all(-16<=v<=32 for e in java['elements'] for k in ['from','to'] for v in e[k])
    if key=='die':
        for d,q in enumerate(up,1):
            pips=[e for e in java['elements'] if e['name']==f'点数 {d}']
            assert len(pips)==d
            for e in pips:
                pos=tuple((a+b)/2-8 for a,b in zip(e['from'],e['to']))+(0,)
                assert abs(mul(mul(q,pos),(-q[0],-q[1],-q[2],q[3]))[1]-5)<.001
    if key=='table' or key.startswith('panel'):
        # Opposite-facing seams are expected; overlapping outward faces flicker.
        for a,b in itertools.combinations(java['elements'],2):
            for axis_id in range(3):
                if not any(a[k][axis_id]==b[k][axis_id] for k in ['from','to']):continue
                assert any(min(a['to'][j],b['to'][j])<=max(a['from'][j],b['from'][j])
                           for j in range(3) if j!=axis_id),('coplanar',a['name'],b['name'],axis_id)
    if key=='table':
        assert project['textures'][1]['source']==bb['chart'] and java['textures']['1']=='harbor:item/chart'
        assert sum(e['name']=='航标底' for e in java['elements'])==length
        for e in java['elements']:
            if e['to'][1]<=8.16 or e['name'] in ['风信宝石','航标底','顺航箭头']:continue
            for x,z in coords:
                assert any(e['from'][k]>=8+v*8/zoom+1 or e['to'][k]<=8+v*8/zoom-1 for k,v in [(0,x),(2,z)]),(e['name'],x,z)
        cells=[e for e in java['elements'] if e['name'].endswith('珐琅')]
        assert len(cells)==length
        for e,(x,z) in zip(cells,coords):
            assert all(abs((e['from'][k]+e['to'][k]-16)*zoom/16-v)<1e-5 for k,v in [(0,x),(2,z)])
    java['format_version']='26.2'
    java['textures']['particle']='#0'
    (sources/(key+'.bbmodel')).write_text(files['project'],encoding='utf8')
    (assets/f'models/item/{key}.json').write_text(js(java),encoding='utf8')
    (assets/f'items/{key}.json').write_text(js(dict(model=dict(type='minecraft:model',model='harbor:item/'+key))),encoding='utf8')
faces=json.loads(Path('build/hb-faces.json').read_text(encoding='utf8'))
assert faces['cards']==cardinfo and len(faces['faces'])==60
(out/'事件牌预览.png').write_bytes(base64.b64decode(faces['preview'].split(',')[1]))
for n,png in enumerate(faces['faces'],1):
    key=f'card_{n:02}'
    tex=base64.b64decode(png.split(',')[1])
    (assets/f'textures/item/{key}.png').write_bytes(tex)
    shape={'from':[2.1,.12,7.92],'to':[13.9,15.88,8.08],'shade':False,
           'faces':{side:{'uv':[2.1,.12,13.9,15.88] if side in ['north','south'] else [2.3,.32,2.36,.39],'texture':'#0'} for side in ['north','south','up','down','east','west']}}
    # ItemInHandRenderer offsets the resting hand by (±.56,-.52,-.72).
    # The client mirrors model X for the left hand.
    display={side+'_'+hand+'hand':dict(scale=[s]*3,rotation=[0,0,0],translation=[-8.96,8.32,0] if side=='firstperson' else [0,0,0]) for hand in ['left','right'] for side,s in [('firstperson',.48),('thirdperson',.35)]}
    display['ground']={'scale':[.35]*3,'translation':[0,0,0]}
    java={'textures':{'0':'harbor:item/'+key,'particle':'#0'},'gui_light':'front','elements':[shape],'display':display}
    (assets/f'models/item/{key}.json').write_text(js(java),encoding='utf8')
    (assets/f'items/{key}.json').write_text(js(dict(model=dict(type='minecraft:model',model='harbor:item/'+key))),encoding='utf8')
library_font(assets)
exec(Path('harbor-estates.py').read_text(encoding='utf8'))
shutil.make_archive(str(out/'Harbor-26.2-Resources'),'zip',rp)
shutil.make_archive(str(out/'Harbor-Blockbench'),'zip',sources)

test=Path('harbor-tests/check')
if test.exists():shutil.rmtree(test)
shutil.copytree(root,test)
root=test
write('data/harbor/test_instance/check.json',js(dict(type='minecraft:function',environment='harbor:test',function='minecraft:always_pass',max_ticks=10,required=True,setup_ticks=100,structure='minecraft:empty')))
write('data/harbor/test_environment/test.json',js(dict(type='minecraft:all_of',definitions=[
    dict(type='minecraft:game_rules',rules={'minecraft:max_command_sequence_length':3000000}),
    dict(type='minecraft:function',setup='harbor:test')])))
fn('test',f('load'),'forceload add 8 8','schedule function harbor:run 60t')
fn('run','execute positioned 8 80 8 run '+f('simulate'))
def check(t,s):return cond(t,'say HARBOR_'+s)
def click(k):return [setv('key',k),f('input')]
def estate_test(j,l,i):
    return (f'execute if items entity {target(f"house{j}_2")} contents minecraft:paper[minecraft:item_model="harbor:{estate_key(j,l)}"] '
            f'if items entity {target(f"house{j}_3")} contents minecraft:paper[minecraft:item_model="harbor:estate/flag_{i}"] '
            'if data entity '+target(f'lot{j}')+' {block_state:{Name:"minecraft:'+('white' if not i else colors[i-1])+'_concrete"}} run ')
fn('estatecheck',setv('estates',0),
   *[estate_test(j,0,0)+add('estates',1) for j in plots],
   *[cmd for k,j in enumerate(plots) for cmd in [setv(f'owner{j}',1+k%8),setv(f'level{j}',1+k%3)]],
   'tag '+center+' remove hb.estates',f('board/estates'),
   *[estate_test(j,1+k%3,1+k%8)+add('estates',1) for k,j in enumerate(plots)],
   f('reset'),*[estate_test(j,0,0)+add('estates',1) for j in plots],
   check('estates:120','ESTATES'))
fn('simulate',f('board/clear'),f('create'),check('exists:1','CREATED'),
   f('estatecheck'),
   'data merge entity '+target('table')+' {brightness:{block:8,sky:10}}',
   'data merge entity '+target('chairhit1')+' {height:0.82f}',
   'data merge entity '+target('focus1')+' {Rotation:[0f,-52f]}',f('board/refresh'),
   'execute store result score #high hb if entity @e[tag=hb.mount,nbt={height:0.97f}]',
   'execute store result score #flat hb if entity @e[tag=hb.focus,nbt={Rotation:[0f,-90f],brightness:{block:14,sky:15}}]',
   'execute if score #high hb matches 8 if score #flat hb matches 64 unless data entity '+target('table')+' brightness run say HARBOR_LIGHTING',
   'execute store result score #models hb if entity @e[type=item_display,tag=hb.all,distance=..4]',check('models:107','MODELS'),
   'execute store result score #plaques hb if entity @e[type=item_display,tag=hb.plaque,distance=..4]',check('plaques:8','PLAQUES'),
   'execute if entity @e[tag=hb.table,nbt={item:{components:{"minecraft:item_model":"harbor:table"}}},distance=..2] run say HARBOR_TABLE',
   'execute store result score #hits hb if entity @e[tag=hb.control,tag=hb.hit,distance=..6]',check('hits:0','BOARD'),
   'execute store result score #chairs hb if entity @e[tag=hb.mount,distance=..4]',
   'execute store result score #stats hb if entity @e[tag=hb.news,distance=..4]',check('chairs:8 stats:8','CHAIRS'),
   *[spawn('marker',(0,0,0),f'test{i}','data:{}') for i in S],
   *[f'execute as {target("test"+str(i))} run '+f('tryjoin') for i in S],
   check('count:8','FULL'),
    'execute if entity @e[type=mannequin,tag=hb.p8,nbt={attributes:[{id:"minecraft:scale",base:0.0625d}]}] run say HARBOR_CROWD',
    'data modify storage harbor:check uuid set from entity '+target('test8')+' UUID',
    'execute store success score #diff hb run data modify storage harbor:check uuid set from entity '+target('p8')+' profile.id',
    'execute if data entity '+target('p8')+' profile.id if score #diff hb matches 0 run say HARBOR_SKIN',
    'execute if items entity '+target('coins1')+' contents minecraft:paper[minecraft:item_model="harbor:gold3"] run say HARBOR_GOLD',
    setv('land1',2400),f('info/1'),'execute if items entity '+target('coins1')+' contents minecraft:paper[minecraft:item_model="harbor:gold5"] run say HARBOR_RICH',f('reset'),
   *[f'execute as {target("test"+str(i))} run '+f('tryjoin') for i in [1,2]],
   'execute as '+target('test1')+' run '+f('testplay'),
   check('turn:1 phase:4 money1:1020 owner1:1 level1:1','BUY'),
    'execute if entity @e[type=mannequin,tag=hb.p1,nbt={attributes:[{id:"minecraft:scale",base:0.087d}]}] run say HARBOR_SOLO',
   'data modify storage harbor:check cash set from entity '+target('cash1')+' text',
   'function harbor:output with storage harbor:check',
   f('next'),setv('die',1),f('sail'),f('step'),check('money1:1110 money2:1110 turn:2','RENT'),
    f('next'),setv('pos',length-1),setv('die',2),f('sail'),f('step'),check('pos:0 money:1350 left:1','LAP'),f('step'),f('buy'),
   check('round:2 level1:2 money1:1260 land1:270','BUILD'),
   f('next'),setv('money',1),setv('pos',3),f('tile/3'),check('phase:4','FUNDS'),
    f('next'),setv('money',-1),f('endturn'),f('next'),check('phase:5 count:1 owner1:0 winner:2','BUST'),
    'execute if entity @e[tag=hb.coins1,nbt={transformation:{scale:[0f,0f,0f]}}] run say HARBOR_EMPTY',
   f('reset'),*[f'execute as {target("test"+str(i))} run '+f('tryjoin') for i in S],
   f('start'),f('ready'),'data modify storage harbor:die active set from entity '+target('test1')+' UUID',f('fake2'),f('loop'),check('phase:1','AUTH'),
   'summon item ~ ~1 ~ {Tags:["hb.plain","hb.all"],Item:{id:"minecraft:paper",count:1}}',
   'data modify entity '+target('plain')+' Thrower set from entity '+target('test1')+' UUID',f('loop'),
   'execute if score #phase hb matches 1 if entity '+target('plain')+' run say HARBOR_PLAIN',
   f('fake1'),f('loop'),check('phase:6','THROW'),op('result','die'),
   'execute if entity @e[tag=hb.spin,nbt={item:{components:{"minecraft:item_model":"harbor:die"}}}] run say HARBOR_FLIGHT',
   *[f('loop') for _ in range(25)],
   'execute if entity @e[tag=hb.spin,nbt={transformation:{translation:[0.0f,-0.355f,1.08f]}}] if score #result hb = #die hb run say HARBOR_SETTLE',
   *[f('loop') for _ in range(14)],check('phase:2 die:1..6','ROLL'),
   'execute unless entity @e[tag=hb.spin] if score #result hb = #left hb run say HARBOR_RESULT',
   op('before','die'),f('fake1'),f('loop'),
   'execute if score #phase hb matches 2 if score #before hb = #die hb unless entity @e[tag=hb.mock] run say HARBOR_ONCE',
   setv('phase',1),setv('timer',899),f('loop'),check('phase:4 pos:0','TIMEOUT'),
   setv('pos',1),f('tile/1'),setv('timer',899),f('loop'),check('phase:4 owner1:0','SKIP'),
    f('next'),*[f('auto') for _ in range(127)],check('phase:5 round:17 panel:5','FINISH'),f('decktest'),f('settingstest'),f('ordertest'),f('cardtest'),f('seattest'),f('bottest'),
   'execute positioned 3000 80 -3000 run '+f('remove'),'execute unless entity @e[tag=hb.all] if score #exists hb matches 0 run say HARBOR_REMOTE',
   setv('exists',1),f('create'),check('exists:1','RECOVER'),
   'execute if data storage harbor:board pos{x:8,y:80,z:8} run say HARBOR_LOCATION',
   'kill @e[tag=hb.center]',f('create'),'execute if entity @e[tag=hb.center] run say HARBOR_MISSING',
   'execute in minecraft:the_nether positioned ~1000 ~ ~1000 run '+f('remove'),
   'execute unless entity @e[tag=hb.all] if score #exists hb matches 0 run say HARBOR_DIMENSION',
   'data modify storage harbor:board pos set value {x:2000000,y:80,z:2000000}',setv('exists',1),f('create'),
   'execute unless entity @e[tag=hb.center] if score #exists hb matches 1 run say HARBOR_UNLOADED',
   f('remove'),f('create'),'summon marker ~ ~ ~ {Tags:["hb.all","hb.center","hb.obsolete"]}',
   'summon block_display ~ ~ ~ {Tags:["hb.all","hb.obsolete"]}',f('board/sweep'),
   'execute if entity @e[tag=hb.center] if entity @e[tag=hb.table] if entity @e[tag=hb.hit] unless entity @e[tag=hb.obsolete] run say HARBOR_REPLACED',
   f('remove'),f('remove'),'execute unless entity @e[tag=hb.all] run say HARBOR_CLEAN')
fn('tryjoin',*click(0),*click(0))
fn('cardtest',model('card_01',0,1,0,1,'cardcheck'),setv('verified',0),
   *[cmd for n,item in enumerate(carditems,1) for cmd in [
       'item replace entity '+target('cardcheck')+' contents with '+item,
       'execute if data entity '+target('cardcheck')+' item.components."minecraft:lore"[2] if data entity '+target('cardcheck')+' item.components."minecraft:custom_name" if items entity '+target('cardcheck')+f' contents minecraft:paper[minecraft:item_model="harbor:card_{n:02}",minecraft:custom_data~{{harbor_card:1b,number:{n}}}] run '+add('verified',1)]],
    check('verified:60','ITEMS'))
def press(i,k):
    return [setv('key',k),'execute as '+target(f'test{i}')+' run '+f('input')]
dummy=target('consumer')
fn('bottest',f('reset'),*press(1,21),'kill @e[tag=hb.surface]','kill @e[tag=hb.control]',
   'scoreboard players reset #human1 hb','scoreboard players reset #bot1 hb',
   'tag @e[tag=hb.focus] remove hb.focus','tag @e[tag=hb.focus1] remove hb.focus1',f('loop'),
   'execute if entity @e[tag=hb.ownerseat1,tag=hb.k16] if entity @e[tag=hb.focus1,tag=hb.focus] if score #human1 hb matches 1 run say HARBOR_MIGRATED',
   *press(1,16),check('count:2 bots:1 bot5:1 human1:1','BOT'),
   'execute as '+target('robot5')+' on vehicle if entity @s[tag=hb.chairhit5] run say HARBOR_SEATED',
   'data modify storage harbor:check profile set from entity '+target('robot5')+' profile',
   'function harbor:profileout with storage harbor:check',
   'execute store success score #different hb run data modify storage harbor:check profile set from entity '+target('p5')+' profile',
   'execute if score #different hb matches 0 if data storage harbor:check profile.texture run say HARBOR_MATCH',
   *[cmd for _ in range(7) for cmd in press(1,16)],check('count:8 bots:7','BOTFULL'),
   'execute '+''.join(f'unless score #look{i} hb = #look{j} hb ' for i,j in itertools.combinations(range(2,9),2))+'run say HARBOR_UNIQUE',
   *[cmd for _ in range(6) for cmd in press(1,17)],check('count:2 bots:1 bot5:1','BOTLESS'),
   *press(1,2),*press(1,17),setv('die',1),f('roll'),setv('timer',20),f('loop'),check('phase:6 turn:5 die:1..6 bots:1','BOTROLL'),
   setv('timer',39),f('loop'),check('phase:12 roll5:1..6','BOTORDER'),
   setv('order1',5),setv('order2',1),f('next'),setv('pos',1),f('tile/1'),setv('timer',25),f('loop'),check('owner1:5 money5:1020','BOTBUY'),
   setv('pos',2),f('event'),setv('timer',20),f('loop'),check('phase:11','BOTDRAW'),
   setv('event',36),setv('timer',70),f('loop'),setv('timer',24),f('loop'),check('phase:4 shield5:1','BOTPICK'),
   setv('money',190),setv('pos',3),f('tile/3'),setv('timer',25),f('loop'),check('phase:4 owner3:0','BOTSKIP'),
   f('next'),check('turn:1 phase:1','HUMAN'),
   setv('seen',0),*[cmd for side in range(4) for j in range(length) for cmd in [setv('view',-1),setv('depth',0),
       'execute as '+target('test1')+' positioned '+xyz(local(side,-.604,2.58)[0],2.18,local(side,-.604,2.58)[1])+' facing entity '+target(f'focus{j}')+' feet run '+f('view/march'),
       cond(f'view:{j}',add('seen',1))]],check('seen:256','SIGHT'),
   setv('view',-1),setv('depth',0),'execute as '+target('test1')+' positioned ~-0.604 ~2.18 ~2.58 facing entity '+target('plaque5')+' feet run '+f('view/march'),
   check('view:105','FARPANEL'),
   f('reset'),'execute unless entity @e[tag=hb.robot] if score #bots hb matches 0 run say HARBOR_BOTCLEAR')
fn('profileout','$say HARBOR_PROFILE $(profile)')
def try_action(p,index,seatno):
    return [setv('wait',0),f'scoreboard players set {dummy} hb.seat {seatno}',
            f'scoreboard players operation {dummy} hb.menu = #menu hb',
            f'item replace entity {dummy} weapon.mainhand with '+action_item(*menus[p][index]),
            f'execute as {dummy} run '+f('tools/use')]
fn('seattest',f('reset'),*press(1,28),*press(2,28),check('in8:1 count:1','RESERVED'),
   'execute if entity @e[tag=hb.ownerseat8,tag=hb.k3] unless entity @e[tag=hb.k2] run say HARBOR_WAITING',
   *press(1,28),check('in8:0 count:0','RELEASE'),*press(2,28),
   'data modify storage harbor:check uuid set from entity '+target('test2')+' UUID',
   'execute store success score #diff hb run data modify storage harbor:check uuid set from entity '+target('p8')+' profile.id',
   'execute if data entity '+target('p8')+' profile.id if score #diff hb matches 0 run say HARBOR_RESKIN',
   *press(2,28),*press(1,21),*press(2,26),
   setv('buttonseat',6),setv('guard',0),setv('key',2),'execute as '+target('test1')+' run '+f('press'),
   'execute if score #phase hb matches 0 if entity @e[tag=hb.ownerseat6,tag=hb.k2] unless entity @e[tag=hb.control,distance=..1.5] run say HARBOR_LOCAL',
   'execute as '+target('test2')+' run '+f('press'),check('phase:1 opening:1','LOCALSTART'),f('ready'),
   spawn('armor_stand',(0,0,0),'consumer','NoGravity:1b,Invisible:1b'),
   'execute as '+dummy+' run '+f('sit/1'),
   'execute as '+dummy+' on vehicle if entity @s[tag=hb.chairhit1] run say HARBOR_RIDE',
   'scoreboard players operation '+dummy+' hb.game = #game hb',
   setv('pos',1),f('tile/1'),*try_action(3,0,6),check('phase:3 owner1:0','BUTTONAUTH'),
   *try_action(3,0,1),check('phase:4 owner1:1 money1:1020','BARBUY'),
   setv('pos',2),f('event'),*try_action(10,1,1),check('phase:11','BARDRAW'),
   setv('event',36),*try_action(11,0,1),check('phase:8','BARREAD'),
   *try_action(8,0,1),check('shield1:1 phase:4','BARPICK'),
   setv('pos',3),f('tile/3'),*try_action(3,1,1),check('phase:4 owner3:0','BARSKIP'),
   'execute unless entity @e[tag=hb.control] if entity @e[tag=hb.stats8] run say HARBOR_CLEARVIEW')
fn('ready',*[cmd for i in S for cmd in [setv('die',4),cond('opening:1',f('roll'))]],f('next'))
fn('ordertest',f('reset'),*[cmd for i in S for cmd in press(i,0)],*press(2,2),
   check('opening:1 phase:1 turn:1','OPEN'),
   *[cmd for v in [2,6,1,6,3,5,4] for cmd in [setv('die',v),f('roll')]],
   setv('timer',899),f('loop'),check('phase:12 roll8:0 order1:2 order2:4 order3:6 order4:7 order5:5 order6:1 order7:3 order8:8 pos2:0','ORDER'),
   setv('timer',49),f('loop'),check('turn:2 opening:0 round:1 phase:1','FIRST'),
   setv('pos',2),f('tile/2'),*press(4,13),check('phase:10','PICKAUTH'),*press(2,13),
   'execute store result score #left_t hb run data get storage harbor:deck tide',
   'execute store result score #left_g hb run data get storage harbor:deck guild',
    check('phase:11 left_t:29 left_g:30','TIDE'),
   'execute if entity @e[tag=hb.reveal] unless entity @e[tag=hb.pilehit] run say HARBOR_REVEAL',
    *press(2,14),'execute store result score #left_g hb run data get storage harbor:deck guild',check('left_g:30','DRAWONCE'),
   *press(2,15),'execute unless entity @e[tag=hb.reveal] run say HARBOR_HIDE',
   setv('pos',5),f('event'),*press(2,14),'execute store result score #left_g hb run data get storage harbor:deck guild',
    check('phase:11 left_g:29','GUILD'),setv('timer',119),f('loop'),
   setv('pos',2),f('event'),setv('timer',899),f('loop'),check('phase:11','AUTODRAW'),
   f('cards/clear'),setv('in4',0),setv('count',7),f('next'),check('turn:6 round:1','SKIPOUT'),
   *[f('next') for _ in range(6)],check('turn:2 round:2','REPEAT'))
fn('settingstest',f('reset'),*press(1,3),check('phase:0','NOSEAT'),*press(1,0),*press(2,0),
   *press(1,3),'execute store result score #hits hb if entity @e[tag=hb.control,tag=hb.hit,distance=..6]',
   check('phase:9 panel:9 hits:6 editor:1','OPTIONS'),
   *press(2,9),*press(2,12),*press(2,2),check('phase:9 draftmaxround:16','EDITOR'),
   *press(1,8),*press(1,11),check('phase:0 maxround:16','CANCEL'),
   *press(2,3),*press(2,9),setv('timer',1199),f('loop'),check('phase:0 maxround:16','DISCARD'),
   *press(1,3),setv('draftmaxround',1),*press(1,8),check('draftmaxround:1','FLOOR'),
   *[cmd for k in [7,9,7,8,7,9,7,9,12] for cmd in press(1,k)],
   check('phase:0 panel:0 maxround:1 capital:1300 money1:1300 money2:1300 limit:800 rate:125 wage:260','SAVED'),
   *press(3,0),check('money3:1300','LATEJOIN'),*press(3,1),*press(1,2),f('ready'),*press(1,3),
   check('phase:1 panel:-1','LOCKED'),f('salary'),check('money:1560','WAGE'),
    setv('pos',1),f('tile/1'),check('phase:3 rent:112 panel:-1','QUOTE'),*press(1,4),f('next'),
   setv('pos',1),f('tile/1'),check('money1:1492 money2:1188','RATE'),f('next'),
   check('phase:5 winner:1 round:2','SHORT'),*press(1,6),check('maxround:1 capital:1300 panel:0','RETAIN'),
   *press(1,0),*press(2,0),*press(1,2),f('ready'),setv('timer',798),f('loop'),check('phase:1 timer:799','WAIT'),
   f('loop'),check('phase:4','CUSTOMTIME'),f('reset'),*press(1,0),*press(1,3),*press(1,10),*press(1,12),
   check('maxround:16 capital:1200 limit:900 wage:240 rate:100','DEFAULTS'))
for i in [1,2]:
    who=target('test'+str(i))
    fn('fake'+str(i),'tag '+who+' add hb.issued','scoreboard players operation '+who+' hb.ticket = #ticket hb',
       'summon item ~ ~1 ~ {Tags:["hb.mock"],Item:{id:"minecraft:paper",count:1,components:{"minecraft:custom_data":{harbor_die:1b}}}}',
       'data modify entity '+target('mock')+' Thrower set from entity '+who+' UUID')
fn('output','$say HARBOR_TEXT $(cash)')
fn('testplay',*click(2),f('ready'),setv('die',1),f('sail'),f('step'),*click(4))
fn('auto',setv('money',10000),'execute store result score #die hb run random value 1..6',cond('phase:1',f('roll')),*[cond('phase:2',f('step')) for _ in range(8)],cond('phase:10',f('cards/auto')),cond('phase:11',f('resolve')),cond('phase:7',f('land')),cond('phase:8',f('choice/red')),cond('phase:3',f('buy')),cond('phase:4',f('next')))
fn('sample',setv('money',5000),setv('pos',2),setv('die',3),f('event'),
   cond('resolved:..29',f('cards/tide')),cond('resolved:30..',f('cards/guild')),f('resolve'),
    *[cond(f'event:{i}',add(f'drawn{i}',1)) for i in range(1,61)],
   cond('phase:7',f('land')),cond('phase:8',f('choice/red')),cond('phase:3',f('skip')),cond('phase:4',add('resolved',1)))
fn('decktest',f('reset'),*[f'execute as {target("test"+str(i))} run '+f('tryjoin') for i in [1,2]],f('start'),f('ready'),
    setv('resolved',0),*[setv(f'drawn{i}',0) for i in range(1,61)],*[f('sample') for _ in range(60)],
    check('resolved:60 '+' '.join(f'drawn{i}:1' for i in range(1,61)),'DECK'),
    f('sample'),'execute store result score #size hb run data get storage harbor:deck guild',check('size:29','RESHUFFLE'),
   f('reset'),*[f'execute as {target("test"+str(i))} run '+f('tryjoin') for i in [1,2]],f('start'),f('ready'),
   setv('event',36),f('resolve'),setv('key',4),'execute as '+target('test2')+' run '+f('input'),check('phase:8 shield1:0','CHOICE_AUTH'),
   'execute as '+target('test1')+' run '+f('input'),check('phase:4 shield1:1','GREEN'),
   setv('event',40),f('resolve'),setv('timer',899),f('loop'),check('phase:4 money1:1280','RED'),
   setv('boost2',1),setv('owner',2),setv('rent',90),f('pay'),check('shield1:0 boost2:1 money1:1280','SHIELD'),
   f('pay'),check('boost2:0 money1:1100 money2:1380','BOOST'),
   setv('pos',1),f('card/14'),f('tile/1'),f('buy'),check('land1:100 money1:1000 coupon1:0','DISCOUNT'),
   f('card/27'),check('level1:2 land1:100','UPGRADE'),f('card/27'),
   estate_test(1,3,1)+check('level1:3','HOMES'),
   f('card/28'),estate_test(1,2,1)+'say HARBOR_DOWNGRADE',f('card/28'),estate_test(1,1,1)+check('level1:1 land1:100','DAMAGE'),
    f('card/29'),estate_test(1,0,0)+check('owner1:0 land1:0 money1:1200','SALE'),f('card/30'),check('land1:0 pick:1..63','CLAIM'),
   f('card/19'),check('money1:1230 money2:1350','GIFT'),f('card/22'),check('money1:1290 money2:1290','SHARE'),
   f('card/18'),f('card/9'),check('money1:1730 pos1:0 port1:0','PORT'),
   f('card/16'),setv('die',6),f('sail'),check('left:8 wind1:0','WIND'),
   *[cmd for n in range(35,41) for cmd in [setv('event',n),f('resolve'),f('choice/green')]],
    check('phase:4 shield1:1 coupon1:1 boost1:1 port1:0 pos1:0','BRANCHES'),
    f('reset'),*[f'execute as {target("test"+str(i))} run '+f('tryjoin') for i in [1,2]],f('start'),f('ready'),
    setv('pos',63),f('move'),f('land'),f('buy'),check('owner63:1 money1:840 pos1:63','LASTLOT'),
    f('card/10'),check('pos1:16 money1:1000','LIGHTHOUSE'),
    f('card/11'),check('pos1:32 money1:880','DOCK'),
    f('card/12'),check('pos1:48 money1:1080','FESTIVAL'))
