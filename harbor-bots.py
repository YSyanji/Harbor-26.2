"""NPC seats use the same phases, money, decks, rent and turn order as players."""
crew=['青松','橘灯','夜帆','白浪','海风','珊瑚','西湾','银鸥']
fn('bot/despawn','ride @s dismount','effect give @s invisibility infinite 0 true','kill @s')
fn('bot/add',cond('count:8','return 0'),
   *[f'execute if score @s hb.seat matches {i} run return run '+f(f'bot/find{i}') for i in S])
fn('bot/remove',cond('bots:0','return 0'),setv('lastbot',0),
   *[cond(f'bot{i}:1',op('lastbot',f'arrival{i}','>')) for i in S],
   *[f'execute if score #bot{i} hb matches 1 if score #arrival{i} hb = #lastbot hb run return run '+f(f'bot/remove{i}') for i in S])
fn('bot/select','execute store result score #pickskin hb run random value 1..8',
   *[f('bot/unused') for _ in range(7)])
fn('bot/unused',*[f'execute if score #pickskin hb = #look{i} hb run return run '+f('bot/advance') for i in S])
fn('bot/advance',add('pickskin',1),cond('pickskin:9',setv('pickskin',1)))
for i in S:
    # Prefer opponents across the table, then the two other sides.
    order=[(i-1+k)%8+1 for k in (4,2,6,5,3,7,1)]
    fn(f'bot/find{i}',*[call(f'in{k}:0',f'bot/add{k}') for k in order])
    side=(i-1)//2
    x,z=local(side,-.604 if i%2 else .604,2.58)
    yaw=side*90+180+(13 if i%2 else -13)
    who=target(f'robot{i}')
    fn(f'bot/add{i}',f('bot/select'),
       oriented(spawn('mannequin',(x,.72+lift,z),f'robot robot{i}',
          'immovable:1b,hide_description:1b,NoGravity:1b,Invulnerable:1b,Silent:1b,attributes:[{id:"minecraft:scale",base:0.90d}]'),yaw,24),
       'execute unless entity '+who+' run return 0',
       'execute store success score #mounted hb run ride '+who+' mount '+target(f'chairhit{i}'),
       cond('mounted:0','return run kill '+who),
       add('bots',1),add('sequence',1),op(f'arrival{i}','sequence'),setv(f'bot{i}',1),op(f'look{i}','pickskin'),
       *[cond(f'pickskin:{k}',f'data modify entity {who} profile set value {{texture:"harbor:entity/crew/crew{k}",model:"wide"}}') for k in S],
       'execute as '+who+' run '+f(f'join/{i}'),
       *[cond(f'pickskin:{k}',show(f'line{i}',seat(i),' 人机 · '+crew[k-1])) for k in S])
    fn(f'bot/remove{i}','execute as '+who+' run '+f('bot/despawn'),
       setv(f'in{i}',0),setv(f'bot{i}',0),setv(f'look{i}',0),add('count',-1),add('bots',-1),
       hide(i),f('arrange'),f(f'vacate/{i}'),setv('panel',-2),f('status'))
    fn(f'bot/roll{i}',
       'execute store result score #die hb run random value 1..6',
       oriented(model('die',x*.81,1.49+lift,z*.81,.32,'spin'),yaw),
       setv('phase',6),setv('timer',0),sound('entity.snowball.throw'),f('status'),
       msg(seat(i),' 人机投骰'))
fn('bot/status',*[cond(f'phase:{p}',show('status','人机 ',score('turn'),' 号 · '+label)) for p,label in
   [(1,'准备投骰'),(3,'评估交易'),(8,'选择方案'),(10,'选择牌堆'),(11,'阅读事件牌')]])
fn('bot/think',
   *[call(f'phase:1 timer:20.. turn:{i}',f'bot/roll{i}') for i in S],
   call('phase:3 timer:25..','bot/trade'),call('phase:10 timer:20..','cards/auto'),
   call('phase:11 timer:70..','resolve'),call('phase:8 timer:24..','bot/choice'))
fn('bot/trade','execute if score #money hb < #price hb run return run '+f('skip'),
   op('reserve','money'),op('reserve','price','-='),
   call('reserve:120..','buy'),call('level:1.. reserve:60..','buy'),
   'execute if score #round hb = #maxround hb run return run '+f('buy'),f('skip'))
fn('bot/choice',call('event:35 money:..240','choice/red'),*[call(f'event:36 turn:{i} shield{i}:1..','choice/red') for i in S],
   call('event:38 land:0','choice/red'),call('event:39 pos:..31','choice/red'),
   call('event:40 wage:..79','choice/red'),f('choice/green'))
