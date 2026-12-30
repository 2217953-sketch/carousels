// node generator.js : рендер слайдів (шрифти Lora, EB Garamond у /tmp/f, фото з photos/lib репозиторію carousels)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const L=process.env.LIB||'/home/user/carousels/photos/lib/';
const b64=(f,m)=>`data:${m};base64,`+fs.readFileSync(f).toString('base64');
// w: ширина фото, x/y: зсув фото; mode top = текст на стіні вгорі, card = картка внизу
const S=[
 {n:'01',p:34,w:1080,x:0,y:-150,t:'Я собі казала: годі навчатися',o:'і ось мій план на 2027 рік',go:1},
 {n:'02',p:209,w:1080,x:0,y:-20,t:'П’ять навчань на один рік',b:'Ось так у мене виглядає «годі».',go:1},
 {n:'03',p:30,w:1080,x:0,y:-50,k:'1',t:'Особистий бренд',b:'Вчуся розповідати про себе і свою справу.<br><br>А щоб було про що розповідати, є друге.',go:1},
 {n:'04',p:61,w:2040,x:-440,y:0,nh:1,k:'2',t:'Розвиток особистості',b:'Бо бренд починається з людини. А людина теж росте, якщо їй дати трохи часу.',card:1,go:1},
 {n:'05',p:110,w:1080,x:0,y:-140,k:'3',t:'Нейропсихологія',b:'Хочу краще розуміти, що відбувається в мозку, коли ми живемо, любимо і втрачаємо.',go:1},
 {n:'06',p:40,w:1080,x:0,y:-210,k:'4 і 5',t:'Англійська і французька',b:'Вони залишаються зі мною.<br>Схоже, у нас це серйозно 😄',go:1},
 {n:'07',p:213,w:1080,x:0,y:-60,t:'Тож «годі навчатися» переноситься на 2028-й',b:'Цього року я багатьох запрошуватиму вчитися. І хочу, щоб ви знали: я й сама за партою.',card:1,go:1},
 {n:'08',p:214,w:1080,x:0,y:-10,t:'А чого хочете навчитися ви?',b:'Напишіть у коментарях.<br>Раптом я ще щось пропустила.'},
 {n:'doslidzhennia',p:128,w:1080,x:0,y:-50,t:'Як травматичні події змінюють людину?<br>І як ми відчуваємо час?',b:'Дві теми, які я планую досліджувати у 2027 році',sm:1,wt:1},
];
const face=(n,f,s='normal')=>`@font-face{font-family:${n};font-style:${s};font-weight:400 800;src:url(${b64('/tmp/f/'+f,'font/ttf')})}`;
const css=face('L','Lora.ttf')+face('G','EBGaramond.ttf')+face('G','EBGaramond-Italic.ttf','italic')+`
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#d9cbbb;color:#5b2417}
img{position:absolute}.top{position:absolute;left:80px;right:80px;top:120px;text-align:center}
.h{position:absolute;left:64px;top:52px;font:500 30px G;letter-spacing:1px}
h1{font:700 70px/1.18 L;color:#a63f14;text-wrap:balance}.sm h1{font-size:58px}.wt h1,.wt p{color:#fff;text-shadow:0 2px 14px #4a382a}
.k{display:inline-block;font:700 40px/1 L;color:#fff;background:#d9622f;border-radius:40px;padding:14px 28px 18px;margin-bottom:20px}
p{font:500 46px/1.25 G;margin-top:22px;text-wrap:balance}
.card{position:absolute;left:60px;right:60px;bottom:120px;background:#fbf6efee;border-radius:36px;padding:44px 50px 48px;text-align:center}.card h1{font-size:60px}
.o{position:absolute;left:50%;transform:translateX(-50%);bottom:110px;white-space:nowrap;font:italic 500 50px G;color:#fff;background:#5b2417d9;border:7px solid #f08a57;border-radius:50%;padding:38px 90px 44px}
.go{position:absolute;right:60px;bottom:42px;font:600 34px G;color:#fff;background:#d9622f;border-radius:30px;padding:8px 26px 12px}`;
(async()=>{const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
for(const s of S){const f=L+`larysa-${s.p}.jpg`;
 const txt=(s.k?`<span class=k>${s.k}</span>`:'')+`<h1>${s.t}</h1>`+(s.b?`<p>${s.b}</p>`:'');
 await pg.setContent(`<style>${css}</style><img src="${b64(f,'image/jpeg')}" style="width:${s.w}px;left:${s.x}px;top:${s.y}px">${s.nh?'':'<div class=h>@larisa_rybyk</div>'}<div class="${s.card?'card':'top'} ${s.sm?'sm':''} ${s.wt?'wt':''}">${txt}</div>${s.o?`<div class=o>${s.o}</div>`:''}${s.go?'<div class=go>гортайте →</div>':''}`);
 await pg.evaluate(()=>document.fonts.ready);
 await pg.screenshot({path:path.join(__dirname,s.n+'.jpg'),type:'jpeg',quality:92});}
await br.close()})();
