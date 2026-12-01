(()=>{'use strict';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const offErr=()=>{const e=new Error('offline');e.offline=true;return e};
const post=(u,d)=>fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).catch(()=>{throw offErr()}).then(async r=>{let j=null;try{j=await r.json()}catch(e){}if(!j)throw offErr();if(!r.ok)throw new Error(j.error||j.reply||'Request failed');return j});
const getJSON=u=>fetch(u).then(r=>{if(!r.ok)throw offErr();return r.json()});
/* static-hosting fallbacks (used when the Flask API is not available, e.g. on Netlify) */
const WA='916383685575',MAIL='nexoraechnologies26@gmail.com';
const waLink=t=>'https://wa.me/'+WA+'?text='+encodeURIComponent(t);
const waMsg=(m,title,data)=>{const t=title+'\n\n'+Object.entries(data).filter(([,v])=>String(v).trim()).map(([k,v])=>k[0].toUpperCase()+k.slice(1)+': '+v).join('\n');const a=el('a','','Send it on WhatsApp ↗');a.href=waLink(t);a.target='_blank';a.rel='noopener';m.replaceChildren('Almost done – ',a);try{window.open(a.href,'_blank','noopener')}catch(e){}};
const SEED_PROJECTS=[{title:'Cloud Inventory System',category:'Cloud',description:'Multi-branch stock management hosted on the cloud.',tech:'Cloud, SQL, Python',link:'#projects',status:'In Progress'},
{title:'AI Support Assistant',category:'AI',description:'Chatbot that answers customer questions 24/7.',tech:'Python, Gemini API, Flask',link:'#ai',status:'Live'},
{title:'Retail Mobile App',category:'Mobile',description:'Android & iOS shopping app with payments and offers.',tech:'Flutter, Firebase, API',link:'#projects',status:'Live'},
{title:'Smart Business Dashboard',category:'Web',description:'Analytics dashboard with live charts, roles and exports.',tech:'Python, Flask, SQL, JavaScript',link:'#projects',status:'Live'}];
const SEED_REVIEWS=[{name:'Meenakshi R., Clinic Manager',rating:5,text:'Professional team, great design and quick support after launch.'},
{name:'Divya S., Startup Founder',rating:5,text:'The AI assistant they built reduced our support load a lot. Highly recommended.'},
{name:'Arun K., Retail Owner',rating:5,text:'Nexora turned our idea into a working app in weeks. Clear communication and a beautiful result.'}];
const localReply=m=>'Here is a starter plan\n\n1. Goal – define who the users are and the main problem.\n2. Core features – login, dashboard, data entry/search, notifications, settings.\n3. Design – mobile-first, clear navigation, accessible colours.\n4. Technology – HTML/CSS/JavaScript with a small backend (Flask + SQL) is a great small-project stack.\n5. Next step – write the requirements list, then build and test feature by feature.\n\nYour message: "'+m.slice(0,300)+'"\n\nWant a detailed plan? Message us on WhatsApp: +91 63836 85575';
const IDEA_KINDS={website:'website idea',app:'mobile app idea',startup:'startup idea',business:'business idea',project:'final-year / portfolio project idea',prompt:'high-quality AI prompt'};
const titleCase=t=>t.replace(/\b\w/g,c=>c.toUpperCase());
const localIdea=(k,t)=>{t=(t||'').trim()||'any interesting field';const n=IDEA_KINDS[k]||IDEA_KINDS.website;return titleCase(t)+' – '+titleCase(n)+'\n\n- Pitch: a simple, modern solution for '+t+'.\n- Features: user login, dashboard, smart search, notifications, admin panel.\n- Tech: HTML, CSS, JavaScript, Python/Flask, SQL.\n- Steps: 1) list users and problems, 2) design screens, 3) build MVP and test.'};
const safeUrl=u=>{try{const x=new URL(u,location.origin);return/^https?:$/.test(x.protocol)?x.href:'#'}catch(e){return'#'}};

/* theme */
const th=localStorage;try{if(th.getItem('nx-theme')==='dark')document.body.classList.add('dark')}catch(e){}
$('#theme').onclick=()=>{document.body.classList.toggle('dark');const d=document.body.classList.contains('dark');$('#theme').textContent=d?'☀️':'🌙';try{th.setItem('nx-theme',d?'dark':'light')}catch(e){}};
$('#theme').textContent=document.body.classList.contains('dark')?'☀️':'🌙';

/* splash: 3s */
const sc=$('#splashCanvas'),cx=sc.getContext('2d');let P=[],raf;
function sizeC(){sc.width=innerWidth;sc.height=innerHeight}sizeC();
for(let i=0;i<70;i++)P.push({x:Math.random()*innerWidth,y:Math.random()*innerHeight,r:Math.random()*2+.5,v:Math.random()*.6+.2,a:Math.random()});
(function loop(){cx.clearRect(0,0,sc.width,sc.height);P.forEach(p=>{p.y-=p.v;if(p.y<0)p.y=sc.height;cx.fillStyle=`rgba(216,161,168,${.3+p.a*.6})`;cx.beginPath();cx.arc(p.x,p.y,p.r,0,7);cx.fill()});raf=requestAnimationFrame(loop)})();
setTimeout(()=>{$('#splash').classList.add('hide');setTimeout(()=>{cancelAnimationFrame(raf);$('#splash').remove()},800)},3000);

/* header, menu, progress, active link */
$('#menu').onclick=()=>$('#nav').classList.toggle('open');$$('#nav a').forEach(a=>a.onclick=()=>$('#nav').classList.remove('open'));
$('#annClose').onclick=()=>$('#announce').remove();
const secs=$$('main section[id]'),links=$$('#nav a');
addEventListener('scroll',()=>{const h=document.documentElement;$('#progress').style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight)*100)+'%';
let cur='';secs.forEach(s=>{if(scrollY>=s.offsetTop-160)cur=s.id});links.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+cur));$('#backTop').classList.toggle('show',scrollY>600)},{passive:true});
$('#backTop').onclick=()=>scrollTo({top:0,behavior:reduce?'auto':'smooth'});

