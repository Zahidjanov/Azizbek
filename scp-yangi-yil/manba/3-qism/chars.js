import * as T from 'three';
import {RoundedBoxGeometry} from './node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
export const V=(x,y,z)=>new T.Vector3(x,y,z);
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,u)=>a+(b-a)*u, ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
export const rnd=s=>{let x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export function canv(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;t.c=c;t.g=g;return t}
export function noiseTex(w,base,amp,n=4000,fx){return canv(w,w,(g)=>{g.fillStyle=base;g.fillRect(0,0,w,w);for(let i=0;i<n;i++){const v=rnd(i*1.7);g.fillStyle=v>.5?`rgba(255,255,255,${amp*rnd(i+.3)})`:`rgba(0,0,0,${amp*1.3*rnd(i+.6)})`;const s=1+rnd(i+.1)*w/40;g.fillRect(rnd(i+.2)*w,rnd(i+.4)*w,s,s*rnd(i+.9))}fx&&fx(g,w)})}
export const crack=(g,x,y,a,l,w)=>{g.lineWidth=w;g.beginPath();g.moveTo(x,y);for(let i=0;i<l;i++){a+=(rnd(x+y+i)-.5)*1.3;x+=Math.cos(a)*11;y+=Math.sin(a)*11;g.lineTo(x,y);if(rnd(i+x)>.8&&w>1){g.stroke();crack(g,x,y,a+1,l*.4|0,w*.6);g.lineWidth=w;g.beginPath();g.moveTo(x,y)}}g.stroke()};
export const M=(color,o={})=>new T.MeshStandardMaterial({color,roughness:.75,metalness:0,...o});
const fab=noiseTex(256,'#999',.10,9000);fab.wrapS=fab.wrapT=T.RepeatWrapping;
export const cloth=(c,o={})=>M(c,{roughness:.9,bumpMap:fab,bumpScale:1.2,...o});
export function box(w,h,d,m,r=.06,seg=2){const x=new T.Mesh(new RoundedBoxGeometry(w,h,d,seg,Math.min(r,w/2.01,h/2.01,d/2.01)),m);x.castShadow=x.receiveShadow=true;return x}
export function mesh(g,m){const x=new T.Mesh(g,m);x.castShadow=x.receiveShadow=true;return x}
export function grp(p,x=0,y=0,z=0){const g=new T.Group();g.position.set(x,y,z);p&&p.add(g);return g}
export const put=(p,m,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{m.position.set(x,y,z);m.rotation.set(rx,ry,rz);p.add(m);return m};

// ---------- face drawing ----------
export function drawFace(g,W,f){ // f:{open,wide,px,py,brow,bh,mouth,smile,mw,blush,sweat}
 const s=W/256;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,W);g.scale(s,s);g.lineCap='round';
 for(const k of[-1,1]){const x=128+k*56,y=112,op=cl(f.open,0,1.2);
  if(op<.12){g.strokeStyle='#15100f';g.lineWidth=9;g.beginPath();g.moveTo(x-20,y+4);g.quadraticCurveTo(x,y+(f.happy?-12:14),x+20,y+4);g.stroke()}
  else{const w=f.wide;g.save();g.translate(x,y);
   if(w>.05){g.fillStyle='#fff';g.beginPath();g.ellipse(0,0,lerp(19,30,w),lerp(27,34,w)*op,0,0,7);g.fill();g.lineWidth=5;g.strokeStyle='#15100f';g.stroke();g.clip()}
   g.fillStyle='#15100f';g.beginPath();g.ellipse(f.px*lerp(5,12,w),f.py*lerp(5,12,w),lerp(18,10,w),lerp(27,12,w)*op,0,0,7);g.fill();
   g.fillStyle='#fff';g.beginPath();g.ellipse(f.px*lerp(5,12,w)-lerp(6,3,w),f.py*lerp(5,12,w)-lerp(10,4,w)*op,lerp(6,3.5,w),lerp(8,4,w)*op,0,0,7);g.fill();g.restore()}
  g.strokeStyle=f.browc||'#17110f';g.lineWidth=11;g.beginPath();const by=y-46-f.bh*14;g.moveTo(x-k*22,by+f.brow*12);g.lineTo(x+k*24,by-f.brow*12);g.stroke();
  if(f.blush){g.fillStyle=`rgba(255,90,90,${.35*f.blush})`;g.beginPath();g.ellipse(x+k*18,y+48,17,10,0,0,7);g.fill()}}
 const my=184,mw=f.mw||34,o=cl(f.mouth);
 if(o<.08){g.strokeStyle='#2a1512';g.lineWidth=8;g.beginPath();g.moveTo(128-mw,my-f.smile*10);g.quadraticCurveTo(128,my+f.smile*22,128+mw,my-f.smile*10);g.stroke()}
 else{const h=10+o*34;g.fillStyle='#3a0d10';const mp=()=>{g.beginPath();g.moveTo(128-mw,my-f.smile*9);g.quadraticCurveTo(128,my-f.smile*4-6,128+mw,my-f.smile*9);g.bezierCurveTo(128+mw,my+h,128-mw,my+h,128-mw,my-f.smile*9);g.closePath()};mp();g.save();g.fill();g.clip();g.fillStyle='#fff';g.fillRect(128-mw,my-16,mw*2,14);g.fillStyle='#d9575f';g.beginPath();g.ellipse(128,my+h*.85,mw*.6,h*.4,0,0,7);g.fill();g.restore();mp();g.strokeStyle='#2a1512';g.lineWidth=5;g.stroke()}
 if(f.sweat){g.fillStyle='rgba(190,230,255,.9)';g.beginPath();g.ellipse(222,80+f.sweat*50,7,12,0,0,7);g.fill()}
}
export const F0={open:1,wide:0,px:0,py:0,brow:0,bh:0,mouth:0,smile:.2,mw:34,blush:0,sweat:0,happy:0};

// ---------- humanoid ----------
const goo=new T.MeshStandardMaterial({color:0x050407,roughness:.12,metalness:.35,envMapIntensity:1.6});
export {goo};
export function Human(o){
 const g=new T.Group(),P={g};const skin=o.skinM||M(o.skin,{roughness:.6,bumpMap:fab,bumpScale:.3}),top=o.topM||cloth(o.top),pants=o.pantsM||cloth(o.pants||0x20242e),shoe=M(o.shoe||0xdddddd,{roughness:.5});
 const hips=P.hips=grp(g,0,.86,0);const tor=P.tor=grp(hips);
 if(o.puffer){for(let i=0;i<4;i++)put(tor,box(.76-(i==3?.06:0),.225,.46-(i==3?.04:0),top,.1,3),0,.1+i*.19,0);
  put(tor,box(.56,.17,.42,top,.08,3),0,.84,0);const z=M(o.trim,{emissive:o.trim,emissiveIntensity:.35});put(tor,box(.022,.76,.02,z,.005),0,.42,.232);
  put(tor,mesh(new T.PlaneGeometry(.2,.13),new T.MeshStandardMaterial({map:canv(200,130,(c,w,h)=>{c.fillStyle='#C8FF3D';c.fillRect(0,0,w,h);c.fillStyle='#101014';c.font='900 100px Mont';c.textAlign='center';c.fillText('16',w/2,102)}),roughness:.6})),.2,.6,.236)
 }else{put(tor,box(.74,.82,.42,top,.09,3),0,.41,0);if(o.collar)put(tor,box(.5,.14,.4,cloth(o.collar),.06,3),0,.84,0);if(o.coat){put(tor,box(.8,.75,.48,top,.08),0,-.3,0)}}
 const head=P.head=grp(tor,0,.9,0);const hb=put(head,box(.66,.62,.58,skin,.16,5),0,.33,0);
 const c=document.createElement('canvas');c.width=c.height=256;const tx=P.tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;const cg=c.getContext('2d');
 const fp=P.fp=put(head,new T.Mesh(new T.PlaneGeometry(.56,.56),new T.MeshStandardMaterial({map:tx,transparent:true,roughness:.6,polygonOffset:true,polygonOffsetFactor:-2})),0,.32,.293);fp.receiveShadow=true;
 if(o.noface)fp.visible=false;
 for(const k of[-1,1])put(head,box(.08,.16,.12,skin,.04),k*.345,.3,0);
 if(o.ear)put(head,box(.03,.09,.02,M(0xffffff,{metalness:.8,roughness:.2}),.008),.375,.18,.03);
 if(o.hair!==undefined){const hm=M(o.hair,{roughness:.55}),hh=P.hair=grp(head);
  if(o.style=='long'){put(hh,box(.74,.3,.68,hm,.14,4),0,.56,-.02);put(hh,box(.74,.8,.24,hm,.1,3),0,.2,-.26);for(const k of[-1,1])put(hh,box(.13,.7,.34,hm,.06),k*.36,.2,-.08);put(hh,box(.6,.16,.1,hm,.05),0,.58,.28,.15)}
  else{put(hh,box(.7,.24,.62,hm,.12,4),0,.57,-.03);put(hh,box(.7,.4,.2,hm,.08,3),0,.4,-.24);
   for(let i=0;i<64;i++){const a=rnd(i)*6.283,r=.1+.27*Math.sqrt(rnd(i+.5)),x=Math.cos(a)*r*1.08,z=Math.sin(a)*r-.02,fr=z>.12;const l=.2+rnd(i+.2)*.16;const m=mesh(new T.ConeGeometry(.055+.03*rnd(i+.7),l,5),hm);
    const out=r/.37;m.position.set(x*1.05,.68-out*out*.13,z);m.rotation.set((fr?1.9:1.1)*z/.3*out,0,-x/.3*1.5*out,'XZY');if(fr){m.position.y-=.05;m.position.z+=.05;m.rotation.x=2.55+rnd(i)*.35;m.rotation.z=(rnd(i+.9)-.5)*.7}hh.add(m)}
   for(let i=0;i<54;i++){const row=i%3,a=-2.9+2.66*((i/3|0)/17);const l=.2+rnd(i+.2)*.1;const m=mesh(new T.ConeGeometry(.085+.02*rnd(i),l,5),hm);m.position.set(Math.cos(a)*.37,.64-row*.16-rnd(i+.6)*.05,Math.sin(a)*.33-.01);m.rotation.order='YXZ';m.rotation.y=Math.PI/2-a;m.rotation.x=2.55-row*.0+rnd(i+.4)*.3;hh.add(m)}}}
 if(o.beard)put(head,box(.6,.2,.12,M(o.beard),.06),0,.08,.26);
 const limb=(k,arm)=>{const r=grp(arm?tor:hips,k*(arm?.475:.19),arm?.74:0,0);const w=arm?.23:.3;const m=arm?top:pants;
  if(arm&&o.puffer){put(r,box(.27,.24,.29,m,.1,3),0,-.06,0);put(r,box(.26,.2,.28,m,.09,3),0,-.22,0)}else put(r,box(w,arm?.42:.46,arm?.25:.32,m,.07),0,arm?-.14:-.2,0);
  const e=grp(r,0,arm?-.34:-.42,0);if(arm&&o.puffer){put(e,box(.25,.19,.27,m,.09,3),0,-.06,0);put(e,box(.24,.16,.26,m,.08,3),0,-.2,0)}else put(e,box(w*.95,arm?.34:.42,arm?.24:.3,m,.07),0,arm?-.13:-.18,0);
  const h=put(e,box(arm?.19:.31,arm?.18:.15,arm?.21:.44,arm?(o.glove||skin):shoe,.06,3),0,arm?-.36:-.37,arm?0:.06);return[r,e,h]};
 [P.la,P.le,P.lh]=limb(1,1);[P.ra,P.re,P.rh]=limb(-1,1);[P.ll,P.lk]=limb(1,0);[P.rl,P.rk]=limb(-1,0);
 g.traverse(x=>{if(x.isMesh&&x!==fp)x.castShadow=true});
 P.face=f=>{drawFace(cg,256,{...F0,browc:o.browc,...f});tx.needsUpdate=true};
 // pose: angles; arms [fwd, out, elbow]
 P.pose=(p={})=>{const z=[0,0,0],L=p.l||[0,.08,.15],R=p.r||[0,.08,.15],A=p.ll||z,B=p.rl||z,H=p.h||z;
  hips.position.y=.86+(p.y||0);hips.rotation.set(p.hipx||0,p.twist||0,p.roll||0);tor.rotation.set(p.lean||0,p.tt||0,0);head.rotation.set(H[0],H[1],H[2]);
  P.la.rotation.set(-L[0],0,L[1]);P.le.rotation.set(-L[2],L[3]||0,L[4]||0);P.ra.rotation.set(-R[0],0,-R[1]);P.re.rotation.set(-R[2],-(R[3]||0),-(R[4]||0));
  P.ll.rotation.set(-A[0],0,A[2]||0);P.lk.rotation.x=A[1];P.rl.rotation.set(-B[0],0,-(B[2]||0));P.rk.rotation.x=B[1]};
 P.pose();P.face({});return P}
export const walk=(ph,a=.6)=>({y:-Math.abs(Math.sin(ph))*.04+.0,ll:[Math.sin(ph)*a,cl(-Math.cos(ph))*a*1.1],rl:[-Math.sin(ph)*a,cl(Math.cos(ph))*a*1.1],l:[-Math.sin(ph)*a,.1,.5],r:[Math.sin(ph)*a,.1,.5]});

// ---------- SCP-035 mask ----------
export function Mask(){
 const W=.66,H=.86,g=new T.Group();const geo=new T.PlaneGeometry(W,H,72,90),p=geo.attributes.position;const G=(x,y,cx,cy,sx,sy)=>Math.exp(-((x-cx)**2/(sx*sx)+(y-cy)**2/(sy*sy)));
 for(let i=0;i<p.count;i++){const x=p.getX(i)/(W/2),y=p.getY(i)/(H/2);const r=x*x+y*y*.92;let z=.24*Math.sqrt(Math.max(0,1-r*.97));
  z+=.085*G(x,y,0,-.02,.13,.24)+.05*G(x,y,0,-.13,.17,.1);z+=.03*(G(x,y,.42,-.16,.22,.17)+G(x,y,-.42,-.16,.22,.17));z+=.03*(G(x,y,.4,.42,.3,.1)+G(x,y,-.4,.42,.3,.1));z-=.045*(G(x,y,.4,.2,.2,.12)+G(x,y,-.4,.2,.2,.12));z+=.02*G(x,y,0,-.75,.25,.14);p.setZ(i,z)}
 geo.computeVertexNormals();const c=document.createElement('canvas');c.width=640;c.height=832;const cg=c.getContext('2d');const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;
 const crk=canv(640,832,(q,w,h)=>{q.clearRect(0,0,w,h);q.strokeStyle='rgba(60,50,45,.55)';crack(q,430,60,1.9,16,2.2);crack(q,110,560,-1,9,1.6);q.strokeStyle='rgba(60,50,45,.3)';crack(q,560,470,2.6,9,1.4)}).c;
 const mat=new T.MeshPhysicalMaterial({map:tx,alphaTest:.5,roughness:.3,clearcoat:.7,clearcoatRoughness:.2,side:T.DoubleSide,envMapIntensity:.7});
 const m=mesh(geo,mat);m.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:tx,alphaTest:.5});g.add(m);
 const back=put(g,mesh(new T.SphereGeometry(.29,24,18),goo),0,0,-.03);back.scale.set(1,1.3,.55);
 const gl=[-1,1].map(k=>put(g,new T.Mesh(new T.SphereGeometry(.0085,10,8),new T.MeshBasicMaterial({color:0xffffff})),k*.132,.085,.21));
 const dr=[];for(let i=0;i<7;i++){const d=mesh(new T.CapsuleGeometry(.018+.012*rnd(i),1,4,8),goo);g.add(d);dr.push(d)}
 // s:{smile,open,drip,glow(color),glowI,look}
 const draw0=s=>{const q=cg,w=640,h=832;q.setTransform(1,0,0,1,0,0);q.clearRect(0,0,w,h);q.save();q.beginPath();q.moveTo(320,14);q.bezierCurveTo(560,14,636,190,626,400);q.bezierCurveTo(618,600,480,800,320,820);q.bezierCurveTo(160,800,22,600,14,400);q.bezierCurveTo(4,190,80,14,320,14);q.closePath();
  const gr=q.createRadialGradient(320,380,60,320,416,480);gr.addColorStop(0,'#fbf6ec');gr.addColorStop(.7,'#ece3d2');gr.addColorStop(1,'#a99c87');q.fillStyle=gr;q.fill();q.clip();
  for(const k of[-1,1]){const x=320+k*132;const a=q.createRadialGradient(x+k*10,500,4,x+k*10,500,85);a.addColorStop(0,'rgba(190,60,50,.35)');a.addColorStop(1,'rgba(190,60,50,0)');q.fillStyle=a;q.fillRect(0,380,640,240);
   const b=q.createRadialGradient(x,330,20,x,330,110);b.addColorStop(0,'rgba(50,30,40,.55)');b.addColorStop(1,'rgba(50,30,40,0)');q.fillStyle=b;q.fillRect(0,200,640,260)}
  q.drawImage(crk,0,0);const S=s.smile,O=s.open||0;q.fillStyle='#030204';q.strokeStyle='#030204';q.lineCap='round';
  for(const k of[-1,1]){q.save();q.translate(320+k*130,336);q.scale(k,1);const up=S;q.beginPath();q.moveTo(-68,10+up*14);q.quadraticCurveTo(0,-34-up*34,72,12+up*20-(S<0?-S*-26:0));q.quadraticCurveTo(4,26-up*26+(S<0?14:0),-68,10+up*14);q.fill();q.lineWidth=9;q.beginPath();q.moveTo(-64,-66+up*10+(S<0?S*26:0));q.quadraticCurveTo(4,-108-up*16,80,-58+up*8-(S<0?S*30:0));q.stroke();q.restore()}
  // mouth
  const my=600-S*4,mw=lerp(120,172,cl(S)),up=S*74,t=26+O*60;q.beginPath();q.moveTo(320-mw,my-up);q.quadraticCurveTo(320,my+up*.72-t*.45,320+mw,my-up);q.quadraticCurveTo(320,my+up*1.25+t,320-mw,my-up);q.fill();q.lineWidth=12;q.stroke();
  q.lineWidth=5;q.strokeStyle='rgba(70,45,40,.5)';for(const k of[-1,1]){q.beginPath();q.arc(320+k*(mw+14),my-up,26,k>0?-1:2.1,k>0?1:4.1);q.stroke()}
  // drips
  const D=s.drip??.5;q.fillStyle='#050308';for(let i=0;i<13;i++){const side=i<8?(i%2?1:-1):0;const x0=side?320+side*(130-60+rnd(i+3)*120):320-90+(i-8)*45;const xm=(x0-320)/mw;const y0=side?345:my-up+(1-xm*xm)*(up*1.6)-4;const ln=D*(60+rnd(i*3.3)*330)*(side?1:.7),wd=3+rnd(i+9)*8;q.beginPath();q.moveTo(x0-wd,y0);q.lineTo(x0-wd*.6,y0+ln);q.arc(x0,y0+ln,wd*.85,Math.PI,0,true);q.lineTo(x0+wd,y0);q.fill()}
  q.restore();tx.needsUpdate=true;
  gl.forEach((e,i)=>{e.visible=(s.glowI??1)>0;e.material.color.setHex(s.glow??0xffffff).multiplyScalar(s.glowI??1);e.position.x=(i?1:-1)*.132+(s.lx||0)*.03;e.position.y=.085+(s.ly||0)*.02+(S<0?-.01:0)});
  dr.forEach((d,i)=>{const l=.05+(D*.28+(s.t?(.5+.5*Math.sin(s.t*.7+i*2))*.05:0))*rnd(i+1.5);d.scale.y=l;const x=(i-3)*.045;d.position.set(x,-.40+Math.abs(x)*.5-l/2,.04);d.visible=D>.1})};
 const tmp=document.createElement('canvas');tmp.width=640;tmp.height=832;const tq=tmp.getContext('2d');
 const draw=s=>{draw0(s);if(s.sR===undefined)return;tq.clearRect(0,0,640,832);tq.drawImage(c,0,0);draw0({...s,smile:s.sR});cg.clearRect(0,0,320,832);cg.drawImage(tmp,0,0,320,832,0,0,320,832);
  if(s.gold){cg.save();cg.globalCompositeOperation='source-atop';cg.globalAlpha=s.gold;cg.strokeStyle='#ffc53d';cg.shadowColor='#ffe9a0';cg.shadowBlur=14;cg.lineJoin='round';cg.lineWidth=13;cg.beginPath();cg.moveTo(320,0);for(let i=1;i<=16;i++)cg.lineTo(320+(i==16?0:(rnd(i*3.1)-.5)*46),i*52);cg.stroke();cg.lineWidth=5;for(const[i,k]of[[3,1],[6,-1],[10,1],[12,-1]]){cg.beginPath();cg.moveTo(320+(rnd(i*3.1)-.5)*46,i*52);cg.lineTo(320+k*60,i*52+30);cg.lineTo(320+k*95,i*52+18);cg.stroke()}cg.restore()}tx.needsUpdate=true};
 draw({smile:1});return{g,draw,m}}

