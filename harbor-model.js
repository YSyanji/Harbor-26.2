(async () => {
  const palette = ['#3b2021','#84402c','#aa5938','#edb859','#ffe29a','#123e48','#185868','#0d2530',
    '#166063','#344675','#803d47','#196756','#eddfbb','#d55637','#222731','#653b2f',
    '#ea4143','#f88a23','#fada3e','#85d533','#15c6ce','#4578ed','#a659d8','#ec82aa',
    '#fff8e7','#15132a','#f2abc1','#80e6fa','#9b2f3b','#294979','#447e34','#ffe887']
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext('2d')
  for (let i=0;i<palette.length;i++) {
    const x=i%4*32,y=Math.floor(i/4)*16
    ctx.fillStyle=palette[i]; ctx.fillRect(x,y,32,16)
    for(let r=0;r<16;r++) for(let s=0;s<32;s++) {
      const n = Math.sin((s+3*r+i)*793)*Math.cos(s*163+r*427)
      const shade = n*.07+(i<3?Math.sin(s*.45+r*2.1)*.08:0)
      ctx.fillStyle=`rgba(${shade>0?'255,255,255':'0,0,0'},${Math.abs(shade)})`
      ctx.fillRect(x+s,y+r,1,1)
    }
  }
  const png=canvas.toDataURL()
  const out={version:Blockbench.version,png,models:{}}
  // A continuous hand-plotted nautical chart, cropped to the stepped shoreline.
  function chart(){
    const a=document.createElement('canvas')
    a.width=a.height=768
    const g=a.getContext('2d')
    g.translate(384,384);g.scale(32,32)
    let seed=3841
    const rand=()=>((seed=seed*16807%2147483647)/2147483647)
    const ocean=g.createLinearGradient(-8,-10,8,12)
    ocean.addColorStop(0,'#12828d');ocean.addColorStop(.46,'#0c4864')
    ocean.addColorStop(1,'#117b77')
    g.fillStyle=ocean;g.fillRect(-12,-12,24,24)
    function path(points,color,w,dash=[]){
      g.strokeStyle=color;g.lineWidth=w;g.setLineDash(dash);g.beginPath()
      for(const [x,z] of points)g.lineTo(x,z)
      g.stroke()
    }
    for(let n=-12;n<=12;n+=1.04){
      path([[n,-12],[n,12]],'#9affed20',.019);path([[-12,n],[12,n]],'#9affed20',.019)
    }
    for(let j=0;j<150;j++){
      const x=rand()*24-12,z=rand()*24-12
      path([[x,z],[x+.22,z],[x+.3,z-.075],[x+.43,z-.075],[x+.5,z],[x+.63,z]],'#7dfaff44',.038)
    }
    function island(x,z,rx,rz){
      for(const [s,c] of [[1.48,'#188e92'],[1.29,'#24b3ac'],[1.12,'#a5ece0'],[1,'#ffdb92'],[.8,'#dba857'],[.72,'#73b355']]){
        g.fillStyle=c;g.beginPath()
        for(let k=0;k<60;k++){
          const t=k*Math.PI/30,r=s*(1+.09*Math.sin(3*t)+.07*Math.cos(5*t))
          g.lineTo(x+rx*r*Math.cos(t),z+rz*r*Math.sin(t))
        }g.fill()
      }
    }
    island(-7.1,3.61,1.53,1.34);island(7.46,-3.56,1.55,1.42)
    island(8.12,-2.4,.52,.61);island(-7.95,2.47,.53,.68)
    island(3.84,5.7,1.1,1.4)
    for(const [x,z,r] of [[0,0,5.78],[-6.2,-1,1.62]]){
      for(const [s,w] of [[1,.044],[.934,.018],[.81,.018]]){
        g.strokeStyle='#efcf86a6';g.lineWidth=w;g.setLineDash([]);g.beginPath()
        g.arc(x,z,r*s,0,Math.PI*2);g.stroke()
      }
      for(let i=0;i<64;i++){
        const a=i*Math.PI/32,dx=Math.cos(a)*r,dz=Math.sin(a)*r,k=i%4?.969:.91
        path([[x+dx,z+dz],[x+k*dx,z+k*dz]],'#f7df9e',.037)
      }
      for(let i=0;i<8;i++)for(const sign of [-1,1]){
        g.save();g.translate(x,z);g.rotate(i*Math.PI/4)
        g.fillStyle=sign>0?'#f4d486':'#b17f43';g.beginPath()
        g.moveTo(0,0);g.lineTo(.16*r,sign*.098*r);g.lineTo((i%2?.57:.88)*r,0);g.fill();g.restore()
      }
    }
    path([[-8,6],[-5.61,6.23],[-3.52,5.24],[1.41,6.43],[4.8,5.84],[5.34,2.49],[7.4,.92],[6.83,-5.61]],'#ffdd99',.074,[.27,.18])
    path([[-7.44,4.8],[-7.63,1.3],[-5,-2],[-3,-5],[.4,-7.4],[4.5,-7.62],[6,-6.4]],'#ffdd99',.068,[.23,.2])
    for(const [x,z] of [[-4,5.4],[5.3,2.5],[7.4,.92],[-7.6,1.3],[-3,-5],[4.5,-7.6]]){
      g.fillStyle='#ffe3a1';g.beginPath();g.arc(x,z,.116,0,Math.PI*2);g.fill()
    }
    return a.toDataURL()
  }
  async function model(name,draw) {
    newProject(Formats.java_block)
    Project.name=name
    Project.texture_width=Project.texture_height=16
    const tex=new Texture({name:'harbor.png',namespace:'harbor',folder:'item',id:'0'}).add(false)
    tex.fromDataURL(png)
    let sea
    if(name==='table'){
      sea=new Texture({name:'chart.png',namespace:'harbor',folder:'item',id:'1'}).add(false)
      out.chart=chart();sea.fromDataURL(out.chart)
    }
    await new Promise(resolve=>setTimeout(resolve,70))
    function cube(name,x,y,z,w,h,d,c) {
      const q=v=>Math.round(v*10000)/10000
      const el=new Cube({name,from:[8+x-w/2,8+y,8+z-d/2].map(q),to:[8+x+w/2,8+y+h,8+z+d/2].map(q),box_uv:false})
      const u=c%4*4,v=Math.floor(c/4)*2
      for(const face of Object.values(el.faces)) {
        face.texture=tex.uuid
        face.uv=[u+.25,v+.25,u+3.75,v+1.75]
      }
      if(c===-1)for(const face of Object.values(el.faces)){
        face.texture=sea.uuid
        face.uv=[x-w/2+12,z-d/2+12,x+w/2+12,z+d/2+12].map(n=>q(n*2/3))
      }
      el.init()
    }
    draw(cube)
    out.models[name]={project:Codecs.project.compile({bitmaps:true}),java:Codecs.java_block.compile({})}
    Project.saved=true
    await Project.close(true)
  }
  await model('table',b=>{
    const quarter=[[1,5],[0,5],[-1,5],[-2,5],[-3,5],[-4,5],[-5,5],[-5,4],[-4,4],[-3,4],[-2,4],[-2,3],[-3,3],[-4,3],[-5,3],[-5,2]]
    const route=[],wind=[2,5,8,11,14]
    for(let side=0;side<4;side++)for(let [x,z] of quarter){
      for(let t=0;t<side;t++)[x,z]=[-z,x]
      route.push([x,z])
    }
    out.route=route;out.wind=wind
    const bands=[[-12,12,-12,12]]
    for(const [a,c,l,r] of bands){
      const x=(l+r)/2,z=(a+c)/2,w=r-l,d=c-a
      b('胡桃木下沿',x,-1.55,z,w-.32,.28,d,0)
      b('铜腰线',x,-1.27,z,w-.21,.13,d,3)
      b('胡桃木桌裙',x,-1.14,z,w-.32,.36,d,0)
      b('木框',x,-.78,z,w,.55,d,1)
      b('金线',x,-.23,z,w-.09,.09,d,3)
      b('海图',x,-.14,z,w-.23,.14,d,-1)
      for(const s of [-1,1])b('镀金舷边',x+s*(w/2-.148),0,z,.145,.074,d,3)
    }
    for(let i=0;i<=bands.length;i++){
      let prev=bands[i-1],next=bands[i]
      const edge=(l,r,z)=>b('包角',.5*(l+r),0,z,Math.abs(l-r),.074,.144,3)
      if(!prev||!next){
        const [a,c,l,r]=prev||next;edge(l+.2205,r-.2205,prev?c-.072:a+.072)
      }else for(const s of [2,3])if(prev[s]!==next[s]){
        // Butt the cross rail against the inner face of the long rail.
        const inset=s===2?.2205:-.2205
        const forward=(prev[s]-next[s])*inset>0
        edge(prev[s]+inset,next[s]+inset,next[0]+(forward?.072:-.072))
      }
    }
    b('方桌台面',0,-2.34,0,27.6,.79,27.6,1)
    b('包铜边',0,-2.48,0,27.4,.14,27.4,3)
    b('方桌围板',0,-3.07,0,26.9,.59,26.9,0)
    for(const s of [-1,1]){
      b('左右压边',s*12.9,-1.55,0,1.8,1.53,27.6,15)
      b('前后压边',0,-1.55,s*12.9,24,1.53,1.8,15)
      b('铜丝',s*13.5,-.02,0,.11,.07,27.1,3)
      b('铜丝',0,-.02,s*13.5,26.89,.07,.11,3)
      for(const t of [-1,1]){
        const x=s*11.93,z=t*11.93
        b('桌腿',x,-7.5,z,1.34,3.73,1.34,1)
        b('铜脚',x,-8,z,1.48,.5,1.48,3)
        b('束腰',x,-3.77,z,1.55,.22,1.55,3)
        b('肩饰',x,-3.55,z,1.74,.48,1.74,2)
        b('方钉',s*12.72,-.02,t*12.72,.67,.09,.67,3)
      }
    }
    for(const [a,c,l,r] of bands){
      if(l>-12)b('海湾左衬',(-12+l)/2,-1.55,(a+c)/2,l+12,1.38,c-a,0)
      if(r<12)b('海湾右衬',(12+r)/2,-1.55,(a+c)/2,12-r,1.38,c-a,0)
    }
    for(let i=0;i<route.length;i++){
      let a=Math.floor(i/16)
      let [x,z]=route[i].map(v=>v*2.08)
      const special=wind.includes(i%16),port=i%16===0
      b(`航线 ${i+1} 包边`,x,0,z,2.01,.09,2.01,port?4:special?27:3)
      b(`航线 ${i+1} 珐琅`,x,.09,z,port?1.79:1.9,.07,port?1.79:1.9,port?28:special?6:[11,29,9,10][a])
      if(special)for(const s of [-1,1])b('风信宝石',x+.78*s,.16,z-.76,.18,.016,.18,27)
      const [dx,dz]=route[(i+1)%route.length].map((v,j)=>v-route[i][j])
      const u=x+dx*1.04,v=z+dz*1.04
      b('航标底',u,.161,v,.46,.017,.46,7)
      for(let k=-1;k<=1;k++){
        const w=.25-.097*k
        b('顺航箭头',u+dx*k*.103,.178,v+dz*k*.103,dx?.103:w,.021,dz?.103:w,31)
      }
    }
    for(const n of [-1,1]) {
      b('牌座铜边',n*3.184,.004,.112,3.98,.06,5.17,3)
      b('牌座绒垫',n*3.184,.064,.112,3.79,.045,4.98,n<0?29:28)
    }
    b('罗盘轴心',0,.002,0,.62,.1,.62,4)
    b('松石',0,.102,0,.39,.085,.39,20)
    // Model-space landmarks kept clear of the playing squares.
    const build=b
    b=(name,x,y,z,w,h,d,c)=>build(name,x,y*.49,z,w,h*.49,d,c)
    function rock(x,z,w,d,h,rise=0){
      b('浅礁',x,.005+rise,z,w,.14,d,6)
      b('沙洲',x,.145+rise,z,w*.91,.14,d*.92,12)
      b('青岩',x,.285+rise,z,w*.83,h-rise,d*.82,9)
      b('草坡',x,.285+h,z,w*.85,.125,d*.84,30)
    }
    rock(-7.14,3.58,3.18,3.12,.5)
    rock(-6.2,3.44,1.17,1.43,.22,.035)
    rock(-8.5,2.54,.92,1.37,.33,.055)
    const tower=(x,z)=>{
      const b=(name,u,y,v,w,h,d,c)=>build(name,x+(u-x)*.68,.4459+(y-.91)*.294,z+(v-z)*.68,w*.68,h*.294,d*.68,c)
      b('塔基',x,.91,z,2,.3,2,0)
      for(let i=0;i<5;i++)b('航标塔',x,1.21+i*.68,z,1.72-i*.144,.68,1.72-i*.144,i%2?16:24)
      b('巡台',x,4.61,z,1.96,.21,1.96,7)
      b('灯窗',x,4.82,z,.98,1.09,.98,31)
      for(const u of [-.56,.56])for(const v of [-.56,.56])b('窗柱',x+u,4.82,z+v,.13,1.09,.13,0)
      b('檐口',x,5.91,z,1.74,.24,1.74,28)
      b('灯塔顶',x,6.15,z,1.27,.37,1.27,13)
      b('金顶',x,6.52,z,.32,.46,.32,3)
      b('塔门',x,1.21,z+.9,.49,.85,.08,0)
    }
    tower(-7.14,3.58)
    function palm(x,z,h){
      for(let i=0;i<3;i++)b('椰树干',x+.12*i,h+i*.6,z,.36,.6,.37,i===1?2:1)
      b('树心',x+.24,h+1.73,z,.52,.29,.52,30)
      for(const [u,v] of [[1,0],[-1,0],[0,1],[0,-1]]){
        b('叶冠',x+.24+u*.685,h+1.73,z+v*.685,u?.85:.52,.29,v?.85:.52,30)
        b('叶尖',x+.24+u*1.12,h+1.48,z+v*1.12,u?.53:.42,.26,v?.53:.42,19)
      }
      b('新叶',x+.24,h+2.02,z,.67,.36,.7,19)
      b('椰果',x+.35,h+1.46,z+.29,.35,.4,.4,2)
    }
    rock(7.5,-3.48,2.81,3.2,.32);rock(8.22,-1.88,1.35,1.78,.18,.035)
    palm(6.74,-3.72,.73);palm(7.65,-1.9,.59)
    rock(3.84,5.75,2.26,2.92,.18);palm(3.52,5.73,.59)
    for(let i=0;i<7;i++)b('栈桥',6.46,.27,-1.44-i*.39,1.28,.14,.344, i%2?2:1)
    for(let i=0;i<3;i++)for(const s of [-1,1]){
      const x=6.46+s*.6,z=-1.42-i*1.19
      b('桩',x,0,z,.22,.67,.22,0);b('铜帽',x,.67,z,.24,.12,.24,3)
    }
    function ship(x,z){
      b('尾浪',x,.002,z,4.5,.04,1.64,20)
      b('船底',x,.042,z,3.34,.35,1.22,0)
      b('船舷',x,.392,z,4.07,.45,1.44,1)
      b('舷线',x,.842,z,4.17,.12,1.48,3)
      b('甲板',x,.962,z,3.97,.09,1.27,2)
      b('主桅',x,1.05,z,.175,3.78,.175,0)
      b('三角旗',x+.5,4.27,z,1,.47,.14,16)
      b('旗尾',x+1.18,4.09,z,.45,.38,.13,28)
      for(let i=0;i<5;i++){
        const w=1.73-i*.29
        b('主帆',x-.135-w/2,1.39+i*.53,z+.06,w,.526,.26,i===1?16:24)
        if(i<4)b('前帆',x+.15+w*.39,1.39+i*.53,z+.09,w*.78,.526,.21,12)
      }
      for(let i=-2;i<3;i++)b('舷窗',x+i*.63,.51,z+.73,.22,.22,.07,31)
    }
    ship(.45,-6.58)
    for(const [x,z] of [[-8.35,2.64],[-6.36,3.52],[7.94,-1.76],[8.33,.22],[4.37,6.08],[-3.45,-4.36]]){
      b('浪花',x,.012,z,.77,.043,.15,27);b('浪尖',x+.46,.012,z-.14,.39,.044,.13,24)
    }
  })
  for(let i=0;i<8;i++)await model('panel'+(i+1),b=>{
    b('胡桃木底座',0,-1.2,0,15.6,.73,8.1,0)
    b('铜腰线',0,-.47,0,15.68,.11,8.14,3)
    b('抛光木边',0,-.36,0,15.6,.24,8.1,1)
    b('席色镶嵌',0,-.12,0,15.33,.083,7.84,16+i)
    b('海军蓝绒面',0,-.037,0,14.95,.037,7.52,7)
    b('资产绿绒',1.38,0,-1.89,11.95,.025,3.47,5)
    b('中线',0,0,0,14.86,.039,.072,3)
    b('铜托',-6.06,0,-1.91,2.56,.044,3.45,3)
    b('钱槽',-6.06,.044,-1.91,2.31,.036,3.18,0)
    for(const s of [-1,1]){
      b('提手',s*7.61,-.026,0,.29,.16,1.32,3)
      b('珐琅',s*7.61,.134,0,.205,.042,.93,16+i)
      for(const t of [-1,1]){
        b('铜包角',s*7.17,-.033,t*3.945,1.27,.111,.19,3)
        b('铜包角',s*7.685,-.033,t*3.42,.24,.111,.86,3)
        b('铆钉',s*7.655,.078,t*3.91,.124,.052,.124,4)
        if(t>0)b('角花',s*7.27,0,t*.22,.17,.055,.17,4)
      }
    }
    b('金星',-6.06,.08,-1.91,1.25,.013,.225,3)
    b('金星',-6.06,.093,-1.91,.22,.013,1.64,4)
  })
  for(let level=1;level<=5;level++)await model('gold'+level,b=>{
    const stacks=[[1,0,0],[3,1,0],[5,2,1],[8,4,2],[11,7,4]][level-1]
    for(const [i,n] of stacks.entries()){
      const [x,z]=level===1?[0,0]:[[-3.3,-1.55],[3.25,-.7],[-.85,4.55]][i]
      for(let j=0;j<n;j++){
        const y=j*.94,u=x+.18*Math.sin(j*4+i)
        for(const [dy,h,c] of [[0,.25,2],[.25,.51,3],[.76,.18,18]]){
          b('金币',u,y+dy,z,5.76,h,3.65,c)
          for(const s of [-1,1])b('切边',u,y+dy,z+s*2.3525,3.55,h,1.055,c)
        }
      }
      if(n){
        b('压印',x,n*.94,z,3.48,.08,3.48,3)
        b('金星',x,n*.94+.08,z,1.76,.08,1.76,31)
      }
    }
  })
  await model('chair',b=>{
    const make=b
    b=(name,x,y,z,w,h,d,c)=>make(name,x,y>=7.2?y+3:y,z,w,name==='椅脚'?h+3:h,d,c)
    for(const x of [-5.6,5.6])for(const z of [-5.3,5.3]){
      b('铜脚',x,0,z,1.65,.83,1.65,3)
      b('椅脚',x,.83,z,1.48,6.37,1.48,1)
    }
    b('椅座',0,7.2,0,14,1.25,13.5,0)
    b('嵌线',0,8.45,0,13.8,.32,13.3,3)
    b('天鹅绒坐垫',0,8.77,-.6,13,1.48,11,8)
    for(const x of [-5.6,5.6]){
      b('椅背立柱',x,8.77,5.9,1.48,11,1.5,1)
      b('柱帽',x,19.77,5.9,1.8,.8,1.8,3)
    }
    b('靠背',0,12,5.9,9.72,6.9,1,5)
    b('靠背金边',0,18.9,5.9,9.72,.45,1.25,3)
    b('船徽',0,14.1,6.5,2.9,2.9,.28,3)
    b('松石',0,14.75,6.69,1.6,1.6,.18,20)
  })
  await model('die',b=>{
    b('象牙方骰',0,-5,0,10,10,10,12)
    for(let d=1;d<=6;d++){
      const spots=[[-1,-1],[1,1],[-1,1],[1,-1],[-1,0],[1,0]].slice(0,d-d%2)
      if(d%2)spots.push([0,0])
      for(let [x,y] of spots){
        x*=2.9;y*=2.9
        const k=d<=3?5:-5,c=d===1||d===4?13:7
        if(d===1||d===6)b('点数 '+d,x,k-.06,y,1.65,.12,1.65,c)
        if(d===2||d===5)b('点数 '+d,x,y-.825,k,1.65,1.65,.12,c)
        if(d===3||d===4)b('点数 '+d,k,y-.825,x,.12,1.65,1.65,c)
      }
    }
    for(const [slot,settings] of Object.entries({
      ground:{scale:[.48,.48,.48]},gui:{rotation:[30,40,0],scale:[1.1,1.1,1.1]},
      firstperson_righthand:{rotation:[0,35,12],scale:[.48,.48,.48]},
      thirdperson_righthand:{scale:[.46,.46,.46]}
    }))Project.display_settings[slot]=new DisplaySlot(slot,settings)
  })
  for(let i=1;i<=8;i++)await model('pawn'+i,b=>{
    const color=15+i, pair=fn=>[-1,1].forEach(fn)
    const eyes=(x,y,z)=>pair(s=>{
      b('眼睛',s*x,y,z,1.5,2,.5,25)
      b('高光',s*x-.24,y+1.25,z+.26,.62,.62,.16,24)
    })
    b('黄铜足环',0,0,0,11.8,1,10,3)
    b('珐琅底座',0,1,0,11,1.35,9.5,color)
    if(i===1){
      b('蟹壳',0,3.8,0,9,5.5,7,color)
      b('白肚皮',0,3.8,3.5,6,1.5,.5,12)
      pair(s=>{
        for(const z of [-2.5,0,2.5])b('蟹足',s*4,2.35,z,3,1.7,1.5,28)
        b('眼柄',s*2.6,9,1,1.6,2,1.8,color)
        b('大眼',s*2.6,10.5,1,3.4,3.6,3,24)
        b('钳臂',s*5,5,0,3,2.5,2.4,28)
        b('大钳',s*6.4,7,0,3,3.3,3.7,color)
        b('钳尖',s*7.2,10,0,1.4,2.6,3,color)
        b('钳尖',s*5.5,10,0,1.1,1.3,3,color)
      })
      eyes(2.6,11.2,2.55)
      b('笑脸',0,6,3.6,2.5,.6,.5,25)
      return
    }
    b('身体',0,2.35,0,8,6.5,7,color)
    b('胸脯',0,2.6,3.5,5.2,5,.6,i===4?31:24)
    pair(s=>b('脚掌',s*2.6,2.35,3,3,1.4,3,[3,5,7].includes(i)?17:color))
    if(i===2){
      b('狐脸',0,8,0,11,7.2,8,color)
      pair(s=>{
        b('立耳',s*3.8,15,0,3.4,3,3,color)
        b('黑耳尖',s*4.5,18,0,2,1.5,2.5,25)
        b('耳心',s*3.8,15,1.55,1.7,1.8,.3,24)
        b('白颊',s*4,8,3.7,3.9,2.6,1.2,24)
        b('黑手套',s*4,4,1,2,3,3,25)
      })
      b('吻部',0,8,4,5,3,3,24)
      b('鼻头',0,10,5.5,2.2,1.35,1,25)
      b('尾巴',4,3,-3,4,5,3,color)
      b('尾尖',5,7,-3,3,2,3,24)
      eyes(3,11.5,4.1)
    }else if(i===3){
      b('鸭头',0,7,0,10.6,8.3,8,color)
      b('鸭嘴',0,8.3,4.8,7,1.9,3.8,17)
      b('鸭嘴线',0,8.95,6.7,6.5,.32,.16,28)
      b('水手帽檐',0,15,0,9,1,7,29)
      b('水手帽',0,16,0,7,2,5.5,24)
      b('帽徽',0,16,2.9,1.6,1.6,.5,3)
      pair(s=>b('翅膀',s*4.6,4,0,2.5,3.5,5,color))
      eyes(3.1,11.5,4.1)
    }else if(i===4){
      b('蛙头',0,7,0,12.5,5.5,8,color)
      b('下巴',0,7,4,10,1.6,.5,31)
      pair(s=>{
        b('眼眶',s*3.6,11.6,1,5,4.8,5,color)
        b('眼白',s*3.6,12,3.4,4,4,.7,24)
        b('后腿',s*4.4,2.35,-.5,3.5,4.2,6,30)
        b('腮红',s*4.8,9.6,4.1,1.8,.85,.4,26)
      })
      eyes(3.6,13,3.9)
      b('笑脸',0,9.2,4.1,5,.65,.4,25)
      b('王冠',0,12.5,0,3.4,2,2,3)
      for(let n=-1;n<=1;n++)b('冠尖',n*1.35,14.5,0,.85,n===0?2.6:1.6,2,18)
    }else if(i===5){
      b('企鹅头',0,7,0,10,8.5,8,color)
      pair(s=>{
        b('面罩',s*2.2,7,4,4.5,6,1,24)
        b('鳍',s*4.7,3.8,0,2.5,5,4,color)
        b('耳罩',s*5.1,9.5,0,2.2,4,4,29)
      })
      b('头带',0,15,0,10.5,1.4,2,29)
      b('绒球',0,16,0,3,2.5,3,24)
      b('围巾',0,6,0,10.8,2,9.6,16)
      b('巾尾',3,3,4.5,2,4,1,16)
      b('鸟喙',0,9,5,3,1.8,2,17)
      eyes(2.7,10.2,4.65)
    }else if(i===6){
      b('鲨头',0,7,0,11.5,7.6,8,color)
      b('吻部',0,10,4,9.8,3,3,color)
      b('鲨口',0,7,4,9,3.2,1.2,25)
      b('白下巴',0,6.5,4,10,1,2,24)
      for(let n=-2;n<=2;n++)b('尖牙',n*1.8,8.9,4.8,1.1,1.2,.7,24)
      for(let n=0;n<4;n++)b('背鳍',n*.65,14.6+n*1.45,-1,5.6-n*1.35,1.45,2.8,29)
      pair(s=>{
        b('侧鳍',s*5.4,4.5,0,4.4,2.5,4,color)
        b('眼睛',s*4.1,11,5.5,1.4,1.6,.5,25)
      })
    }else if(i===7){
      b('鸮首',0,7,0,12,8.5,8,color)
      pair(s=>{
        b('耳羽',s*4,15,0,3.8,2,4,color)
        b('羽尖',s*5,17,0,1.8,1.8,3,color)
        b('金眼圈',s*2.9,8.7,4,5.35,5.5,1.3,18)
        b('眼白',s*2.9,9.2,4.8,4.35,4.4,.5,24)
        b('翅羽',s*4.6,3,0,2.6,5,5,9)
      })
      eyes(2.9,10.5,5.1)
      b('喙',0,8,5,1.6,2.2,1.7,17)
    }else{
      b('兔头',0,7,0,10,7,8,color)
      pair(s=>{
        b('长耳',s*2.95,14,0,3.2,8.6,3,color)
        b('内耳',s*2.95,14.8,1.5,1.65,6.8,.3,24)
        b('前爪',s*4,4,2,2.4,3.5,3,color)
        b('脸颊',s*1.2,7.8,4,2.5,2.3,1.6,24)
        b('蝴蝶结',s*1.5,5.25,4,2.7,2.4,1.2,28)
      })
      eyes(3,10.5,4.1)
      b('鼻',0,9.5,4.9,1.35,1,.5,28)
      b('丝带扣',0,5.6,4.65,1.5,1.7,.5,3)
    }
  })
  await model('house',b=>{
    b('石基',0,0,0,14,1.4,10,15)
    b('白墙',0,1.4,0,12,7,9,24)
    b('檐口',0,8.4,0,16,1,11,28)
    for(let i=0;i<4;i++) b('瓦顶',0,9.4+i*1.4,0,14-i*3.5,1.4,11,13)
    b('烟囱',4,10,-2,2,5,2,15)
    b('烟囱帽',4,15,-2,2.7,.8,2.7,28)
    for(const s of [-1,1]){
      b('门',0,1.4,s*4.5,2.6,5,.6,0)
      for(const side of [-1,1]){
        b('窗框',side*3.8,3,s*4.5,2.6,3.6,.5,29)
        b('灯窗',side*3.8,3.5,s*4.8,1.8,2.6,.3,31)
      }
    }
  })
  await model('beacon',b=>{
    b('礁石',0,0,0,13,2,11,7)
    for(let n=0;n<4;n++)b('灯塔塔身',0,2+n*3,0,9-n,3,9-n,n%2?16:24)
    b('塔门',0,2,4.5,2.5,4,.5,0)
    b('瞭望台',0,14,0,11,1.4,11,29)
    b('灯室',0,15.4,0,6,4,6,31)
    for(const x of [-3,3])for(const z of [-3,3])b('铜栏',x,15.4,z,.7,4,.7,0)
    b('塔顶',0,19.4,0,9,1.3,9,28)
    b('塔尖',0,20.7,0,6,1.6,6,16)
    b('避雷针',0,22.3,0,1.5,1.5,1.5,3)
  })
  for(const sea of [true,false])await model(sea?'tide':'guild',b=>{
    const cover=sea?29:28
    b('烫金底纸',0,0,0,12,.45,16,3)
    for(let i=0;i<5;i++){
      b('纸页',0,.45+i*.68,0,11.9,.52,15.9,12)
      b('页边',0,.97+i*.68,0,11.85,.16,15.85,15)
    }
    b('牌背',0,3.85,0,12,.35,16,cover)
    b('金边',0,4.2,0,11,.05,15,3)
    b('内框',0,4.25,0,10.4,.05,14.4,cover)
    for(const x of [-4,4])for(const z of [-6,6])b('角花',x,4.3,z,.85,.07,.85,4)
    if(sea){
      b('桅杆',0,4.3,-1,.48,.08,8,4)
      for(let i=0;i<5;i++)b('帆',-1-i*.25,4.3,-3+i*1.1,1+i*.5,.08,1,24)
      for(let i=0;i<3;i++)b('小帆',1+i*.38,4.3,-1+i*1.2,1+i*.75,.08,1.1,27)
      b('船身',0,4.3,2.7,8,.1,1.2,3)
      b('龙骨',0,4.3,3.65,6,.1,.75,4)
    }else{
      b('钱币',0,4.3,0,8,.08,6,3)
      b('钱币',0,4.39,0,6,.08,8,3)
      b('内圈',0,4.47,0,4.5,.08,4.5,4)
      b('方孔',0,4.55,0,2.5,.08,2.5,cover)
    }
  })
  return JSON.stringify(out)
})()
