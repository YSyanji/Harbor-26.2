"""One vanilla button per card, with miniature fronts and native tooltips."""
def library_font(assets):
    import subprocess
    (assets/'textures/font').mkdir(parents=True)
    subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File','harbor-thumbnails.ps1',str(assets)],check=True)
    rows=[''.join(chr(0xe000+i) for i in range(j,j+10)) for j in range(0,60,10)]
    (assets/'font').mkdir()
    (assets/'font/library.json').write_text(js(dict(providers=[dict(type='bitmap',
        file='harbor:font/library.png',height=18,ascent=13,chars=rows)])),encoding='utf8')

def build_library():
    def dialog(key,**fields):
        write('data/harbor/dialog/'+key+'.json',js(dict(pause=False,**fields)))
        return 'harbor:'+key
    def message(value,color):
        return dict(type='minecraft:plain_message',width=280,contents=dict(text=value,color=color))
    actions=[]
    for start in range(0,30,5):
        for deck,(name,_,ids) in decks.items():
            color='aqua' if deck=='tide' else 'gold'
            for n in ids[start:start+5]:
                card=cardinfo[n-1]
                assert card['id']==n and card['deck']==deck
                caption=f"{n:02}  {card['title']}"
                item=dict(id='minecraft:paper',count=1,components={'minecraft:item_model':f'harbor:card_{n:02}'})
                detail=dialog(f'library/card_{n:02}',type='minecraft:notice',
                    title=f'{name} · {caption}',external_title=caption,
                    body=[dict(type='minecraft:item',item=item,width=112,height=112,show_tooltip=False),
                          message(card['story'],'white'),message(card['rule'],color)],
                    action=dict(label='返回牌库',width=140))
                rule=card['rule'].replace('；','；\n').replace('。','。\n').strip()
                if len(rule)>20 and '\n' not in rule:rule=rule.replace('，','，\n',1)
                tip=dict(text=f'{name} · {caption}',color=color,extra=[
                    dict(text='\n'+card['story'],color='gray'),
                    dict(text='\n'+rule,color='yellow')])
                actions.append(dict(width=25,label=dict(text=chr(0xe000+n-1),font='harbor:library',shadow_color=0),
                    tooltip=tip,action=dict(type='minecraft:show_dialog',dialog=detail)))
    assert len({a['action']['dialog'] for a in actions})==60
    entry=dialog('library',type='minecraft:multi_action',columns=10,actions=actions,
                 title='风信牌库 · 左侧潮汐 ｜ 右侧商会',external_title='潮汐商港 · 牌库',
                 exit_action=dict(label='返回',width=140))
    for tag in ('quick_actions','pause_screen_additions'):
        write(f'data/minecraft/tags/dialog/{tag}.json',js(dict(values=[entry])))
    fn('library','dialog show @s '+entry)
build_library()