// ---------- Santa hat ----------
export function Hat(s=1,col=0xc41620){const g=new T.Group(),r=cloth(col),w=cloth(0xf4f1ea,{bumpScale:4});let y=0;const b=grp(g);let n=b;for(let i=0;i<6;i++){const a=.3*(1-i/6.3),c=.3*(1-(i+1)/6.3);put(n,mesh(new T.CylinderGeometry(c,a,.15,16),r),0,.07,0);n=grp(n,0,.13,0);put(n,mesh(new T.SphereGeometry(c*1.0,16,10),r),0,0,0);n.rotation.z=-.22}
 put(n,mesh(new T.SphereGeometry(.09,14,10),w),0,.03,0);const t=put(g,mesh(new T.TorusGeometry(.3,.075,10,24),w),0,.02,0,Math.PI/2);g.scale.setScalar(s);return g}

// ---------- SCP-173 : stacked cracked concrete with rebar (own design) ----------
export function S173(){const g=new T.Group();const tx=noiseTex(512,'#8d8a83',.16,9000,(c)=>{c.strokeStyle='rgba(20,18,16,.8)';crack(c,60,40,1,30,3);crack(c,400,100,2,24,2.5);crack(c,240,420,-.6,20,2);for(let i=0;i<9;i++){c.fillStyle='rgba(90,60,35,.14)';c.fillRect(rnd(i)*500,rnd(i+2)*300,14+30*rnd(i+4),200*rnd(i+5))}});
 const m=M(0xffffff,{map:tx,bumpMap:tx,bumpScale:6,roughness:.95}),rb=M(0x6b3a20,{metalness:.7,roughness:.6});
 put(g,box(.42,.62,.46,m,.07),-.25,.31,0,0,.1);put(g,box(.42,.62,.46,m,.07),.25,.31,.03,0,-.08);put(g,box(1,.62,.66,m,.12),0,.9,0,0,.05,.02);put(g,box(.84,.5,.58,m,.1),0,1.42,0,0,-.06,-.03);
 const h=grp(g,0,1.62,.02);put(h,box(.84,.86,.74,m,.2,4),0,.42,0);
 const fc=canv(512,512,(c)=>{c.clearRect(0,0,512,512);const sp=(x,y,r,col,n)=>{for(let i=0;i<n;i++){const a=rnd(i+x)*6.28,d=r*Math.sqrt(rnd(i+y+.5))*(rnd(i+.77)>.86?1.45:1);c.fillStyle=col;c.globalAlpha=.5;c.beginPath();c.arc(x+Math.cos(a)*d,y+Math.sin(a)*d,1+rnd(i)*5,0,7);c.fill()}c.globalAlpha=1};
  for(const x of[150,362]){sp(x,190,72,'#0c0c0c',1400);sp(x,190,46,'#4c9a2a',900);sp(x,190,18,'#050505',300)}for(let i=0;i<9;i++){const x=110+i*36;c.fillStyle='#8c1512';c.fillRect(x,340+rnd(i)*18,8,50+rnd(i+1)*110)}sp(256,345,30,'#8c1512',200);for(let i=0;i<8;i++)sp(140+i*33,345+Math.sin(i)*9,26,'#a01a14',170)});
 put(h,new T.Mesh(new T.PlaneGeometry(.72,.72),new T.MeshStandardMaterial({map:fc,transparent:true,roughness:.8})),0,.42,.375);
 const A=[-1,1].map(k=>{const a=grp(g,k*.52,1.5,.05);put(a,box(.22,.5,.24,m,.06),0,-.2,0);const e=grp(a,0,-.42,0);put(e,box(.2,.44,.22,m,.06),0,-.18,0);return[a,e]});
 for(const[x,y,z,rx,rz]of[[.3,2.62,-.1,0,.3],[-.2,2.66,0,.2,-.2],[.62,1.68,0,0,1.1],[-.55,1.1,-.2,1,1]])put(g,mesh(new T.CylinderGeometry(.018,.018,.34,6),rb),x,y,z,rx,0,rz);
 const pose=(k=0)=>{const q=[[.9,.1,1.3,.9,.1,1.3],[2.6,.25,.3,.2,.2,.4],[.3,.3,.2,2.8,.2,.2],[1.6,.1,0,1.6,.1,0],[2.7,.3,.4,2.7,.3,.4]][k%5];A[1][0].rotation.set(-q[0],0,q[1]);A[1][1].rotation.x=-q[2];A[0][0].rotation.set(-q[3],0,-q[4]);A[0][1].rotation.x=-q[5];h.rotation.set(0,[0,.35,-.35,.1,0][k%5],[0,.12,-.12,.2,0][k%5])};pose();return{g,h,pose}}

