// Measure isolated production drawings using the same Canvas2D rasterizer and compositor as the master.
const fs=require('fs'), path=require('path');
const {chromium}=require(process.env.PW);
const project=path.resolve(__dirname,'..'),kit=process.env.FILMKIT_HOME;
const cut=JSON.parse(fs.readFileSync(path.join(project,'timeline.json')));
const manifest=JSON.parse(fs.readFileSync(path.join(project,'manifest.json')));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox','--disable-gpu']});
 try{
  const page=await browser.newPage();
  const files=['filmkit/canvas/core.js','filmkit/canvas/engine.js',...manifest.helpers.map(h=>'filmkit/helpers/'+h+'.js')];
  for(const f of files)await page.addScriptTag({path:path.join(kit,f)});
  for(const f of manifest.libs)await page.addScriptTag({path:path.join(project,f)});
  const checks=await page.evaluate(cut=>{
    FK.scale=1;
    const canvas=FK.mk(1920,1080),g=canvas.getContext('2d',{willReadFrequently:true});
    const measure=FK.mk(1920,1080),m=measure.getContext('2d',{willReadFrequently:true});
    function bbox(draw,pixel){m.setTransform(1,0,0,1,0,0);m.clearRect(0,0,1920,1080);draw(m);
      const data=m.getImageData(0,0,1920,1080).data;let x0=1920,y0=1080,x1=-1,y1=-1;
      for(let y=0;y<1080;y++)for(let x=0;x<1920;x++){let k=(y*1920+x)*4;
        if(data[k+3]>100&&(!pixel||pixel(data,k))){x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=y;}}
      return {x:x0,y:y0,width:x1-x0+1,height:y1-y0+1};
    }
    function shot(id,t){const s=cut.shots.find(s=>s.id===id);FK.at=k=>cut.cues[k]-s.start;
      g.save();Film[id](g,t,t/(s.end-s.start));g.restore();}
    const out={riders:[],splashes:[],cats:[]};
    const rider=Cast.rider,crane=Inside.paper;
    const colors=[[45,62,72],[133,91,68],[101,89,79]];
    const selected=(d,k)=>colors.some(c=>c.every((v,i)=>Math.abs(v-d[k+i])<=2));
    for(const [id,t] of [['ride',0],['ride',2.52],['window',2.22],['duskwide',4.15]]){
      Cast.rider=(b,...pose)=>{const a=b.getTransform();
        const bounds=bbox(h=>{h.setTransform(a);rider(h,...pose);},selected);
        out.riders.push({shot:id,local_s:t,...bounds,percent:Math.round(bounds.height/10.8*100)/100});};
      shot(id,t);
    }Cast.rider=rider;
    // The full head drawings include their hair / ear tufts and the girl's short neck.
    const boyHeadSize=bbox(b=>P.xy(b,590,500,3*.75,c=>Cast.girlHead(c,.2))).height;
    const wolfHeadSize=bbox(b=>P.xy(b,590,500,3*Cast.headScale,c=>Cast.wolfHead(c,.2))).height;
    out.heads={girl:boyHeadSize/3,wolf:wolfHeadSize/3,ratio:wolfHeadSize/boyHeadSize};
    // Rerender only the crane onto transparency, and scan its opaque pixels for the closest point to the palm pad.
    Inside.paper=(b,...pose)=>{
      const a=b.getTransform(),hand=new DOMPoint(546+2.42*205,437+2.42*90).matrixTransform(a);
      const pt=new DOMPoint(pose[0],pose[1]).matrixTransform(a);
      bbox(h=>{h.setTransform(a);crane(h,...pose);});
      const data=m.getImageData(0,0,1920,1080).data;let closest=Infinity;
      for(let k=3;k<data.length;k+=4)if(data[k]>128){let i=(k-3)/4;closest=Math.min(closest,Math.hypot(i%1920-hand.x,(i/1920|0)-hand.y));}
      out.birdStart={anchorDistance:Math.hypot(pt.x-hand.x,pt.y-hand.y),closestOpaquePixel:closest};};
    shot('boy_b',0);Inside.paper=crane;
    Inside.paper=(b,x,y)=>{const pt=new DOMPoint(x,y).matrixTransform(b.getTransform());out.landings.push([x,y,pt.x,pt.y]);};
    out.landings=[];for(let frame of [1145,1146,1147,1161])shot('duskboy',frame/30-37);Inside.paper=crane;
    const ring=FK.surf.ring;
    FK.surf.ring=(b,x,y,t0,t,o)=>{if(Math.abs(t-t0-.7)>.0001)return;const a=b.getTransform();
     const bounds=bbox(h=>{h.setTransform(a);ring(h,x,y,t0,t,o);});
     out.splashes.push({at:t0+40,radiusPx:bounds.width/2});};
    for(let start of [1.2,2.4,3.6])shot('duskwide',start+.7);FK.surf.ring=ring;
    for(const id of ['boy','stamp','boy_b','duskboy']){
      let size;
      const cat=Inside.cat;Inside.cat=(b,x,y,s)=>{size=b.getTransform().a*s;};shot(id,0);Inside.cat=cat;
      const duration=cut.shots.find(s=>s.id===id).end-cut.shots.find(s=>s.id===id).start;
      const sampled=[];const patch=FK.mk(360,340),p=patch.getContext('2d',{willReadFrequently:true});
      for(let frame=0;frame<Math.round(duration*30);frame++){p.clearRect(0,0,360,340);
        cat(p,218,290,size,frame/30);
        const x=Math.round(218-18*size),rgba=p.getImageData(x,0,1,330).data;
        let y=0;while(y<330&&rgba[4*y+3]<120)y++;
        sampled.push(y);}
      out.cats.push({shot:id,frames:sampled.length,backExcursionPx:Math.max(...sampled)-Math.min(...sampled)});
    }
    return out;
  },cut);
  fs.writeFileSync(path.join(__dirname,'geometry.json'),JSON.stringify(checks,null,2)+'\n');
  console.log(JSON.stringify(checks,null,2));
 }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exit(1)});
