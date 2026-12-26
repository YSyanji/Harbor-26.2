"""Generate the shared wind deck and its Minecraft functions from harbor.py."""
cards=[]
def card(title,rule,*commands,end=True):
    cards.append(f'{len(cards)+1:02}  {title}：{rule}')
    fn(f'card/{len(cards)}',*commands,f('endturn') if end else '')
def grant(key):
    return [cond(f'turn:{i}',add(key+str(i),1)) for i in S]
def cash(title,amount):
    card(title,f'现金 {amount:+} 币',add('money',amount),msg(f'风信 · {title}  {amount:+} 币'))
for args in [('寻获宝藏',300),('顺风贸易',150),('渔获丰收',90),('遭遇暴雨',-90),('货舱漏水',-150),('海盗来袭',-200)]:
    cash(*args)

# Every wind tile has property tiles on both sides, so these moves cannot chain.
for title,n in [('潮水推船',1),('逆流漂移',-1)]:
    assert all(j+n in plots for j,t in enumerate(tiles) if t=='风信')
    card(title,f'移动 {n:+} 格，照常结算目标地产',add('pos',n),f('move'),setv('phase',7),setv('timer',0),
         f('status'),msg(f'{title} · 移动 {n:+} 格，随后结算'),end=False)
for title,j,delta in [('领航回港',0,240),('灯塔救援',16,160),('紧急入坞',32,-120),('烟花邀请',48,200)]:
    card(title,('直达母港，按本桌母港奖励发薪，可用母港加成' if j==0 else f'直达{tiles[j]}，{delta:+} 币，途中不发薪'),
         setv('pos',j),f('move'),f('salary') if j==0 else add('money',delta),
         msg('领航回港 · +',score('bonus'),' 币') if not j else msg(f'{title} · 直达{tiles[j]} {delta:+} 币'))

for title,key,rule in [('免租通行证','shield','下次免付租金'),('工匠礼券','coupon','下次买地或建房减 80'),
                       ('旺季预订','boost','下次实际收租翻倍'),('扬帆顺风','wind','下次投骰多走 2 格'),
                       ('海雾迷航','fog','下次少走 1 格，至少走 1 格'),('远洋订单','port','下次到母港多领 200')]:
    card(title,rule,*grant(key),msg(title+' · '+rule))

def others(action):
    return [cond(f'in{i}:1 !turn:{i}',cmd) for i in S for cmd in action(i)]
card('生日贺礼','每位对手向你支付至多 30，余额不足按余额支付',
     setv('total',0),*others(lambda i:[setv('gift',30),op('gift',f'money{i}','<'),op(f'money{i}','gift','-='),op('total','gift','+=')]),
     op('money','total','+='),msg('生日贺礼 · 共收到 ',score('total'),' 币'))
card('码头请客','给每位对手 25，余额不足时均分现有现金，余数自留',
     op('guests','count'),add('guests',-1),op('gift','money'),op('gift','guests','/='),setv('cap',25),op('gift','cap','<'),
     *others(lambda i:[op(f'money{i}','gift','+='),op('money','gift','-=')]),msg('码头请客 · 每人收到 ',score('gift'),' 币'))

# Choose uniformly from a list of eligible seat or plot numbers.
fn('draw/range','$execute store result storage harbor:deck index int 1 run random value 0..$(last)')
fn('draw/get','$execute store result score #pick hb run data get storage harbor:deck pool[$(index)]')
fn('draw/pick',setv('pick',-1),'execute unless data storage harbor:deck pool[0] run return 0',
   'execute store result score #last hb run data get storage harbor:deck pool',add('last',-1),
   'data modify storage harbor:deck index set value 0',
   'execute store result storage harbor:deck last int 1 run scoreboard players get #last hb',
   cond('last:1..',f('draw/range')+' with storage harbor:deck'),f('draw/get')+' with storage harbor:deck')
pool='data modify storage harbor:deck pool '
fn('opponent',pool+'set value []',*others(lambda i:[pool+f'append value {i}']),f('draw/pick'))
card('航线互换','与随机对手交换棋子位置，不结算落点和途经奖励',f('opponent'),
     *[cond(f'pick:{i}',cmd) for i in S for cmd in [op('old','pos'),op('pos',f'pos{i}'),op(f'pos{i}','old')]],
     f('move'),op('dest','pos'),op('pos','old'),*[cond(f'pick:{i}',f(f'move/{i}')) for i in S],op('pos','dest'),f('arrange'),
     msg('航线互换 · 与 ',score('pick'),' 号交换位置'))
