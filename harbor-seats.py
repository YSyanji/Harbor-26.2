"""Seat controls and temporary action items, generated from harbor.py."""
for i in S:
    fn(f'chair/{i}',
       f'execute if score @s hb.seat matches {i} if score #phase hb matches 0 run return run '+f(f'leave/{i}'),
       f'execute if score @s hb.seat matches {i} if entity @s[type=player] run return run '+f(f'sit/{i}'),
       f'execute if score @s hb.seat matches 0 if score #phase hb matches 0 if score #in{i} hb matches 0 run return run '+f(f'join/{i}'))
    def coins(n):
        return 'data merge entity '+target(f'coins{i}')+' {'+item_scale(.211 if n else 0)+',item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"harbor:gold'+str(max(1,n))+'"}}}'
    fn(f'info/{i}',
       cond(f'in{i}:0',coins(0)),
       f'execute unless score #in{i} hb matches 1 run return 0',
       op('net',f'money{i}'),op('net',f'land{i}','+='),
       *[cond('net:'+r,coins(n)) for n,r in enumerate(['..0','1..499','500..999','1000..1999','2000..3499','3500..'])],
       show(f'stats{i}','地产 ',score(f'land{i}'),' 免',score(f'shield{i}'),' 券',score(f'coupon{i}'),' 倍',score(f'boost{i}'),' 港',score(f'port{i}')),
       cond('opening:0 !phase:5',show(f'cash{i}','现金 ',score(f'money{i}'),{'text':'   总资产 ','color':'gold'},score('net'))),
       cond('phase:5',show(f'cash{i}','总资产 ',score('net'))))
fn('stats',*[f(f'info/{i}') for i in S])
menus={
    3:[(4,'买地 / 建造','emerald','green'),(5,'跳过交易','barrier','red')],
    8:[(4,'选择绿色方案','lime_dye','green'),(5,'选择红色方案','red_dye','red')],
    10:[(13,'抽潮汐牌','heart_of_the_sea','aqua'),(14,'抽商会牌','gold_ingot','gold')],
    11:[(15,'提前结算','clock','yellow')]
}
def match_tool(k):
    return 'minecraft:carrot_on_a_stick[minecraft:custom_data~{harbor_action:1b,key:'+str(k)+'}]'
def action_item(k,title,icon,color):
    name=js(dict(text=title+' · 右键',italic=False,color=color))
    return ('minecraft:carrot_on_a_stick[minecraft:custom_data={harbor_action:1b,key:'+str(k)+'},'
            'minecraft:item_model="minecraft:'+icon+'",minecraft:custom_name='+name+',minecraft:unbreakable={}]')
for p,actions in menus.items():
    for k,title,icon,color in actions:
        fn(f'tools/item{p}_{k}',
           'execute if items entity @s hotbar.* '+match_tool(k)+' run return 1',
           'execute if items entity @s inventory.* '+match_tool(k)+' run return run '+msg('请把操作物品移回快捷栏'),
           'execute if items entity @s weapon.offhand '+match_tool(k)+' run return run '+msg('请把操作物品切换到主手'),
           *[f'execute unless items entity @s hotbar.{j} * run return run item replace entity @s hotbar.{j} with '+action_item(k,title,icon,color) for j in range(9)],
           msg('请腾出快捷栏空位，操作物品将自动补发'))
    fn(f'tools/menu{p}',*[f(f'tools/item{p}_{k}') for k,*_ in actions])
fn('tools/clear','clear @s minecraft:carrot_on_a_stick[minecraft:custom_data~{harbor_action:1b}]',
   'scoreboard players set @s hb.use 0','tag @s remove hb.tools')
fn('tools/end',add('menu',1),'execute as @a[tag=hb.tools] run '+f('tools/clear'))
fn('tools/sync',f('tools/end'),setv('wait',7),*[call(f'phase:{p}','tools/retry') for p in menus])
fn('tools/retry','execute as @a[distance=..5,gamemode=!spectator] if score @s hb.game = #game hb if score @s hb.seat = #turn hb run '+f('tools/equip'))
fn('tools/equip','execute unless entity @s[tag=hb.tools] run scoreboard players set @s hb.use 0',
   'tag @s add hb.tools','scoreboard players operation @s hb.menu = #menu hb',
   *[call(f'phase:{p}',f'tools/menu{p}') for p in menus])
fn('tools/use','scoreboard players set @s hb.use 0',
   'execute unless score @s hb.menu = #menu hb run return 0',
   'execute unless score @s hb.game = #game hb run return 0',
   'execute unless score @s hb.seat = #turn hb run return 0',cond('wait:1..','return 0'),
   *[f'execute if score #phase hb matches {p} if items entity @s weapon.mainhand {match_tool(k)} run return run '+f(f'tools/key{k}') for p,actions in menus.items() for k,*_ in actions])
for k in (4,5,13,14,15):
    fn(f'tools/key{k}',setv('key',k),f('input'))
