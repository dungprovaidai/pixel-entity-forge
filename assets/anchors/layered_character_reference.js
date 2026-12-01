/* Original CPU-only 32x32 character compositor. No upstream art or code. */
(function(root){
'use strict';
const W=32,H=32,INK='#191722';
const palettes={
 moss:['#435139','#65774c','#94a364'], crimson:['#632e3e','#aa494b','#e97d61'],
 steel:['#384052','#66758a','#a5b8c4'], violet:['#44345b','#72558d','#b18cce'],
 sand:['#704c3d','#a77a50','#d6aa70'], teal:['#28494f','#428480','#83b9a2']
};
const skins={warm:['#a66550','#e4a275','#ffd099'],fair:['#b57d72','#f3bc99','#ffe0b7'],deep:['#644039','#9f6950','#d79869']};
const hairs={brown:['#30232c','#513640','#87584b'],black:['#252431','#42404b','#696777'],gold:['#754b36','#be8547','#efc079'],silver:['#4e5268','#a0a5b4','#e1e2d8']};
const presets={
 scavenger:{hair:'swept',hairColor:'brown',skin:'warm',outfit:'coat',color:'moss',accessory:'scarf',gear:'lantern'},
 knight:{hair:'helmet',hairColor:'black',skin:'fair',outfit:'armor',color:'steel',accessory:'belt',gear:'sword'},
 mage:{hair:'hood',hairColor:'silver',skin:'fair',outfit:'robe',color:'violet',accessory:'scarf',gear:'staff'},
 ranger:{hair:'short',hairColor:'gold',skin:'deep',outfit:'coat',color:'teal',accessory:'belt',gear:'bow'},
 merchant:{hair:'swept',hairColor:'gold',skin:'warm',outfit:'coat',color:'sand',accessory:'belt',gear:'bag'}
};
const actions={idle:{frames:4,fps:4},walk:{frames:8,fps:10},attack:{frames:8,fps:12}};
const directions=['south','west','east','north'];
function surface(){return Array(W*H).fill(null)}
function put(a,x,y,c){if(x>=0&&x<W&&y>=0&&y<H)a[y*W+x]=c}
function rect(a,x,y,w,h,c){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)put(a,i,j,c)}
function poly(a,p,c){const xs=p.map(q=>q[0]),ys=p.map(q=>q[1]);for(let y=Math.min(...ys);y<=Math.max(...ys);y++)for(let x=Math.min(...xs);x<=Math.max(...xs);x++){let inside=false;for(let i=0,j=p.length-1;i<p.length;j=i++){let [xi,yi]=p[i],[xj,yj]=p[j];if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)inside=!inside;}if(inside)put(a,x,y,c)}for(let i=0;i<p.length;i++)line(a,...p[i],...p[(i+1)%p.length],c);}
function line(a,x,y,xx,yy,c){let dx=Math.abs(xx-x),sx=x<xx?1:-1,dy=-Math.abs(yy-y),sy=y<yy?1:-1,e=dx+dy;for(;;){put(a,x,y,c);if(x===xx&&y===yy)break;const e2=2*e;if(e2>=dy){e+=dy;x+=sx}if(e2<=dx){e+=dx;y+=sy}}}
function outline(a){let b=surface();for(let y=0;y<H;y++)for(let x=0;x<W;x++){if(a[y*W+x]){for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)put(b,x+dx,y+dy,INK)}}return a.map((c,i)=>c||b[i])}
function flip(a){let b=surface();for(let y=0;y<H;y++)for(let x=0;x<W;x++)b[y*W+31-x]=a[y*W+x];return b}
function compose(config={},action='idle',dir='south',frame=0){
 const c={...presets.scavenger,...config};if(!actions[action]||!directions.includes(dir)||!palettes[c.color]||!skins[c.skin]||!hairs[c.hairColor])throw Error('Invalid config');
 if(dir==='west')return flip(compose(c,action,'east',frame));
 const f=((frame%actions[action].frames)+actions[action].frames)%actions[action].frames;
 const side=dir==='east',back=dir==='north';const a=surface(),[D,M,L]=palettes[c.color],[sd,sm,sl]=skins[c.skin],[hd,hm,hl]=hairs[c.hairColor];
 const boots='#372b37',pants='#4d4a5b',leather='#785341',leatherL='#b38055',gold='#e2b665';
 const step=action==='walk'?[0,1,2,1,0,-1,-2,-1][f]:0;
 const lift=action==='walk'?[0,0,-1,-1,0,0,-1,-1][f]:action==='idle'?[0,0,-1,0][f]:[0,0,-1,-1,0,0,0,0][f];
 const swing=action==='attack'?[-1,-2,-2,0,3,4,2,0][f]:0;
 const yy=y=>y+lift;const R=(x,y,w,h,k)=>rect(a,x,yy(y),w,h,k);const P=(pts,k)=>poly(a,pts.map(([x,y])=>[x,yy(y)]),k);const Lg=(x,y,xx,yyy,k)=>line(a,x,yy(y),xx,yy(yyy),k);
 // Layer 1: cape and legs. Legs articulate independently, not a translated still.
 if(c.outfit==='robe'||c.outfit==='coat')P([[10,13],[20,13],[23,23],[20,24],[16,23],[11,24],[9,22]],D);
 const lx=side?12:11,rx=side?16:17;
 const leftY=25+(action==='walk'?Math.max(0,-step):0),rightY=25+(action==='walk'?Math.max(0,step):0);
 const leftX=lx+(side?step:0),rightX=rx-(side?step:0);
 rect(a,leftX,21,5,leftY-20,pants);rect(a,rightX,21,5,rightY-20,pants);
 rect(a,leftX-1,leftY,6,3,boots);rect(a,rightX,rightY,6,3,boots);
 rect(a,leftX,leftY,4,1,leather);rect(a,rightX+1,rightY,4,1,leather);
 // Layer 2: torso and far arm.
 const armDy=action==='walk'?Math.sign(step):0;
 R(side?10:8,15+armDy,4,5,M);R(side?10:8,19+armDy,3,2,boots);
 P([[11,13],[20,13],[22,16],[21,21],[11,21],[10,17]],M);
 P([[11,14],[16,14],[15,17],[11,18]],L);
 R(11,20,10,2,D);
 if(c.outfit==='armor'){
 P([[11,14],[20,14],[21,17],[19,19],[13,19],[11,17]],L);R(13,16,6,2,M);R(14,19,4,1,D);R(8,15,4,3,L);R(21,15,3,3,L);
 }else if(c.outfit==='robe'){
 P([[12,17],[19,17],[22,24],[10,24]],M);Lg(12,17,11,23,L);Lg(18,18,20,23,D);R(15,18,2,5,D);
 }else{
 Lg(19,14,14,19,leather);Lg(19,15,15,19,leatherL);R(14,20,6,1,leather);
 }
 if(back){P([[10,14],[21,14],[23,22],[19,24],[12,23],[9,21]],D);P([[12,14],[19,14],[20,21],[14,22],[11,20]],M);Lg(13,15,12,20,L);}
 if(c.accessory==='belt'){R(12,20,9,2,leather);R(16,20,2,1,gold)}
 // Layer 3: head and hair (four silhouettes).
 const headX=side?1:0;const HR=(x,y,w,h,k)=>R(x+headX,y,w,h,k),HP=(pts,k)=>P(pts.map(([x,y])=>[x+headX,y]),k);
 HP([[10,5],[12,3],[18,3],[21,5],[22,9],[21,12],[19,14],[13,14],[10,11],[9,8]],hm);
 if(!back){HP([[12,7],[19,7],[21,9],[21,11],[19,13],[13,13],[11,11],[11,9]],sm);HR(12,10,1,2,sd);HR(14,12,5,1,sl);if(side){HR(19,9,1,2,INK);HR(20,11,1,1,sl);}else{HR(14,9,1,2,INK);HR(19,9,1,2,INK);}}
 if(c.hair==='helmet'){
 HP([[10,5],[12,3],[18,3],[21,5],[22,9],[20,10],[20,8],[12,8],[12,11],[9,10]],M);HR(13,4,5,2,L);HR(10,7,11,1,D);HR(15,7,2,2,L);if(back)HR(12,8,8,4,M);
 }else if(c.hair==='hood'){
 HP([[10,5],[13,2],[18,3],[22,7],[22,12],[20,14],[20,8],[17,6],[13,8],[12,13],[10,12]],D);HP([[11,5],[14,3],[18,4],[21,7],[19,7],[16,5],[13,7],[11,10]],M);HR(13,4,3,1,L);if(back)HP([[11,7],[20,7],[21,12],[18,14],[12,13]],M);
 }else if(c.hair==='short'){
 HP([[10,5],[13,3],[19,3],[22,6],[21,8],[17,7],[14,8],[12,9],[10,9]],hm);HR(12,4,6,1,hl);if(back)HR(11,8,10,4,hm);
 }else{
 HP([[10,5],[13,3],[19,4],[21,6],[21,8],[18,7],[16,10],[15,7],[12,9],[10,9]],hm);HP([[11,5],[13,4],[17,4],[15,5],[12,7],[11,7]],hl);if(back){HR(11,8,10,4,hm);HR(12,9,1,3,hd);HR(19,8,2,3,hd);}
 }
 if(side&&!back){HR(20,10,1,1,INK);HR(21,11,1,1,sl);}
 if(c.accessory==='scarf'){
 const S='#b84b48',SL='#e67b61';if(back){P([[11,13],[21,13],[20,15],[16,16],[12,15]],'#75343c');R(12,13,8,2,S);}else{P([[11,13],[15,14],[19,14],[21,12],[21,15],[18,17],[13,16],[11,15]],'#75343c');P([[11,13],[15,14],[19,14],[21,13],[20,15],[17,16],[13,15]],S);Lg(13,14,17,15,SL);}}
 // Layer 4: near arm, with independent walk/attack poses.
 const ax=side?19:21,ay=17-armDy;const handX=action==='attack'?Math.max(17,Math.min(25,ax+swing)):ax+(c.gear==='staff'||c.gear==='bow'?3:1),handY=action==='attack'?[19,18,15,13,16,18,20,20][f]:ay+3;
 Lg(ax,15,handX,handY,M);R(ax-1,15,3,3,D);Lg(ax,16,handX,handY,M);R(handX-1,handY-1,3,3,boots);
 // Layer 5: equipment. Separate definitions, synchronized with the animated hand.
 const gx=handX,gy=handY;
 if(c.gear==='lantern'){
 R(gx,gy+1,2,2,INK);R(gx-1,gy+3,4,4,INK);R(gx,gy+4,2,2,gold);R(gx,gy+4,1,1,'#fff0ac');
 if(!side&&!back){R(7,20,5,5,INK);R(8,21,3,3,leather);R(8,21,3,1,leatherL);R(9,22,1,1,gold);}
 }else if(c.gear==='sword'){
 let tip=action==='attack'?[[19,8],[16,6],[20,3],[28,6],[29,12],[29,23],[23,28],[25,26]][f]:[Math.min(29,gx+3),Math.min(28,gy+8)];
 Lg(gx,gy,tip[0],tip[1],INK);Lg(gx+1,gy,tip[0]+(tip[0]<29?1:0),tip[1],'#a9b9c7');Lg(gx-2,gy+1,gx+2,gy-1,gold);
 }else if(c.gear==='staff'){
 Lg(gx,Math.min(28,gy+7),gx,gy-8,leatherL);Lg(gx-1,Math.min(28,gy+7),gx-1,gy-7,INK);R(gx-1,gy-9,3,3,INK);R(gx,gy-10,1,4,'#bce8e6');R(gx-1,gy-8,3,1,'#69b6ba');
 }else if(c.gear==='bow'){
 Lg(gx,gy-6,gx+3,gy-3,leatherL);Lg(gx+3,gy-3,gx+3,gy+3,leatherL);Lg(gx+3,gy+3,gx,gy+6,leatherL);Lg(gx,gy-6,gx,gy+6,'#e0c59d');
 }else if(c.gear==='bag'){R(gx-1,gy+2,4,4,leather);R(gx-1,gy+2,4,1,leatherL);R(gx,gy+3,1,1,gold);}
 return outline(a);
}
function rgba(pixels){const buf=new Uint8ClampedArray(W*H*4);pixels.forEach((c,i)=>{if(c){let v=parseInt(c.slice(1),16);buf.set([(v>>16)&255,(v>>8)&255,v&255,255],i*4)}});return buf;}
const api={W,H,INK,palettes,skins,hairs,presets,actions,directions,compose,rgba};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.PixelFactory=api;
})(typeof globalThis!=='undefined'?globalThis:this);