// ---------- SCP-096 ----------
export function S096(){const g=new T.Group();const tx=noiseTex(256,'#c9c0b8',.07,3000);const m=M(0xffffff,{map:tx,roughness:.55,bumpMap:tx,bumpScale:1}),dk=M(0x6d5f5a);
 const hip=grp(g,0,1.12,0),tor=grp(hip);put(tor,box(.42,.3,.28,m,.1,3),0,.02,0);put(tor,box(.34,.4,.24,m,.1,3),0,.3,0);put(tor,box(.6,.52,.34,m,.13,4),0,.68,0);for(let i=0;i<4;i++)put(tor,box(.5,.03,.03,dk,.012),0,.5+i*.09,.165);
 put(tor,box(.17,.2,.18,m,.06),0,.98,.03);const h=grp(tor,0,1.04,.05);put(h,box(.5,.62,.52,m,.2,5),0,.28,0);
 const fc=canv(256,256,c=>{c.clearRect(0,0,256,256);c.fillStyle='#111';for(const x of[70,186]){c.beginPath();c.ellipse(x,110,11,14,0,0,7);c.fill()}c.strokeStyle='#5a2c2c';c.lineWidth=7;c.beginPath();c.moveTo(88,190);c.quadraticCurveTo(128,176,168,190);c.stroke()});
 const limb=(k,arm)=>{const r=grp(arm?tor:hip,k*(arm?.36:.14),arm?.86:-.05,0),w=arm?.13:.17,l=arm?.72:.54;put(r,box(w,l,w,m,.06,3),0,-l/2+.04,0);const e=grp(r,0,-l+.06,0);put(e,box(w*.85,l,w*.85,m,.055,3),0,-l/2+.04,0);const hd=grp(e,0,-l+.02,0);if(arm){put(hd,box(.15,.16,.08,m,.03),0,-.04,0);for(let i=0;i<4;i++)put(hd,box(.028,.2,.035,m,.012),(i-1.5)*.038,-.2,0)}else put(hd,box(.18,.1,.36,m,.04),0,0,.09);return[r,e,hd]};
 const[la,le]=limb(1,1),[ra,re]=limb(-1,1),[ll,lk]=limb(1,0),[rl,rk]=limb(-1,0);const hat=Hat(1.02);hat.scale.set(.98,1.15,1);hat.position.set(0,.12,0);
 const sleeve=put(h,mesh(new T.CylinderGeometry(.33,.36,.62,18),cloth(0xc41620)),0,.32,0);hat.position.y=.6;h.add(hat);const br=put(h,mesh(new T.TorusGeometry(.36,.07,8,22),cloth(0xf4f1ea)),0,.02,0,Math.PI/2);const smile=put(h,new T.Mesh(new T.PlaneGeometry(.4,.4),new T.MeshStandardMaterial({transparent:true,map:canv(200,200,c=>{c.strokeStyle='#fff';c.lineWidth=14;c.lineCap='round';c.beginPath();c.arc(100,70,60,.5,2.64);c.stroke();c.fillStyle='#fff';for(const x of[60,140]){c.beginPath();c.arc(x,60,11,0,7);c.fill()}})})),0,.33,.365);
 const pose=(s,t=0)=>{const pt=s=='party';[hat,sleeve,br,smile].forEach(x=>x.visible=pt);hip.position.y=1.12;hip.rotation.set(0,0,0);
  if(s=='cry'){tor.rotation.set(.34+Math.sin(t*23)*.012,0,Math.sin(t*19)*.012);h.rotation.set(.5,0,0);la.rotation.set(-.95,0,-.12);le.rotation.set(-2.2,0,-.22);ra.rotation.set(-.95,0,.12);re.rotation.set(-2.2,0,.22);ll.rotation.set(0,0,.05);rl.rotation.set(0,0,-.05);lk.rotation.x=rk.rotation.x=0}
  else if(s=='stand'){tor.rotation.set(.2,0,0);h.rotation.set(.45,0,0);la.rotation.set(0,0,.08);ra.rotation.set(0,0,-.08);le.rotation.set(-.15,0,0);re.rotation.set(-.15,0,0);ll.rotation.set(0,0,.05);rl.rotation.set(0,0,-.05);lk.rotation.x=rk.rotation.x=0}
  else{const b=Math.sin(t*6);hip.position.y=1.12+Math.abs(b)*.06;tor.rotation.set(0,b*.1,b*.06);h.rotation.set(-.05,Math.sin(t*3)*.25,b*.1);la.rotation.set(-2.5,0,.45+Math.sin(t*12)*.25);le.rotation.set(-.3,0,0);ra.rotation.set(-.5,0,-.3);re.rotation.set(-1.4,0,0);ll.rotation.set(0,0,.08);rl.rotation.set(0,0,-.08);lk.rotation.x=rk.rotation.x=0}};pose('stand');return{g,h,pose,tor}}

