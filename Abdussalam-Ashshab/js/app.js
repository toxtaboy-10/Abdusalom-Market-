const $=s=>document.querySelector(s), app=$('#app');
const load=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}};
const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
let cart=load('aa-cart')||{}, wish=load('aa-wish')||[], q='';
const TOP=Math.max(0,...P.map(p=>p.price||0));
let F={cat:'',max:TOP,stock:false,sort:'pop'};
for(const id in cart)if(!P.some(p=>p.id==id))delete cart[id];
wish=wish.filter(i=>P.some(p=>p.id===i));
const money=n=>n==null?'Narxi so‘raladi':n.toLocaleString('ru-RU')+' so‘m';
const cname=id=>CATS.find(c=>c.id===id).n;
const avail=p=>p.stock===true?'Mavjud':p.stock===false?'Tugagan':'Mavjudligini so‘rang';
const icon=p=>CATS.find(c=>c.id===p.cat).icon;
const pic=p=>p.img?`<img src="${p.img}" alt="${p.n}" loading="lazy">`:`<span class="noimg" data-wiki="${p.wiki||''}" data-alt="${p.n}">${icon(p)}</span>`;
const wikiCache={};
function photos(){document.querySelectorAll('[data-wiki]:not([data-wiki=""])').forEach(async el=>{const w=el.dataset.wiki;
 try{wikiCache[w]??=fetch('https://en.wikipedia.org/api/rest_v1/page/summary/'+w).then(r=>r.ok?r.json():Promise.reject());
  const u=(await wikiCache[w]).thumbnail.source,i=new Image();i.src=u;i.alt=el.dataset.alt;i.onload=()=>el.replaceWith(i)}catch{delete wikiCache[w]}})}