/* reveal + counters */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('visible');if(e.target.id==='stats')count();io.unobserve(e.target)}}),{threshold:.15});
function observeAll(){$$('.reveal').forEach(e=>io.observe(e))}observeAll();io.observe($('#stats'));
function count(){$$('[data-n]').forEach(b=>{const n=+b.dataset.n;let i=0;const t=setInterval(()=>{i+=Math.max(1,Math.ceil(n/40));if(i>=n){i=n;clearInterval(t)}b.textContent=i},35)})}

/* hero slider */
const SL=[['IT Solutions • AI • Web • Mobile','Innovate Beyond Limits','Transform your ideas into powerful digital experiences.','Our Services','#services'],
['Smart AI & Automation','Intelligence Meets Innovation','Smart AI solutions and automation.','Try Nexora AI','#ai'],
['Websites & Apps','Build Your Digital Future','Modern websites and applications.','View Projects','#projects'],
['Business Growth','Technology That Drives Growth','Helping businesses grow with intelligent technology.','Get a Quote','#booking'],
['Your Partner','Your Vision. Our Technology.','Turning business ideas into digital solutions.','Contact Us','#contact']];
const hs=$('#heroSlider'),dots=$('#slideDots');let si=0,timer,hover=false;
SL.forEach((s,i)=>{const d=el('div','slide'+(i?'':' on'));d.style.backgroundImage=`url(slide${i+1}.jpg)`;const n=el('div','in');n.append(el('span','tag',s[0]),el('h2','',s[1]),el('p','',s[2]));const b=el('div','btns');const a=el('a','btn rose',s[3]+' →');a.href=s[4];const c=el('a','btn ghost','Contact Us');c.href='#contact';b.append(a,c);n.append(b);d.append(n);hs.append(d);
const dt=el('button',i?'':'active');dt.setAttribute('aria-label','Slide '+(i+1));dt.onclick=()=>{go(i);start()};dots.append(dt)});
hs.style.cssText='position:absolute;inset:0';
function go(i){si=(i+SL.length)%SL.length;$$('.slide').forEach((s,k)=>s.classList.toggle('on',k===si));$$('#slideDots button').forEach((s,k)=>s.classList.toggle('active',k===si))}
function start(){clearInterval(timer);if(!reduce)timer=setInterval(()=>{if(!hover)go(si+1)},5000)}
$('#prevSlide').onclick=()=>{go(si-1);start()};$('#nextSlide').onclick=()=>{go(si+1);start()};
$('#home').onmouseenter=()=>hover=true;$('#home').onmouseleave=()=>hover=false;
let tx=0;$('#home').addEventListener('touchstart',e=>tx=e.touches[0].clientX,{passive:true});$('#home').addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>50){go(si+(d<0?1:-1));start()}});start();

