// Kategoriya qo‘shish: shu ro‘yxatga bitta qator yozing
const CATS=[
 {id:'yog',icon:'🫒',n:'Yog‘lar'},{id:'giyoh',icon:'🌿',n:'Giyohlar'},{id:'kapsula',icon:'💊',n:'Kapsulalar'},
 {id:'choy',icon:'🍵',n:'Choylar'},{id:'asal',icon:'🍯',n:'Asallar'}];
// price: son yoki null. old: faqat haqiqiy chegirmada. stock: true / false / null (aniqlanmagan).
// date: kattaroq son = yangiroq. sample: true — namuna, haqiqiy mahsulot kiritilganda o‘chiring.
// wiki: rasm shu Vikipediya maqolasidan internet orqali olinadi
const item=(id,n,cat,price,extra={})=>({id,n,cat,price,old:null,stock:null,img:'',desc:'',date:id,...extra});
const DEFAULTS=[
 item(1,'Zaytun yog‘i','yog',95000,{wiki:'Olive_oil'}),
 item(2,'Kunjut yog‘i','yog',85000,{wiki:'Sesame_oil'}),
 item(3,'Zig‘ir yog‘i','yog',70000,{wiki:'Linseed_oil'}),
 item(6,'Rastoropsha o‘simligi','giyoh',60000,{wiki:'Silybum_marianum'}),
 item(7,'Quritilgan giyohlar','giyoh',65000,{wiki:'Herbalism'}),
 item(8,'Giyohli choy','choy',60000,{wiki:'Herbal_tea'}),
 item(9,'Tabiiy asal','asal',100000,{wiki:'Honey'}),
 item(10,'Rastoropsha, 60 kapsula','kapsula',80000,{img:'assets/rastoropsha-60.webp',desc:'Rastoropsha o‘simligi urug‘i kapsulalari. Qadoqda 60 kapsula.'})];
let stored=null;try{stored=JSON.parse(localStorage.getItem('aa-products'))}catch{}
const P=Array.isArray(stored)?stored:DEFAULTS;
// TikTok va Facebook manzilini url ichiga yozing
const SOCIAL=[
 {n:'Telegram',h:'@abdussalam_ashshab',url:'https://t.me/abdussalam_ashshab',i:'M21 4 3 11l5 2 2 6 3-4 5 4zM8 13l9-6-7 8'},
 {n:'Instagram',h:'abdussalam_ashshab',url:'https://instagram.com/abdussalam_ashshab',i:'M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4zm5 5a4 4 0 1 0 .1 0zm5-2v1'},
 {n:'TikTok',h:'Abdussalom A’shab',url:'',i:'M14 3v12a4 4 0 1 1-4-4m4-8c1 3 3 5 6 5'},
 {n:'YouTube',h:'@AbdussalamAshshab',url:'https://youtube.com/@AbdussalamAshshab',i:'M3 7q9-3 18 0v10q-9 3-18 0zM10 9l5 3-5 3z'},
 {n:'Facebook',h:'Abdussalom A’shab',url:'',i:'M15 3h-2a4 4 0 0 0-4 4v14M6 12h8'}];
