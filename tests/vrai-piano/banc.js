const fs=require('fs'),path='/home/claude/APPLI-PIANO/appli/';const FS=48000,N=16384;
let g=11;const al=()=>(g=(g*16807)%2147483647)/2147483647;exports.graine=x=>{g=x};exports.al=al;
const cache={};const pcm=(p,k)=>cache[p+k]??=(()=>{const b=fs.readFileSync(`/tmp/vp/pcm/${p}${k}.f32`);const f=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+(b.length>>2)*4));let m=0;for(const x of f)m=Math.max(m,Math.abs(x));return{f,m}})();
const biq=(x,b0,b1,b2,a1,a2)=>{let p=0,q=0,r=0,s=0;for(let i=0;i<x.length;i++){const v=x[i],y=b0*v+b1*p+b2*q-a1*r-a2*s;q=p;p=v;s=r;r=y;x[i]=y}};
const hp=(x,f,Q=.7)=>{const w=2*Math.PI*f/FS,c=Math.cos(w),a=Math.sin(w)/(2*Q),A=1+a;biq(x,(1+c)/2/A,-(1+c)/A,(1+c)/2/A,-2*c/A,(1-a)/A)};
const lp=(x,f,Q=.7)=>{const w=2*Math.PI*f/FS,c=Math.cos(w),a=Math.sin(w)/(2*Q),A=1+a;biq(x,(1-c)/2/A,(1-c)/A,(1-c)/2/A,-2*c/A,(1-a)/A)};
const pk=(x,f,dB,Q=2)=>{const w=2*Math.PI*f/FS,c=Math.cos(w),K=10**(dB/40),a=Math.sin(w)/(2*Q),A=1+a/K;biq(x,(1+a*K)/A,-2*c/A,(1-a*K)/A,-2*c/A,(1-a/K)/A)};
// midis joués ensemble ; o : piano, desac (demi-tons), tel (0 aucun, 1 bon, 2 mauvais), bruit, dur : secondes, avant : accord qui résonne encore
exports.son=(midis,o={})=>{const L=Math.round((o.dur||2)*FS),x=new Float32Array(L);const ajoute=(l,de,v0)=>{for(const m of l){const{f,m:mx}=pcm(o.piano||'A',m),v=v0*(.55+al()*.45)/mx*(m<55&&o.faibleBas?.6:1),d=Math.round((de+al()*.03)*FS),r=2**((o.desac||0)/12);for(let i=Math.max(0,-d);i+d<L;i++){const t=i*r,k=t|0;if(k+1>=f.length)break;x[i+d]+=v*(f[k]+(f[k+1]-f[k])*(t-k))}}};
 ajoute(midis,.02,.25);if(o.avant)ajoute(o.avant,-1.2,.25*(o.reste??.35));
 if(o.tel){hp(x,o.tel>1?320:150);if(o.tel>1){hp(x,220);pk(x,1100,5);pk(x,2600,7,1.5);lp(x,7500)}else pk(x,2200,3)}
 let m=0;for(const v of x)m=Math.max(m,Math.abs(v));const G=(o.crete||.4)/m,b=(o.bruit??.003);for(let i=0;i<L;i++){let v=x[i]*G+(al()-.5)*2*b;if(o.sature)v=Math.tanh(v*2.2)/2.2;x[i]=v}return x};
const RE=new Float64Array(N),IM=new Float64Array(N);const W=Float64Array.from({length:N},(_,i)=>.42-.5*Math.cos(2*Math.PI*i/N)+.08*Math.cos(4*Math.PI*i/N));
exports.spectre=(x,fin)=>{RE.fill(0);IM.fill(0);for(let i=0;i<N;i++){const k=fin-N+i;RE[i]=k>=0&&k<x.length?x[k]*W[i]:0}
 for(let i=1,j=0;i<N;i++){let b=N>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=RE[i];RE[i]=RE[j];RE[j]=t}}
 for(let l=2;l<=N;l<<=1){const a=-2*Math.PI/l,wr=Math.cos(a),wi=Math.sin(a);for(let i=0;i<N;i+=l){let cr=1,ci=0;for(let k=0;k<l/2;k++){const p=i+k,q=p+l/2,ur=RE[q]*cr-IM[q]*ci,ui=RE[q]*ci+IM[q]*cr;RE[q]=RE[p]-ur;IM[q]=IM[p]-ui;RE[p]+=ur;IM[p]+=ui;const t=cr*wr-ci*wi;ci=cr*wi+ci*wr;cr=t}}}
 const d=new Float32Array(N/2);for(let i=0;i<N/2;i++)d[i]=20*Math.log10(Math.hypot(RE[i],IM[i])/N+1e-12);return d};
exports.images=(x,de=.1,pas=.09)=>{const r=[];for(let t=de;t*FS<x.length;t+=pas)r.push(exports.spectre(x,Math.round(t*FS)));return r};exports.FS=FS;
exports.COND=[{nom:'proche',tel:1},{nom:'téléphone',tel:2},{nom:'désaccordé -25',tel:1,desac:-.25},{nom:'désaccordé +35',tel:2,desac:.35},{nom:'bruit',tel:2,bruit:.02},{nom:'sature',tel:1,sature:1,crete:.9},{nom:'accord avant',tel:2,avant:1}];