const social=()=>SOCIAL.map(x=>{const c=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${x.i}"/></svg><span>${x.n}<small>${x.h}</small></span>`;return x.url?`<a class="soc" href="${x.url}" target="_blank" rel="noopener">${c}</a>`:`<span class="soc off">${c}</span>`}).join('');
const toast=m=>{const t=$('#toast');t.textContent=m;t.className='on';clearTimeout(t.x);t.x=setTimeout(()=>t.className='',1800)};

const card=p=>`<article class="card">
 ${p.old>p.price?`<span class="tag">-${Math.round((1-p.price/p.old)*100)}%</span>`:''}<button class="heart" data-wish="${p.id}" aria-pressed="${wish.includes(p.id)}" aria-label="Sevimlilarga">${wish.includes(p.id)?'♥':'♡'}</button>
 <a class="pic" href="#/product/${p.id}">${pic(p)}</a>
 <small>${cname(p.cat)}</small><a href="#/product/${p.id}">${p.n}</a>
 <strong>${money(p.price)}</strong>${p.old>p.price&&p.price?`<s>${money(p.old)}</s>`:''}<small>${avail(p)}</small>
 <button class="btn" data-add="${p.id}" ${p.stock===false?'disabled':''}>${p.stock===false?'Tugagan':'Savatga qo‘shish'}</button></article>`;
const grid=a=>a.length?`<div class="grid">${a.map(card).join('')}</div>`:'<p class="empty">Mahsulot topilmadi. <a href="#/catalog">Katalogga o‘tish</a></p>';
const row=a=>a.map(x=>`<div><b>${x[0]}</b><p>${x[1]}<small>${x[2]}</small></p></div>`).join('');

function home(){return `
<section class="hero">
 <div class="txt"><h1 id="ht">${S[0][0]}</h1>
 <p id="hs">${S[0][1]}</p>
 <div><a class="btn" href="#/catalog" data-all>Mahsulotlarni ko‘rish</a><a class="btn alt" href="#/catalog" data-all>Katalogga o‘tish</a></div>
 <div class="dots"><button data-slide="-1" aria-label="Oldingi">‹</button><i class="on"></i><i></i><i></i><button data-slide="1" aria-label="Keyingi">›</button></div></div>
 <img src="assets/rastoropsha-60.webp" alt="Rastoropsha, 60 kapsula qadog‘i">
 <aside class="perks">${row([['🌿','Besh yo‘nalish','Yog‘dan asalgacha'],['🛒','Qulay savat','Tanlovingiz saqlanadi'],['💬','Savolingiz bormi?','Telegramda yozing']])}</aside>
</section>
<div class="cats">${CATS.map(c=>`<button data-cat="${c.id}"><b>${c.icon}</b>${c.n}</button>`).join('')}</div>
<div class="shop">
 <aside class="side"><h3>▦ Kategoriyalar</h3>${CATS.map(c=>`<button data-cat="${c.id}"><span>${c.icon} ${c.n}</span>›</button>`).join('')}</aside>
 <section><h2>Mashhur mahsulotlar</h2>${grid([10,1,9,8,6].map(i=>P.find(p=>p.id===i)).filter(Boolean))}</section>
 <aside class="promos">${[['yog','Tabiiy yog‘lar','Zaytun, kunjut, zig‘ir'],['giyoh','Giyohlar olami','O‘simlik mahsulotlari'],['asal','Asal mahsulotlari','Asallar bo‘limi']].map(x=>`<div class="promo"><h3>${x[1]}</h3><p>${x[2]}</p><button data-cat="${x[0]}">Ko‘rish</button></div>`).join('')}</aside>
</div>
<h2>Yangi mahsulotlar</h2>${grid([...P].sort((a,b)=>b.date-a.date).slice(0,5))}`}

function results(){
 const a=P.filter(p=>(F.cat===''||p.cat===F.cat)&&(F.max>=TOP||p.price!=null&&p.price<=F.max)&&(!F.stock||p.stock===true)&&p.n.toLowerCase().includes(q));
 const s={pop:(a,b)=>0,new:(a,b)=>b.date-a.date,up:(a,b)=>(a.price??Infinity)-(b.price??Infinity),down:(a,b)=>(b.price??-1)-(a.price??-1)};
 $('#res').innerHTML=grid(a.sort(s[F.sort]));photos();
}
const sel=(k,o)=>`<select data-f="${k}" aria-label="${k}">${o.map(([v,t])=>`<option value="${v}" ${F[k]==v?'selected':''}>${t}</option>`).join('')}</select>`;
const catalog=()=>`<h2>Katalog</h2><div class="filters">
${sel('cat',[['','Barcha kategoriyalar'],...CATS.map(c=>[c.id,c.n])])}
${sel('sort',[['pop','Tavsiya etilgan'],['new','Eng yangi'],['up','Arzonroq'],['down','Qimmatroq']])}
${TOP?`<label>Narx: <output>${money(+F.max)}</output><input type="range" data-f="max" min="0" max="${TOP}" step="1000" value="${F.max}"></label>`:''}
<label><input type="checkbox" data-f="stock" ${F.stock?'checked':''}> Mavjud</label></div><div id="res"></div>`;

function cartView(){
 const ids=Object.keys(cart);if(!ids.length)return '<h2>Savat</h2><p class="empty">Savat bo‘sh. <a href="#/catalog">Mahsulot tanlash</a></p>';
 let sum=0,ask=false;
 return '<h2>Savat</h2>'+ids.map(id=>{const p=P.find(x=>x.id==id),n=cart[id];sum+=(p.price||0)*n;ask=ask||p.price==null;return `<div class="line">${pic(p)}<p>${p.n}<small>${money(p.price)}</small></p><span><button data-qty="${id}:-1" aria-label="Kamaytirish">−</button> ${n} <button data-qty="${id}:1" aria-label="Ko‘paytirish">+</button></span><button data-qty="${id}:${-n}" aria-label="O‘chirish">✕</button></div>`}).join('')+`<h3>Oraliq jami: ${money(sum)}</h3><h3>Jami: ${money(sum)}</h3>${ask?'<p>Narxi kiritilmagan mahsulotlar jamiga qo‘shilmagan.</p>':''}<button class="btn" data-pay>Buyurtma berish</button>`;
}
const clean=t=>t.trim().replace(/[<>]/g,'').replace(/"/g,'”');
const opts=()=>P.map(p=>`<option value="${p.id}">${p.n}, ${money(p.price)}</option>`).join('');
const admin=()=>sessionStorage.getItem('aa-adm')?`<h2>Admin panel (demo)</h2><div class="adm">
<form id="fadd"><h3>Mahsulot qo‘shish</h3><input name="n" required placeholder="Mahsulot nomi" aria-label="Nomi"><select name="cat" aria-label="Kategoriya">${CATS.map(c=>`<option value="${c.id}">${c.n}</option>`).join('')}</select><input name="price" type="number" min="1000" step="1000" required placeholder="Narxi (so‘m)" aria-label="Narxi"><textarea name="desc" rows="3" placeholder="Tavsif" aria-label="Tavsif"></textarea><label>Rasm<input name="file" type="file" accept="image/*"></label><button class="btn">Qo‘shish</button></form>
<form id="fsale"><h3>Chegirma berish</h3><select name="pid" aria-label="Mahsulot">${opts()}</select><input name="pct" type="number" min="0" max="90" required placeholder="Chegirma, % (0 = bekor qilish)" aria-label="Chegirma foizi"><button class="btn">Saqlash</button></form></div>
<h3>Mahsulotlar (${P.length})</h3>${P.map(p=>`<div class="line">${pic(p)}<p>${p.n}<small>${cname(p.cat)}, ${money(p.price)}${p.old>p.price?` (avval ${money(p.old)})`:''}</small></p><button data-del="${p.id}" aria-label="O‘chirish">✕</button></div>`).join('')}
<p><button class="btn" data-exit>Admindan chiqish</button></p>`:home();
function commit(list){try{localStorage.setItem('aa-products',JSON.stringify(list));location.reload()}catch{toast('Saqlanmadi: xotira to‘lgan. Kichikroq rasm tanlang')}}
const shrink=f=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>{const k=Math.min(1,600/Math.max(i.width,i.height)),c=document.createElement('canvas');c.width=i.width*k;c.height=i.height*k;c.getContext('2d').drawImage(i,0,0,c.width,c.height);URL.revokeObjectURL(i.src);ok(c.toDataURL('image/webp',.85))};i.onerror=no;i.src=URL.createObjectURL(f)});
document.addEventListener('submit',async e=>{const f=e.target;if(f.id!=='fadd'&&f.id!=='fsale')return;e.preventDefault();const d=new FormData(f);
 if(f.id==='fadd'){const n=clean(d.get('n')),file=d.get('file');if(!n)return toast('Mahsulot nomini yozing');let img='';
  if(file.size)try{img=await shrink(file)}catch{return toast('Rasm ochilmadi. JPG yoki PNG tanlang')}
  const id=Date.now();commit([...P,{id,n,cat:d.get('cat'),price:+d.get('price'),old:null,stock:null,img,desc:clean(d.get('desc')),date:id}])}
 else{const pct=+d.get('pct');commit(P.map(p=>{if(p.id!=d.get('pid'))return p;const base=p.old||p.price;return{...p,old:pct?base:null,price:pct?Math.round(base*(100-pct)/100):base}}))}});
document.querySelector('.head .logo').addEventListener('dblclick',e=>{e.preventDefault();sessionStorage.setItem('aa-adm','1');location.hash==='#/admin'?render():location.hash='#/admin'});
const text=(h,t)=>`<section class="page"><h2>${h}</h2><p>${t}</p></section>`;
function render(){
 const [,r='',id]=location.hash.split('/'),p=P.find(x=>x.id==id);
 const views={'':home,catalog,cart:cartView,
  wishlist:()=>'<h2>Sevimlilar</h2>'+grid(P.filter(x=>wish.includes(x.id))),
  sale:()=>'<h2>Aksiya</h2>'+grid(P.filter(x=>x.price&&x.old>x.price)),
  new:()=>'<h2>Yangiliklar</h2>'+grid([...P].sort((a,b)=>b.date-a.date)),
  product:()=>p?`<div class="product"><div class="pic">${pic(p)}</div><div><small>${cname(p.cat)}</small><h2>${p.n}</h2><h3>${money(p.price)}</h3><p>${avail(p)}</p><p>${p.desc||'Mahsulot haqidagi ma’lumot hali kiritilmagan.'}</p>${p.wiki&&!p.img?`<p><a href="https://en.wikipedia.org/wiki/${p.wiki}" target="_blank" rel="noopener"><small>Rasm manbasi: Wikipedia</small></a></p>`:''}<div class="qty"><button data-step="-1" aria-label="Kamaytirish">−</button><output id="qn">1</output><button data-step="1" aria-label="Ko‘paytirish">+</button></div><button class="btn" data-add="${p.id}" data-q ${p.stock===false?'disabled':''}>Savatga qo‘shish</button></div></div><h2>O‘xshash mahsulotlar</h2>${grid(P.filter(x=>x.cat===p.cat&&x!==p).slice(0,5))}`:grid([]),
  about:()=>text('Biz haqimizda','Abdussalam Ashshab: yog‘lar, giyohlar, kapsulalar, choylar va asallar do‘koni.'),
  contact:()=>`<section class="page"><h2>Bog‘lanish</h2><p>Abdussalam Ashshab. Savol va buyurtmalar uchun Telegramga yozing.</p><p><a class="btn" href="${SOCIAL[0].url}" target="_blank" rel="noopener">Telegramda yozish</a></p><h3>Ijtimoiy tarmoqlar</h3><div class="socs">${social()}</div><p>Telefon, manzil va email: hali kiritilmagan.</p></section>`,
  admin,
  profile:()=>text('Profil','Kirish va ro‘yxatdan o‘tish backend ulanganda ishlaydi.')};
 app.innerHTML=(views[r]||home)();if(r==='catalog')results();badges();photos();
 document.querySelectorAll('[data-cat]').forEach(b=>b.classList.toggle('active',r==='catalog'&&b.dataset.cat===F.cat));
}
function badges(){$('#cc').textContent=Object.values(cart).reduce((a,b)=>a+b,0);$('#wc').textContent=wish.length}
const redraw=()=>{const y=scrollY;render();scrollTo(0,y)};

// hero slayder
const S=[['Tabiat ne’matlari — siz uchun','Tabiiy mahsulotlarning keng tanlovi. Yog‘lar, giyohlar, kapsulalar, choylar va asallar.'],['Tabiiy yog‘lar','Zaytun, kunjut, zig‘ir va boshqa yog‘lar.'],['Giyohlar olami','O‘simlik mahsulotlari va choylar bir joyda.']];let si=0;
document.addEventListener('click',e=>{
 const el=e.target.closest('button,a');if(!e.target.closest('details'))document.querySelector('nav details').open=false;
 if(!el)return;const d=el.dataset;
 if(el.matches('nav a,#drop button'))$('#nav').classList.remove('open'),$('nav details').open=false;
 if('menu'in d)$('#nav').classList.toggle('open');
 if(d.add){cart[d.add]=(cart[d.add]||0)+('q'in d?+$('#qn').textContent:1);save('aa-cart',cart);badges();toast('Savatga qo‘shildi')}
 if(d.wish){const i=+d.wish;wish=wish.includes(i)?wish.filter(x=>x!==i):[...wish,i];save('aa-wish',wish);redraw()}
 if(d.qty){const [i,n]=d.qty.split(':');cart[i]+=+n;if(cart[i]<1)delete cart[i];save('aa-cart',cart);redraw()}
 if('pay'in d)toast('Onlayn to‘lov ulanmagan. Telegram: @abdussalam_ashshab');
 if(d.step)$('#qn').textContent=Math.max(1,+$('#qn').textContent+ +d.step);
 if('all'in d)F.cat='';
 if(d.del&&confirm('Mahsulot o‘chirilsinmi?'))commit(P.filter(p=>p.id!=d.del));
 if('exit'in d){sessionStorage.removeItem('aa-adm');location.hash='#/'}
 if(d.cat){F.cat=d.cat;location.hash==='#/catalog'?render():location.hash='#/catalog'}
 if(d.slide){si=(si+ +d.slide+S.length)%S.length;$('#ht').textContent=S[si][0];$('#hs').textContent=S[si][1];document.querySelectorAll('.dots i').forEach((x,i)=>x.className=i===si?'on':'')}
});
document.addEventListener('input',e=>{const t=e.target,k=t.dataset.f;if(!k)return;F[k]=t.type==='checkbox'?t.checked:t.value;if(k==='cat')document.querySelectorAll('[data-cat]').forEach(b=>b.classList.toggle('active',b.dataset.cat===t.value));if(k==='max')t.parentNode.querySelector('output').textContent=money(+t.value);results()});
$('#search').oninput=e=>{q=e.target.value.trim().toLowerCase();if(location.hash!=='#/catalog'){F.cat='';location.hash='#/catalog'}else results()};
$('#news').onsubmit=e=>{e.preventDefault();e.target.reset();toast('Email tekshirildi. Obuna backend ulanganda saqlanadi')};
$('#drop').innerHTML=CATS.map(c=>`<button data-cat="${c.id}">${c.n}</button>`).join('');
$('#fsoc').innerHTML=social();

// mavzu: light / dark / system
const M={light:'☀',dark:'☾',system:'◐'},mq=matchMedia('(prefers-color-scheme:dark)');let th=localStorage.getItem('aa-theme')||'system';
function theme(){document.documentElement.dataset.theme=th==='system'?(mq.matches?'dark':'light'):th;const b=$('#theme');b.textContent=M[th];b.title=b.ariaLabel='Mavzu: '+th}
$('#theme').onclick=()=>{th={light:'dark',dark:'system',system:'light'}[th];localStorage.setItem('aa-theme',th);theme()};
mq.onchange=theme;theme();
addEventListener('hashchange',()=>{render();scrollTo(0,0)});render();