card('合伙清账','与随机对手平分两人现金，余数归对方',f('opponent'),setv('two',2),
     *[cond(f'pick:{i}',cmd) for i in S for cmd in [op(f'money{i}','money','+='),op('money',f'money{i}'),op('money','two','/='),op(f'money{i}','money','-=')]],
     msg('合伙清账 · 与 ',score('pick'),' 号平分现金'))
card('海贸繁荣','全体在局玩家各得 80',add('money',80),*others(lambda i:[add(f'money{i}',80)]),msg('海贸繁荣 · 全员 +80 币'))
card('港口疏浚','全体各付 60，最低剩余 0',setv('zero',0),add('money',-60),op('money','zero','>'),
     *others(lambda i:[add(f'money{i}',-60),op(f'money{i}','zero','>')]),msg('港口疏浚 · 每人最多支付 60 币'))
for title,amount,unit in [('商铺分红',45,'地块'),('屋顶翻修',-35,'小屋')]:
    cmds=[setv('total',0)]
    for j in plots:
        for l in [1,2,3]:
            cmds.append(f'execute if score #owner{j} hb = #turn hb if score #level{j} hb matches {l} run '+add('total',amount*(1 if amount>0 else l-1)))
    card(title,f'名下每个{unit} {amount:+} 币',*cmds,op('money','total','+='),msg(title+' · 现金变动 ',score('total'),' 币'))

for kind,title,rule in [('upgrade','工匠援助','随机自有地免费升一级'),('damage','台风过境','随机自有二或三级地降一级'),
                        ('sale','港务征收','随机自有地按实际支出加 100 回购'),('claim','开荒许可','随机获得一块空地')]:
    cmds=[pool+'set value []']
    for j in plots:
        test={'upgrade':'1..2','damage':'2..3','sale':'1..3','claim':'0'}[kind]
        owner='' if kind=='claim' else f'if score #owner{j} hb = #turn hb '
        cmds.append(f'execute {owner}if score #level{j} hb matches {test} run '+pool+f'append value {j}')
        if kind in ('upgrade','claim'):
            changes=[op('level',f'level{j}'),add('level',1),setv('price',0),f(f'build/{j}')]
        elif kind=='sale':
            changes=[op('land',f'basis{j}','-='),op('money',f'basis{j}','+='),add('money',100),*clear(j)]
        else:
            changes=[cond(f'level{j}:{l}',cmd) for l in [2,3] for cmd in [op('land',f'cost{j}_{l}','-='),op(f'basis{j}',f'cost{j}_{l}','-=')]]
            changes.extend([add(f'level{j}',-1),estate_sync(j)])
        outcome={'upgrade':'免费升级','damage':'降一级','sale':'回购 +100','claim':'获赠土地'}[kind]
        fn(f'property/{kind}/{j}',*changes,msg(title+' · '+tiles[j]+' '+outcome))
    fallback=0 if kind=='damage' else 80
    card(title,rule+('，无目标则平安无事' if not fallback else '，无目标则获得 80 币'),
         *cmds,f('draw/pick'),cond('pick:-1',add('money',fallback)),cond('pick:-1',msg(title+(' · 无受损小屋' if not fallback else ' · 替代补贴 +80'))),
         *[cond(f'pick:{j}',f(f'property/{kind}/{j}')) for j in plots])

card('单双竞速','本次点数为奇数得 130，偶数付 60',op('odd','die'),setv('two',2),op('odd','two','%='),
     cond('odd:1',add('money',130)),cond('odd:0',add('money',-60)),cond('odd:1',msg('单双竞速 · 奇数 +130')),cond('odd:0',msg('单双竞速 · 偶数 -60')))
card('捕捞大赛','按本次骰点每点获得 35',setv('total',35),op('total','die','*='),op('money','total','+='),msg('捕捞大赛 · +',score('total'),' 币'))
card('漂流瓶','四分之一概率得 400，否则得 20','execute store result score #luck hb run random value 1..4',
     setv('total',20),cond('luck:1',setv('total',400)),op('money','total','+='),msg('漂流瓶 · 捡到 ',score('total'),' 币'))
card('存款结息','获得现金的 10%，向下取整，最多 200',op('total','money'),setv('ten',10),op('total','ten','/='),setv('cap',200),op('total','cap','<'),
     op('money','total','+='),msg('存款结息 · +',score('total'),' 币'))

def reward(n):return [add('money',n),msg(f'风信结算 · {n:+} 币')]
def token(key,name):return [*grant(key),msg('获得 '+name+' ×1')]
def choice(title,green,red,a,b,description=''):
    number=len(cards)+1
    for color,steps in [('green',a),('red',b)]:
        fn(f'choice/{color}/{number}',*steps,f('endturn'))
    card(title,'绿：'+green+'；红：'+red+description,setv('phase',8),setv('timer',0),f('save'),f('status'),
         msg(title+' · ',{'text':green,'color':'green'},' / ',{'text':red,'color':'red'}),end=False)