// ---------- SCP-049 ----------
export function S049(){const g=new T.Group(),k=cloth(0x15131a,{side:T.DoubleSide,bumpScale:3}),iv=M(0xd8cbb0,{roughness:.45,bumpMap:fab,bumpScale:.6}),le=M(0x3a2415,{roughness:.5});
 const pr=[[.62,0],[.6,.05],[.5,.5],[.4,1],[.36,1.25],[.47,1.5],[.4,1.68],[.2,1.78]].map(([x,y])=>new T.Vector2(x,y));put(g,mesh(new T.LatheGeometry(pr,20),k));put(g,mesh(new T.LatheGeometry([[.62,1.12],[.56,1.4],[.42,1.68],[.18,1.8]].map(([x,y])=>new T.Vector2(x,y)),16),k));put(g,mesh(new T.TorusGeometry(.41,.035,8,24),le),0,1.02,0,Math.PI/2);put(g,box(.12,.1,.05,M(0xb08a3a,{metalness:.9,roughness:.3}),.015),0,1.02,.42);
 const h=grp(g,0,1.72,.02);put(h,box(.62,.68,.58,k,.22,5),0,.34,-.05);put(h,box(.46,.54,.3,iv,.13,4),0,.32,.18);
 const bk=grp(h,0,.24,.3,.2);let n=bk;for(let i=0;i<5;i++){const a=.15*(1-i/5.6),b=.15*(1-(i+1)/5.6);const c=mesh(new T.CylinderGeometry(b,a,.15,10),iv);put(n,c,0,0,.07,Math.PI/2);n=grp(n,0,0,.13);n.rotation.x=.14}
 const ey=[-1,1].map(s=>{put(h,mesh(new T.TorusGeometry(.085,.022,8,18),le),s*.12,.42,.335);return put(h,new T.Mesh(new T.SphereGeometry(.07,14,10),new T.MeshStandardMaterial({color:0x111111,emissive:0xffc060,emissiveIntensity:1.2,roughness:.1})),s*.12,.42,.31)});
 const A=[1,-1].map(s=>{const a=grp(g,s*.42,1.52,0);put(a,box(.27,.5,.3,k,.1,3),0,-.18,0);const e=grp(a,0,-.4,0);put(e,box(.25,.44,.28,k,.09,3),0,-.18,0);const hd=grp(e,0,-.44,0);put(hd,box(.17,.17,.12,M(0x0b0a0d,{roughness:.4}),.05),0,-.02,0);for(let i=0;i<4;i++)put(hd,box(.036,.15,.04,M(0x0b0a0d,{roughness:.4}),.015),(i-1.5)*.044,-.15,0);return[a,e,hd]});
 const hat=Hat(1.05);hat.position.set(0,.66,-.05);h.add(hat);
 const pose=(p={})=>{const L=p.l||[0,.12,.2],R=p.r||[0,.12,.2],H=p.h||[0,0,0];A[0][0].rotation.set(-L[0],0,L[1]);A[0][1].rotation.x=-L[2];A[1][0].rotation.set(-R[0],0,-R[1]);A[1][1].rotation.x=-R[2];h.rotation.set(...H);hat.visible=!!p.hat;ey.forEach(e=>e.material.emissiveIntensity=p.eye??1.2)};pose();return{g,h,pose,hand:A[0][2],handR:A[1][2]}}