/* services */
const SV=[['🌐','Web Development','Modern, responsive and fast websites.'],['📱','Mobile App Development','Android & iOS applications for your business.'],['🤖','AI & Automation','Smart AI solutions and workflow automation.'],['💻','Software Development','Custom software built to scale.'],['☁️','Cloud Solutions','Secure, scalable and reliable cloud services.'],['🎨','UI/UX Design','Premium interfaces people love to use.'],['📈','Digital Marketing','SEO, social media and growth campaigns.'],['🧭','IT Consulting','Technology strategy and expert guidance.'],['⚙️','Business Automation','Save hours with automated processes.']];
const grid=$('#svcGrid');SV.forEach(s=>{const c=el('div','svc reveal');const a=el('a','','Enquire →');a.href='#booking';a.onclick=()=>{$('#bookService').value=s[1]};c.append(el('div','ic',s[0]),el('h3','',s[1]),el('p','',s[2]),a);grid.append(c)});
['#bookService','#contactService'].forEach(id=>{const sel=$(id);sel.append(new Option('Select service',''));SV.forEach(s=>sel.append(new Option(s[1],s[1])))});observeAll();

/* projects from backend */
let PRJ=[];
function renderProjects(f='all'){const g=$('#projectGrid');g.replaceChildren();PRJ.filter(p=>f==='all'||p.category===f).forEach(p=>{const c=el('div','pcard');c.append(el('small','',p.category),el('h3','',p.title),el('p','',p.description||''),el('span','badge',p.status||'Live'),el('div','t','Tech: '+(p.tech||'—')));
if(p.link&&p.link!=='#'){const a=el('a','btn small','Preview / Case study ↗');a.href=p.link.startsWith('#')?p.link:safeUrl(p.link);if(!p.link.startsWith('#')){a.target='_blank';a.rel='noopener'}c.append(a)}g.append(c)});if(!g.children.length)g.append(el('p','note','No projects yet.'))}
getJSON('/api/projects').then(d=>{PRJ=Array.isArray(d)&&d.length?d:SEED_PROJECTS;renderProjects()}).catch(()=>{PRJ=SEED_PROJECTS;renderProjects()});
$$('.filters button').forEach(b=>b.onclick=()=>{$$('.filters button').forEach(x=>x.classList.remove('active'));b.classList.add('active');renderProjects(b.dataset.f)});

/* testimonials */
getJSON('/api/reviews').then(rs=>Array.isArray(rs)&&rs.length?rs:SEED_REVIEWS,()=>SEED_REVIEWS).then(rs=>{const t=$('#tTrack'),d=$('#tDots');rs.forEach((r,i)=>{const c=el('div','tcard glass');c.append(el('div','stars','★'.repeat(r.rating)+'☆'.repeat(5-r.rating)),el('p','','“'+r.text+'”'),el('b','',r.name));t.append(c);const b=el('button',i?'':'active');b.onclick=()=>show(i);d.append(b)});
let k=0;function show(i){k=(i+rs.length)%rs.length;t.style.transform=`translateX(-${k*100}%)`;[...d.children].forEach((x,j)=>x.classList.toggle('active',j===k))}if(rs.length>1&&!reduce)setInterval(()=>show(k+1),6000)}).catch(()=>{});
function form(id,url,msg,title){const f=$(id);f.addEventListener('submit',async e=>{e.preventDefault();const m=$(msg);m.className='msg';m.textContent='Sending…';const data=Object.fromEntries(new FormData(f));try{const j=await post(url,data);m.textContent=j.message||'Thank you! We will contact you soon.';f.reset()}catch(err){if(err.offline){if(data.rating)data.rating=data.rating+'/5';waMsg(m,title,data);f.reset()}else{m.className='msg err';m.textContent=err.message}}})}
form('#reviewForm','/api/reviews','#reviewMsg','Nexora Website Review');form('#bookForm','/api/booking','#bookMsg','Nexora Consultation Booking');form('#contactForm','/api/contact','#contactMsg','Nexora Website Inquiry');
$('#newsletter').addEventListener('submit',async e=>{e.preventDefault();const i=e.target.querySelector('input');try{await post('/api/newsletter',{email:i.value});$('#newsMsg').textContent='Subscribed – thank you!';i.value=''}catch(err){if(err.offline){location.href='mailto:'+MAIL+'?subject='+encodeURIComponent('Newsletter subscription')+'&body='+encodeURIComponent('Please subscribe '+i.value+' to the Nexora newsletter.');$('#newsMsg').textContent='Opening your email app to confirm…';i.value=''}else $('#newsMsg').textContent=err.message}});

