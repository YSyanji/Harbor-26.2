(()=>{
  const cards=CARD_DATA, faces=[]
  const sheet=document.createElement('canvas')
  sheet.width=1440;sheet.height=1280
  const grid=sheet.getContext('2d')
  grid.fillStyle='#0b2531';grid.fillRect(0,0,1440,1280)
  for(const {id,title,story,rule,deck,name} of cards){
    const c=document.createElement('canvas')
    c.width=c.height=512
    const g=c.getContext('2d')
    const sea=deck==='tide',ink=sea?'#103458':'#631f31',light=sea?'#4fc7cc':'#ef984f'
    const gold='#ffd47a',ivory='#fff1d2'
    function rect(x,y,w,h,color){g.fillStyle=color;g.fillRect(x,y,w,h)}
    function text(s,x,y,size,color,bold=true){
      g.fillStyle=color;g.textAlign='center';g.textBaseline='middle'
      g.font=`${bold?700:500} ${size}px "Microsoft YaHei","SimHei",sans-serif`
      g.fillText(s,x,y)
    }
    function lines(s,y,h,size,step,color,bold=false){
      text('',256,0,size,color,bold)
      const target=g.measureText(s).width/Math.ceil(g.measureText(s).width/327)
      const best=[{cost:0,rows:[]}]
      for(let end=1;end<=s.length;end++){
        best[end]={cost:Infinity}
        if(/^[，。！？；：、%]/.test(s.slice(end))||/[0-9+\-/]$/.test(s.slice(0,end))&&/^\d/.test(s.slice(end)))continue
        for(let start=0;start<end;start++){
          if(!best[start].rows)continue
          const part=s.slice(start,end).trim(),width=g.measureText(part).width
          if(width>327||!part)continue
          const cost=best[start].cost+(target-width)**2+5000-(/[。；，]$/.test(part)?4400:0)
          if(cost<best[end].cost)best[end]={cost,rows:[...best[start].rows,part]}
        }
      }
      const rows=best[s.length].rows
      if(!rows||rows.length*step>h)return lines(s,y,h,size-1,step-1,color,bold)
      rows.forEach((r,i)=>text(r,256,y+(i-(rows.length-1)/2)*step,size,color,bold))
    }
    rect(66,3,380,506,ink);rect(72,9,368,494,gold);rect(76,13,360,486,ink)
    rect(82,19,348,474,ivory)
    rect(82,19,348,155,ink)
    for(const x of [94,410])for(const y of [28,473])rect(x,y,8,8,gold)
    text(`${name}   /   ${String(id).padStart(2,'0')}`,256,43,21,gold)
    text(title,256,91,43,ivory)
    for(const x of [99,300])rect(x,141,113,2,light)
    if(sea){
      rect(254,124,4,30,gold)
      for(let i=0;i<6;i++)rect(248-i*3,126+i*4,4+i*3,4,ivory)
      for(let i=0;i<4;i++)rect(262,135+i*4,4+i*4,4,light)
      rect(228,154,56,4,gold);rect(233,158,46,4,gold)
    }else{
      rect(235,129,42,28,gold);rect(241,123,30,40,gold);rect(249,136,14,14,ink)
    }
    lines(story,223,84,23,29,'#5b3c2c')
    rect(101,272,310,2,'#c9984f')
    rect(206,257,100,32,ink);text('效果',256,273,21,gold)
    lines(rule,375,154,29,36,ink,true)
    text('潮  汐  商  港',256,471,18,'#835737')
    faces.push(c.toDataURL())
    grid.drawImage(c,64,0,384,512,(id-1)%8*180+6,Math.floor((id-1)/8)*256+16,168,224)
  }
  return JSON.stringify({cards,faces,preview:sheet.toDataURL()})
})()