// ---------- SCP-682 ----------
export function S682(){const g=new T.Group();const tx=noiseTex(256,'#4a5138',.2,3500,(c)=>{for(let i=0;i<230;i++){c.strokeStyle=`rgba(12,14,8,${.3+rnd(i)*.4})`;c.lineWidth=2;c.beginPath();c.arc(rnd(i)*256,rnd(i+.3)*256,5+rnd(i+.8)*8,0,7);c.stroke()}for(let i=0;i<7;i++){c.fillStyle='rgba(130,25,20,.55)';c.beginPath();c.ellipse(rnd(i+7)*256,rnd(i+8)*256,8+rnd(i)*20,7+rnd(i+2)*12,rnd(i)*3,0,7);c.fill()}});
 const m=M(0xffffff,{map:tx,bumpMap:tx,bumpScale:5,roughness:.6}),bn=M(0xd9cfae,{roughness:.4}),fl=M(0x5d1210,{roughness:.3});
 const body=grp(g);put(body,box(1.5,1.2,2.4,m,.3,3),0,1.05,-1.5);put(body,box(1.2,.95,1,m,.25,3),0,1.25,-.2);for(let i=0;i<5;i++)put(body,box(.9-i*.17,.7-i*.12,.8,m,.16),Math.sin(i*.7)*.25,.9-i*.1,-3-i*.65,0,i*.12);
 for(const[x,z]of[[.8,-.7],[-.8,-.7],[.8,-2.3],[-.8,-2.3]]){put(body,box(.42,1,.5,m,.13),x,.5,z);for(let i=0;i<3;i++)put(body,mesh(new T.ConeGeometry(.055,.24,6),bn),x+(i-1)*.13,.06,z+.33,1.5)}
 for(let i=0;i<9;i++)for(const k of[-1,1])put(body,mesh(new T.ConeGeometry(.1,.4+.2*Math.sin(i/8*3.14),5),bn),k*.25,1.72+(i<2?-.02:0),-.0-i*.32,-.35,0,-k*.25);
 const h=grp(g,0,1.5,.2);put(h,box(1.05,.52,.8,m,.16,3),0,.12,.25);const up=grp(h,0,.08,.5);put(up,box(.86,.34,1.1,m,.12,3),0,.02,.5);put(up,box(.62,.2,.3,m,.09),0,.16,.95);for(const k of[-1,1])put(up,mesh(new T.SphereGeometry(.05,8,6),M(0x100a08)),k*.16,.22,1.08);
 const jw=grp(h,0,-.12,.25);put(jw,box(.8,.2,1.35,m,.09,3),0,-.06,.68);put(jw,box(.6,.06,1.1,fl,.03),0,.05,.66);put(up,box(.7,.06,1,fl,.03),0,-.15,.5);
 for(const k of[-1,1])for(let i=0;i<8;i++){put(up,mesh(new T.ConeGeometry(.045,.2+.08*rnd(i),5),bn),k*.37,-.2,.08+i*.125,Math.PI);put(jw,mesh(new T.ConeGeometry(.042,.18+.08*rnd(i+4),5),bn),k*.34,.1,.32+i*.125)}for(let i=0;i<5;i++){put(up,mesh(new T.ConeGeometry(.045,.22,5),bn),(i-2)*.15,-.2,1,Math.PI);put(jw,mesh(new T.ConeGeometry(.042,.2,5),bn),(i-2)*.14,.1,1.3)}
 const em=new T.MeshStandardMaterial({color:0x000000,emissive:0xff7a10,emissiveIntensity:5});for(const k of[-1,1]){put(h,box(.3,.2,.34,m,.09),k*.36,.38,.42,0,0,-k*.25);const e=put(h,new T.Mesh(new T.SphereGeometry(.105,14,10),em),k*.4,.36,.56);e.scale.set(1,.8,.7);put(h,new T.Mesh(new T.BoxGeometry(.025,.16,.02),new T.MeshBasicMaterial({color:0})),k*.41,.36,.634)}
 const hat=Hat(.95);hat.position.set(.1,.42,.12);hat.rotation.z=-.15;h.add(hat);
 const gar=grp(body);const cs=[0xff3040,0x30ff60,0x40a0ff,0xffd030];for(let i=0;i<34;i++){const a=i*.55;const b=new T.Mesh(new T.SphereGeometry(.05,8,6),new T.MeshBasicMaterial({color:new T.Color(cs[i%4]).multiplyScalar(2)}));b.position.set(Math.cos(a)*.79,1.05+Math.sin(a)*.66,-.6-i*.055);gar.add(b)}
 return{g,h,jw,up,em,pose:(p={})=>{jw.rotation.x=(p.jaw||0)*.6;up.rotation.x=-(p.jaw||0)*.22;h.rotation.set(...(p.h||[0,0,0]));hat.visible=gar.visible=!!p.hat;em.emissiveIntensity=p.eye??5}}}