choice('深海打捞','各半 +260/-100','保底+60',['execute store result score #luck hb run random value 1..2',
       *[cond(f'luck:{i}',cmd) for i,v in [(1,260),(2,-100)] for cmd in reward(v)]],reward(60),'。冒险各有一半概率 +260 或 -100')
choice('保险柜台','免租一次','现金+100',token('shield','免租通行证'),reward(100))
choice('补给商店','折价 80','顺风+2',token('coupon','工匠礼券'),token('wind','顺风帆'))
choice('招商大会','收租翻倍','现金+90',token('boost','旺季预订'),reward(90))
choice('远航合同','回港奖+200','现金+120',token('port','远洋订单'),reward(120))
choice('归途岔口','回港领薪','留守+80',[f('salary'),f('move')],reward(80))
for color in ['green','red']:
    fn('choice/'+color,*[call(f'event:{n}',f'choice/{color}/{n}') for n in range(35,41)])

# Additional cards fill both decks to thirty cards while keeping the original
# six choice cards and their existing event numbers stable.
for title,amount in [
    ('潮汐红利',120),('临时码头',70),('海鸥送信',50),('远洋加急',180),
    ('潮落捡金',40),('商船靠岸',110),('夜航补贴',90),('海风赠礼',60),
    ('压舱石费',-40),('缆绳损耗',-70),('补帆支出',-110),('港灯维护',-50),
    ('新客登船',130),('渔港拍卖',160),('旧账追回',100),('船员分红',-80),
    ('潮汐储蓄',200),('码头罚款',-120),('航海奖章',140),('商会嘉奖',220)]:
    card(title,f'现金 {amount:+} 币',add('money',amount),msg('风信 · '+title+'  ',str(amount),' 币'))
stories="""退潮时，礁石间露出一只铜锁箱。
季风如期而至，茶叶赶上了早市。
银色鱼群涌入网中，渔船满载而归。
暴雨撕裂船帆，水手连夜抢修。
海水渗进底舱，一批货物泡了汤。
黑帆逼近，你抛下货物脱险。
一股暖流把小船推向下一座码头。
锚链断裂，船被逆流带了回去。
老领航员认出了母港的灯光。
守塔人为你备好了淡水和干粮。
龙骨触礁，船长紧急申请进坞。
庆典的礼炮响起，市长邀你分红。
港务官在通行证上盖了一枚金印。
木匠行会送来一张抵用券。
客栈一房难求，旅人愿付双倍房费。
风鼓满帆，海鸥追不上你的船。
雾笛在远处响起，你决定减速。
一笔远洋订单约好在母港交割。
船员们在生日蛋糕旁留下了礼金。
你包下了码头酒馆最大的圆桌。
两位船长在浓雾里拿错了航图。
合伙航行结束，双方当场清账。
远洋船队入港，家家都接到订单。
淤泥堵住航道，商户共同出资清理。
集市客流翻倍，商铺送来分红。
海风掀起瓦片，屋顶需要翻修。
一队工匠带着木材前来帮忙。
台风卷走了屋顶，所幸人员平安。
码头扩建，港务局出资征收土地。
测绘师在新航图上圈出一块空地。
单桅队与双桅队冲向终点浮标。
渔获按筐计价，满码头都在喝彩。
浪花送来一只封着蜡的玻璃瓶。
钱庄结账，掌柜拨响了算盘。
沉船就在脚下，要不要再潜深一点？
保险经纪人递上两份不同的方案。
船舱只够装下一箱工具或一面帆。
会场里，一位客商提出两种报价。
商队愿意用未来的利润换取现款。
航道在此分岔，归港还是留下？""".splitlines()
stories += """潮水带来一笔意外红利。
临时码头让货船提前靠岸。
海鸥叼来远方商会的消息。
一份加急订单在日落前抵达。
退潮后的沙滩闪着金币。
商船靠岸，带来新的买家。
夜航顺利完成，港口发来补贴。
海风把一份礼物送到甲板。
压舱石损坏，需要临时补购。
缆绳磨损，船工收取修理费。
帆布破裂，必须马上补帆。
港灯熄灭，商会分摊维护费用。
新客登船，船票收入增加。
渔港举行拍卖，货物卖出好价。
旧日账款终于收回。
船员完成长途航行，领取分红。
钱庄为你的存款发放额外利息。
港务处开出一张小额罚单。
航海协会颁发一枚奖章。
商会授予你本季的嘉奖。""".splitlines()
assert len(cards)==len(stories)==60
cardinfo=[]
carditems=[]
fn('cards/take','clear @s minecraft:paper[minecraft:custom_data~{harbor_card:1b}]','tag @s remove hb.card')
fn('cards/clear','execute as @a[tag=hb.card] run '+f('cards/take'),'kill @e[tag=hb.reveal,distance=..5]','kill @e[tag=hb.pilehit,distance=..5]')
fn('shuffle',*[f'data modify storage harbor:deck {k} set value '+js(ids) for k,(_,_,ids) in decks.items()])
fn('event',setv('phase',10),setv('timer',0),f('save'),f('status'),
   msg('快捷栏右键 · 海洋之心抽潮汐，金锭抽商会'))
