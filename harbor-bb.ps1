param([string]$expr='[document.title,typeof Blockbench,typeof Formats,document.body.innerText.slice(0,120)]')
$ErrorActionPreference='Stop'
$page=Invoke-RestMethod http://127.0.0.1:9836/json/list | ForEach-Object {$_} | Where-Object {$_.url -like 'https://web.blockbench.net/*' -and $_.type -eq 'page'} | Select-Object -First 1
$ws=[Net.WebSockets.ClientWebSocket]::new()
$token=[Threading.CancellationTokenSource]::new(45000).Token
$ws.ConnectAsync([uri]$page.webSocketDebuggerUrl,$token).GetAwaiter().GetResult() | Out-Null
if ($expr -eq 'export') {
  $expr=Get-Content harbor-model.js -Raw -Encoding utf8
  $save=$true
}
if ($expr -eq 'cards') {
  $expr=(Get-Content harbor-cards.js -Raw -Encoding utf8).Replace('CARD_DATA',(Get-Content build/hb-cards.json -Raw -Encoding utf8))
  $cards=$true
}
if ($expr -eq 'preview') {
  $table=(Get-Content build/hb-model.json -Raw -Encoding utf8 | ConvertFrom-Json).models.table.project
  $expr="(async()=>{newProject(Formats.java_block);await Codecs.project.parse($table, 'table.bbmodel');return Cube.all.length})()"
}
if ($expr -eq 'capture') {
  $expr='(()=>{let p=main_preview;p.setProjectionMode(false);Canvas.scene.getObjectByName("grid_group").visible=false;p.renderer.setSize(1100,900);p.camera.aspect=11/9;p.camera.updateProjectionMatrix();p.controls.target.set(8,6,8);p.camera.position.set(25,42,38);p.camera.lookAt(8,6,8);p.controls.update();p.render();return p.canvas.toDataURL()})()'
  $picture=$true
}
if ($expr -eq 'figures') {
  $bundle=Get-Content build/hb-model.json -Raw -Encoding utf8
  $expr='(async()=>{const models=('+ $bundle +').models;const p=JSON.parse(models.pawn1.project);p.elements=[];p.outliner=[];p.meta.model_format="free";for(const [i,name] of ["pawn1","pawn2","pawn3","pawn4","house","pawn5","pawn6","pawn7","pawn8","beacon"].entries()){const m=JSON.parse(models[name].project);for(const e of m.elements){for(const k of ["from","to","origin"]){e[k][0]+=(i%5-2)*21-8;e[k][1]+=(i<5?7:-21)-8;e[k][2]-=8}p.elements.push(e);p.outliner.push(e.uuid)}}newProject(Formats.free);await Codecs.project.parse(p,"figures.bbmodel");return Cube.all.length})()'
}
if ($expr -eq 'render') {
  $expr='(()=>{let p=main_preview;p.setProjectionMode(true);Canvas.scene.getObjectByName("grid_group").visible=false;p.renderer.setSize(1200,660);p.camOrtho.zoom=1;p.camOrtho.left=-55;p.camOrtho.right=55;p.camOrtho.top=30.25;p.camOrtho.bottom=-30.25;p.camera.updateProjectionMatrix();p.controls.target.set(0,3,0);p.camera.position.set(23,26,150);p.camera.lookAt(0,3,0);p.controls.update();p.render();return p.canvas.toDataURL()})()'
  $picture=$true
}
if ($expr -eq 'square') {
  $bundle=Get-Content build/hb-model.json -Raw -Encoding utf8
  $expr='(async()=>{const data=('+ $bundle +'),models=data.models;const p=JSON.parse(models.table.project);p.meta.model_format="free";for(const e of p.elements)for(const k of ["from","to","origin"])e[k]=e[k].map(v=>v-8);
  let idx=0;function insert(name,x,y,z,s,side=0){const m=JSON.parse(models[name].project);for(const e of m.elements){e.uuid=crypto.randomUUID();for(const k of ["from","to","origin"]){let [u,h,v]=e[k].map(t=>(t-8)*s);for(let j=0;j<side;j++)[u,v]=[-v,u];e[k]=[u+x,h+y,v+z]} const a=e.from,b=e.to;e.from=a.map((v,i)=>Math.min(v,b[i]));e.to=a.map((v,i)=>Math.max(v,b[i]));p.elements.push(e);p.outliner.push(e.uuid)}}
  function box(x,y,z,w,h,d,c){const e=structuredClone(p.elements[0]);e.uuid=crypto.randomUUID();e.from=[x-w/2,y,z-d/2];e.to=[x+w/2,y+h,z+d/2];for(const f of Object.values(e.faces)){const a=c%4*4,b=Math.floor(c/4)*2;f.uv=[a+.3,b+.3,a+3.7,b+1.7];f.texture=0}p.elements.push(e);p.outliner.push(e.uuid)}
  for(let side=0;side<4;side++)for(const dx of [-.604,.604]){
    const loc=(x,z)=>{for(let j=0;j<side;j++)[x,z]=[-z,x];return [x/.0975,z/.0975]}
    let [x,z]=loc(dx,2.58);insert("chair",x,-8,z,.86/1.56,side)
    ;[x,z]=loc(dx,1.504);insert("panel"+(idx+1),x,.154,z,1.2/1.56,side)
    ;[x,z]=loc(dx-.458,1.353);insert("gold"+[5,3,2,4,1,5,4,3][idx],x,.246,z,.211/1.56,side);idx++
  }
  insert("tide",-3.184,.2,.112,.24);insert("guild",3.184,.2,.112,.24)
  for(const [i,j] of [0,9,18,27,34,43,50,59].entries()){const [x,z]=data.route[j].map(a=>a*2.08);box(x,.21,z,.55,.07,.55,16+i);box(x,.28,z,.42,.57,.24,9);box(x,.85,z,.88,.62,.22,16+i);box(x,1.47,z,.47,.45,.47,12);box(x,1.81,z,.49,.14,.49,0)}
  newProject(Formats.free);await Codecs.project.parse(p,"square.bbmodel");return Cube.all.length})()'
}
if ($expr -eq 'squareview') {
  $expr='(()=>{let p=main_preview;p.setProjectionMode(true);Canvas.scene.getObjectByName("grid_group").visible=false;p.renderer.setSize(1320,1160);p.camOrtho.zoom=1;p.camOrtho.left=-36;p.camOrtho.right=36;p.camOrtho.top=31.64;p.camOrtho.bottom=-31.64;p.camera.updateProjectionMatrix();p.controls.target.set(0,-.6,0);p.camera.position.set(-55,158,137);p.camera.lookAt(0,-.6,0);p.controls.update();p.render();return p.canvas.toDataURL()})()'
  $picture=$true
}
if ($expr -eq 'bay') {
  $bundle=Get-Content build/hb-model.json -Raw -Encoding utf8
  $expr='(async()=>{const data=('+ $bundle +'),models=data.models;const p=JSON.parse(models.table.project);for(const [name,x,y,z,s] of [["tide",-3.184,.2,.112,.295],["guild",3.184,.2,.112,.295],...[0,4,11,16,22,28,33,37].map((j,i)=>["pawn"+(i+1),data.route[j][0]*2.08,.176,data.route[j][1]*2.08,.068]),["house",-2.08,.17,10.4,.052],["beacon",-4.16,.17,10.4,.052]]){const m=JSON.parse(models[name].project);for(const e of m.elements){for(const k of ["from","to","origin"]){e[k]=e[k].map((v,i)=>8+(v-8)*s+[x,y,z][i])}p.elements.push(e);p.outliner.push(e.uuid)}}newProject(Formats.java_block);await Codecs.project.parse(p,"bay.bbmodel");return Cube.all.length})()'
}
if ($expr -eq 'bayview' -or $expr -eq 'mapview') {
  $pos=if ($expr -eq 'bayview') {'-55,121,137'} else {'0,165,0.01'}
  $expr='(()=>{let p=main_preview;p.setProjectionMode(true);Canvas.scene.getObjectByName("grid_group").visible=false;p.renderer.setSize(1440,1200);p.camOrtho.zoom=1;p.camOrtho.left=-17.4;p.camOrtho.right=17.4;p.camOrtho.top=14.5;p.camOrtho.bottom=-14.5;p.camera.updateProjectionMatrix();p.controls.target.set(8,6,8);p.camera.position.set('+$pos+');p.camera.lookAt(8,6,8);p.controls.update();p.render();return p.canvas.toDataURL()})()'
  $picture=$true
  $expr=$expr.Replace('target.set(8,6,8)','target.set(0,5.7,0)').Replace('lookAt(8,6,8)','lookAt(0,5.7,0)').Replace('p.camera.position.set(', 'p.controls.target.set(0,5.7,0);p.camera.position.set(').Replace('17.4','19.2').Replace('14.5','16')
}
$request=@{id=1;method='Runtime.evaluate';params=@{expression=$expr;returnByValue=$true;awaitPromise=$true}}|ConvertTo-Json -Compress
$ws.SendAsync([ArraySegment[byte]][Text.Encoding]::UTF8.GetBytes($request),'Text',$true,$token).GetAwaiter().GetResult()|Out-Null
do {
  $buf=New-Object byte[] 65536
  $ms=[IO.MemoryStream]::new()
  do {
    $r=$ws.ReceiveAsync([ArraySegment[byte]]$buf,$token).GetAwaiter().GetResult()
    $ms.Write($buf,0,$r.Count)
  } until($r.EndOfMessage)
  $answer=[Text.Encoding]::UTF8.GetString($ms.ToArray())|ConvertFrom-Json
} until ($answer.id -eq 1)
$ws.Dispose()
if ($answer.result.exceptionDetails) {throw $answer.result.result.description}
if ($cards) {
  [IO.File]::WriteAllText("$pwd\build\hb-faces.json",$answer.result.result.value)
} elseif ($picture) {
  [IO.File]::WriteAllBytes("$pwd\build\hb-preview.png",[Convert]::FromBase64String($answer.result.result.value.Split(',')[1]))
} elseif ($save) {
  [IO.File]::WriteAllText("$pwd\build\hb-model.json",$answer.result.result.value)
} else {$answer.result.result.value}
