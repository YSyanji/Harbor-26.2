"""Intersect the player's sight line with the board, then read its closest cell."""
plane='execute positioned ~-5 ~ ~-5 if entity @e[type=marker,tag=hb.surface,dx=9,dy=0,dz=9,limit=1] run return 1'
fn('view/below',plane,'return 0')
fn('view/clear','title @s actionbar ""','tag @s remove hb.reading')
fn('view/tick',setv('scan',0),
   'execute as @a[tag=hb.reading] unless entity @s[distance=..4,scores={hb.seat=1..8},gamemode=!spectator] run '+f('view/clear'),
   'execute as @a[distance=..4,scores={hb.seat=1..8},gamemode=!spectator] if score @s hb.game = #game hb at @s anchored eyes positioned ^ ^ ^ anchored feet run '+f('view/start'))
fn('view/start',setv('view',-1),setv('depth',0),
   'execute if entity @s[x_rotation=6..90] run '+f('view/march'),
   'execute if score #view hb matches -1 if entity @s[tag=hb.reading] run '+f('view/clear'))
fn('view/march','execute if function harbor:view/below run return run '+f('view/refine'),
   add('depth',1),cond('depth:26..','return 0'),'execute positioned ^ ^ ^0.22 run '+f('view/march'))
fn('view/refine',setv('fine',0),'execute positioned ^ ^ ^-0.22 run '+f('view/fine'))
fn('view/fine','execute if function harbor:view/below run return run '+f('view/read'),
   add('fine',1),cond('fine:13..','return 0'),'execute positioned ^ ^ ^0.02 run '+f('view/fine'))
fn('view/read',
   'execute if entity @e[type=text_display,tag=hb.focus,distance=..0.147,limit=1] run scoreboard players operation #view hb = @e[type=text_display,tag=hb.focus,distance=..0.147,limit=1,sort=nearest] hb',
   'execute if score #view hb matches -1 if entity @e[type=item_display,tag=hb.plaque,distance=..0.61,limit=1] run scoreboard players operation #view hb = @e[type=item_display,tag=hb.plaque,distance=..0.61,sort=nearest,limit=1] hb',
   cond('view:-1','return 0'),'tag @s add hb.reading',
   *[call(f'view:{j}',f'view/cell{j}') for j in range(length)],
   *[call(f'view:{100+i}',f'view/seat{i}') for i in S])
def bar(*parts):return 'title @s actionbar '+text(*parts)
for j,name in enumerate(tiles):
    head=dict(text=f'{j+1:02}  {name}   ',color='gold',bold=True)
    if j in plots:
        price=plots[j]
        fn(f'view/cell{j}',
           cond(f'owner{j}:0','return run '+bar(head,'可购买  ',str(price),' 币')),
           *[cond(f'level{j}:{l}',setv('inspect',v)) for l,v in enumerate([price//2,price,price*2],1)],
           op('inspect','rate','*='),op('inspect','hundred','/='),
           bar(head,score(f'owner{j}'),' 号持有   ',score(f'level{j}'),' 级   租金 ',score('inspect')))
    else:
        desc=['途经奖励 +',score('wage')] if j==0 else [f'{stops[j]:+} 币'] if j in stops else ['任选潮汐牌或商会牌']
        fn(f'view/cell{j}',bar(head,*desc))
for i in S:
    fn(f'view/seat{i}',cond(f'in{i}:0 human{i}:0 bot{i}:0','return run '+bar(seat(i),'  空席')),
       cond(f'in{i}:0','return run '+bar(seat(i),'  已破产')),
       op('inspect',f'money{i}'),op('inspect',f'land{i}','+='),
       bar(seat(i),'  现金 ',score(f'money{i}'),'   地产 ',score(f'land{i}'),'   总资产 ',score('inspect')))