fn('cards/auto','execute store result score #which hb run random value 1..2',call('which:1','cards/tide'),f('cards/guild'))
fn('cards/deliver','execute as @a[tag=!hb.card] if score @s hb.game = #game hb if score @s hb.seat = #turn hb run '+f('cards/space'))
fn('cards/space',*['execute unless items entity @s '+slot+' * run return run '+f('cards/send')
   for area,count in [('hotbar',9),('inventory',27)] for slot in [f'{area}.{i}' for i in range(count)]],
   msg('背包已满 · 请在展示结束前腾出一格'))
fn('cards/send',*[call(f'event:{n}',f'cards/give{n}') for n in range(1,61)])
for deck,(name,x,ids) in decks.items():
    assert len(ids)==30
    fn('draw/remove_'+deck,f'$data remove storage harbor:deck {deck}[$(index)]')
    fn('cards/'+deck,'kill @e[tag=hb.pilehit,distance=..5]',
       f'execute unless data storage harbor:deck {deck}[0] run data modify storage harbor:deck {deck} set value '+js(ids),
       pool+'set from storage harbor:deck '+deck,f('draw/pick'),op('event','pick'),
       f('draw/remove_'+deck)+' with storage harbor:deck',setv('phase',11),setv('timer',0),f('status'),
       sound('item.book.page_turn'),*[call(f'event:{n}',f'cards/reveal{n}') for n in ids])
for n,(entry,story) in enumerate(zip(cards,stories),1):
    title,rule=entry[4:].split('：',1)
    deck=next(k for k,(_,_,ids) in decks.items() if n in ids)
    name=decks[deck][0]
    cardinfo.append(dict(id=n,title=title,story=story,rule=rule,deck=deck,name=name))
    key=f'card_{n:02}'
    custom=js(dict(text=f'{name} · {title}',color='aqua' if deck=='tide' else 'gold',italic=False))
    lore=js([dict(text=story,color='gray',italic=False),dict(text=rule,color='yellow',italic=False),
              dict(text=f'风信 {n:02}/60 · 自动结算，无需使用',color='dark_aqua',italic=False)])
    item=f'minecraft:paper[minecraft:custom_data={{harbor_card:1b,number:{n}}},minecraft:item_model="harbor:{key}",minecraft:custom_name={custom},minecraft:lore={lore},minecraft:max_stack_size=1]'
    carditems.append(item)
    fn(f'cards/give{n}','tag @s add hb.card','give @s '+item,msg(name+' · '+title+'  |  右键时钟提前结算'))
    fn(f'cards/reveal{n}',floating(model(key,0,1.283,0,.68,'reveal')),
       msg(name+' · '+title+'  |  6 秒后自动结算 · 手持卡片可看详细说明'),f('cards/deliver'))
    fn(f'cards/look{n}','title @s actionbar '+text(name+' · '+title+'  |  '+rule))
fn('cards/look',*[f'execute if items entity @s weapon.mainhand minecraft:paper[minecraft:custom_data~{{harbor_card:1b,number:{n}}}] run return run '+f(f'cards/look{n}') for n in range(1,61)])
Path('build/hb-cards.json').write_text(js(cardinfo),encoding='utf8')
fn('resolve','kill @e[tag=hb.reveal,distance=..5]',setv('notice',1),sound('block.note_block.bell'),
    *[call(f'event:{n}',f'card/{n}') for n in range(1,61)])
guide=Path('成品/潮汐商港/风信事件一览.txt')
guide.parent.mkdir(parents=True,exist_ok=True)
guide.write_text('潮汐商港 · 60 张风信牌\n两堆各 30 张，分别抽完重洗。第 35–40 张需选择，超过本桌时限默认红色。手持抽到的牌可在物品提示中查看故事和效果。\n'
                 '同类道具可累积，每次只消耗一张。赠地与免费升级不增加投入；降级扣除该级实际投入。\n'+
                 ''.join('\n【'+name+'牌】\n'+''.join(cards[n-1]+'\n    '+stories[n-1]+'\n' for n in ids) for name,_,ids in decks.values()),encoding='utf8')