/* Nexora AI chat */
const msgs=$('#chatMessages'),stat=$('#aiStatus'),inp=$('#aiInput'),sendB=$('#aiSend');let hist=[];
function add(text,role,copy){const d=el('div','chat-msg '+role,text);if(copy){const b=el('button','copy-answer','Copy response');b.type='button';b.onclick=()=>{navigator.clipboard?.writeText(text);b.textContent='Copied ✓'};d.append(b)}msgs.append(d);msgs.scrollTop=msgs.scrollHeight;return d}
function greet(){add("Hello! I'm Nexora AI. Tell me what website, app, business or coding project you'd like help with.",'bot')}greet();
async function ask(t){t=t.trim();if(!t)return;add(t,'user');inp.value='';inp.disabled=sendB.disabled=true;stat.textContent='Thinking…';
const ty=el('div','chat-msg bot');ty.innerHTML='<span class="dots"><span></span><span></span><span></span></span>';msgs.append(ty);msgs.scrollTop=msgs.scrollHeight;
try{const j=await post('/api/chat',{message:t,history:hist.slice(-8)});ty.remove();add(j.reply,'bot',true);hist.push({role:'user',text:t},{role:'assistant',text:j.reply});stat.textContent=j.mode==='ai'?'Live AI connected':'Offline assistant mode'}
catch(err){ty.remove();if(err.offline){add(localReply(t),'bot',true);stat.textContent='Offline assistant mode'}else{add('Sorry, the request failed: '+err.message,'bot');stat.textContent='Connection error'}}finally{inp.disabled=sendB.disabled=false;inp.focus()}}
$('#aiChatForm').onsubmit=e=>{e.preventDefault();ask(inp.value)};$$('[data-suggestion]').forEach(b=>b.onclick=()=>ask(b.dataset.suggestion));
$('#newAiChat').onclick=()=>{hist=[];msgs.replaceChildren();greet();stat.textContent='Ready to help'};$('#clearChat').onclick=()=>{hist=[];msgs.replaceChildren();stat.textContent='Chat cleared'};

/* Idea lab */
let lastIdea='';const saved=[];
async function gen(){const b=$('#ideaGo');b.disabled=true;b.textContent='Generating…';try{const j=await post('/api/idea',{kind:$('#ideaKind').value,topic:$('#ideaTopic').value});lastIdea=j.idea;$('#ideaText').textContent=j.idea;$('#ideaOut').hidden=false}catch(e){lastIdea=e.offline?localIdea($('#ideaKind').value,$('#ideaTopic').value):'';$('#ideaText').textContent=lastIdea||e.message;$('#ideaOut').hidden=false}b.disabled=false;b.textContent='Generate'}
$('#ideaGo').onclick=gen;$('#ideaAgain').onclick=gen;$('#ideaCopy').onclick=e=>{navigator.clipboard?.writeText(lastIdea);e.target.textContent='Copied ✓'};
$('#ideaSave').onclick=()=>{if(!lastIdea)return;saved.push(lastIdea);$('#ideaSaved').append(el('div','','💾 '+lastIdea.split('\n')[0]))};

/* cookie */
try{if(!th.getItem('nx-cookie'))$('#cookie').style.display='block'}catch(e){}$('#cookieOk').onclick=()=>{$('#cookie').remove();try{th.setItem('nx-cookie','1')}catch(e){}};

/* cursor + parallax */
if(matchMedia('(pointer:fine)').matches&&!reduce){document.body.classList.add('cur');const c=$('#cursor');addEventListener('mousemove',e=>{c.style.left=e.clientX-9+'px';c.style.top=e.clientY-9+'px';c.classList.toggle('big',!!e.target.closest('a,button,summary'))})}
})();