// ---------- SCP-999 ----------
export function S999(){const g=new T.Group();const geo=new T.SphereGeometry(.55,40,28),p=geo.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const a=Math.atan2(z,x);const k=y<0?1+.35*(-y/.55)*(1+.18*Math.sin(a*5)):1;p.setXYZ(i,x*k,y<-.3?-.3+(y+.3)*.2:y,z*k)}geo.computeVertexNormals();
 const m=new T.MeshPhysicalMaterial({color:0xff8a1c,emissive:0xd84a00,emissiveIntensity:.45,roughness:.12,clearcoat:1,envMapIntensity:1.3});const b=put(g,mesh(geo,m),0,.36,0);
 const c=document.createElement('canvas');c.width=c.height=256;const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;const cg=c.getContext('2d');const f=put(g,new T.Mesh(new T.PlaneGeometry(.7,.7),new T.MeshBasicMaterial({map:tx,transparent:true})),0,.42,.6);
 const face=(hp,mo)=>{drawFace(cg,256,{...F0,open:hp?.05:1,happy:1,mouth:mo,smile:1,mw:40,bh:-9,brow:0,browc:'rgba(0,0,0,0)',blush:1});tx.needsUpdate=true};face(1,.5);const hat=Hat(.7);hat.position.set(.08,.86,0);hat.rotation.z=-.2;g.add(hat);
 const sad=k=>{drawFace(cg,256,{...F0,open:k>.5?.75:1,mouth:0,smile:-1,mw:34,bh:-1,brow:-.9,browc:'#201510',py:.4});tx.needsUpdate=true};return{g,face,sad,m,sq:s=>g.scale.set(1/Math.sqrt(s),s,1/Math.sqrt(s))}}
