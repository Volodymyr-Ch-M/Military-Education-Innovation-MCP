const $ = id => document.getElementById(id);
const names = ['recommend_teaching_method','design_learning_session','evaluate_learning_effectiveness'];
const paths = {
  methods:'M12 3 2 8l10 5 10-5z M2 12l10 5 10-5M2 16l10 5 10-5',
  plan:'M8 3h8v4H8z M8 5H4v16h16V5h-4M8 12h8M8 16h5',
  stats:'M3 3v18h18M8 16v-4m5 4V6m5 10V9',
  spark:'M10 3Q10 12 1 12Q10 12 10 21Q10 12 19 12Q10 12 10 3ZM19 2v6m-3-3h6',
  reset:'M3 10a9 9 0 1 1 2 8M3 4v6h6',
  arrow:'M4 12h16m-6-6 6 6-6 6',
  send:'M4 12 12 4l8 8M12 4v16',
  clear:'M3 6h18M6 6l1 15h10l1-15M9 6V3h6v3M10 10v7m4-7v7'
};
const icon = k => '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[k]+'"/></svg>';
let lang = localStorage.getItem('mei-lang')==='en'?'en':'uk';
const t = (uk,en) => lang==='uk'?uk:en;
const escapeText = v => String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let tab=0, waiting=false, statusInfo={}, messages=[], version=0;
const defaults = () => ({goal:'analysis',level:'advanced',minutes:90,learners:16,technologies:['board'],topic:'',method:'',
  control_pre:'60, 64',control_post:'72, 76',experimental_pre:'60, 62',experimental_post:'85, 87'});
let values=defaults();
const methods = () => ({'Case Study':t('Аналіз кейсу','Case study'),Debate:t('Дебати','Debate'),AAR:t('Розбір заняття (AAR)','After-action review'), 'Socratic dialogue':t('Сократівський діалог','Socratic dialogue')});
const tech = () => ({board:t('Цифрова дошка','Digital board'),lms:'LMS',video:t('Відео','Video')});
const titles = () => t(['Добір методу навчання','План заняття','Ефективність навчання'],['Teaching method selection','Session planner','Learning effectiveness']);
function field(k,label,options,wide=false){
  const v=values[k];
  let control;
  if(Array.isArray(options)) control='<input required type="number" min="'+options[0]+'" max="'+options[1]+'" value="'+escapeText(v)+'"';
  else if(options) control='<select';
  else control='<input required maxlength="1500" value="'+escapeText(v)+'"';
  control+=' name="'+k+'">';
  if(options && !Array.isArray(options))control+=Object.entries(options).map(([key,text])=>'<option value="'+key+'" '+(key===v?'selected':'')+'>'+text+'</option>').join('')+'</select>';
  return '<label class="'+(wide?'wide':'')+'">'+label+control+'</label>';
}
function remember(){
  const data=new FormData($('work'));
  for(const [k,v] of data) if(k!=='technologies') values[k]=v;
  if(tab!==2) values.technologies=data.getAll('technologies');
}
function renderWork(){
  version++;
  $('result').replaceChildren();
  $('tabs').innerHTML=t(['Методи','Планування','Аналітика'],['Methods','Planning','Analytics']).map((s,i)=>
    '<button aria-pressed="'+(i===tab)+'" class="'+(i===tab?'active':'')+'">'+icon(['methods','plan','stats'][i])+s+'</button>').join('');
  [...$('tabs').children].forEach((b,i)=>b.onclick=()=>{remember();tab=i;renderWork()});
  let fields='';
  if(tab===2){
    for(const [k,label] of Object.entries({control_pre:t('Контрольна · до','Control · before'),control_post:t('Контрольна · після','Control · after'),experimental_pre:t('Експериментальна · до','Experimental · before'),experimental_post:t('Експериментальна · після','Experimental · after')}))fields+=field(k,label);
  }else{
    if(tab===1)fields+=field('topic',t('Тема заняття','Session topic'),null,true);
    fields+=field('goal',t('Навчальна мета','Learning goal'),{analysis:t('Аналіз інформації','Information analysis'),argumentation:t('Аргументація','Argumentation'),reflection:t('Рефлексія','Reflection')})+
      field('level',t('Рівень підготовки','Proficiency'),{basic:t('Базовий','Basic'),advanced:t('Поглиблений','Advanced')})+
      field('learners',t('Кількість слухачів','Learners'),[1,200])+field('minutes',t('Тривалість, хв','Duration, min'),[20,240]);
    if(tab===1)fields+=field('method',t('Метод навчання','Teaching method'),{'':t('Обрати автоматично','Choose automatically'),...methods()},true);
    fields+='<div class="wide"><div class="label">'+t('Доступні технології','Available technology')+'</div><div class="choices">'+Object.entries(tech()).map(([k,v])=>'<label><input type="checkbox" name="technologies" value="'+k+'" '+(values.technologies.includes(k)?'checked':'')+'>'+v+'</label>').join('')+'</div></div>';
  }
  const hints=t(['Вкажіть умови заняття, щоб порівняти методи навчання.','Сформуйте послідовність вправ із розподілом часу.','Введіть парні оцінки від 0 до 100 через кому в однаковому порядку. Приклад містить синтетичні дані.'],['Set your session parameters to compare teaching methods.','Build a sequence of activities with time allocations.','Enter paired scores from 0 to 100 in matching order, separated by commas. The example uses synthetic data.']);
  const buttons=t(['Підібрати метод','Створити план','Порівняти групи'],['Compare methods','Create plan','Compare groups']);
  $('work').innerHTML='<h2>'+titles()[tab]+'</h2><p class="hint">'+hints[tab]+'</p><div class="fields">'+fields+'</div><div class="action"><button class="primary">'+buttons[tab]+icon('arrow')+'</button><button id="reset" type="button">'+icon('reset')+t('Скинути','Reset')+'</button></div>';
  $('reset').onclick=()=>{values=defaults();renderWork()};
}
function output(r){
  const d=r.data;
  const box=document.createElement('div'); box.className='output';
  const method=k=>escapeText(methods()[k]||k);
  if(d.result){
    const reasons={'мета':t('мета','goal'),'рівень':t('рівень','level'),'розмір групи':t('розмір групи','class size'),...tech()};
    for(const m of d.result){
      const parts=m.reasons.map(s=>{const [k,v]=s.split(' +');return escapeText(reasons[k]||k)+' +'+escapeText(v)});
      box.innerHTML+='<div class="row"><b>'+method(m.method)+'</b><strong>'+m.points+'/100</strong></div><progress max="100" value="'+m.points+'"></progress><p class="reasons">'+parts.join(' · ')+'</p><br>';
    }
    box.innerHTML+='<p class="reasons">'+t('Бали показують відповідність критеріям, а не ймовірність успіху.','Scores measure criteria fit, not probability of success.')+'</p>';
    const b=document.createElement('button');b.innerHTML=t('Спланувати заняття','Plan a session')+icon('arrow');
    b.onclick=()=>{remember();const a=r.args;
      Object.assign(values,{goal:a.goal,level:a.level||'advanced',learners:a.learners,minutes:a.minutes,
        technologies:a.technologies||[],method:d.result[0].method});tab=1;renderWork();$('work').elements.topic.focus()};
    box.append(b);
  }else if(d.stages){
    box.innerHTML='<b>'+escapeText(d.topic)+'</b><p>'+method(d.method)+' · '+d.minutes+t(' хв',' min')+'</p>'+d.stages.map(s=>'<div class="stage"><b>'+s.minutes+t(' хв',' min')+'</b><span>'+escapeText(s.activity)+'</span></div>').join('');
  }else{
    const row=(label,g)=>'<tr><td>'+label+' ('+g.n+')</td><td>'+g.pre+'</td><td>'+g.post+'</td><td>'+g.gain+'</td></tr>';
    box.innerHTML='<table><thead><tr>'+t(['Група','До','Після','Зміна'],['Group','Pre','Post','Gain']).map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+row(t('Контр.','Control'),d.control)+row(t('Експ.','Exp.'),d.experimental)+'</tbody></table><p><strong>'+t('Різниця приростів','Gain difference')+' '+(d.difference>0?'+':'')+d.difference+'</strong></p><p class="reasons">'+t(d.limitation,'A difference in gains does not establish causality.')+'</p>';
  }
  return box;
}
const invalid=()=>t('Перевірте тему, тривалість, доступність методу та парність оцінок (0–100).','Check topic, duration, method availability and paired scores (0–100).');
const keyHint=()=>t('Скопіюйте .env.example у .env, якщо .env ще немає. Вкажіть GROQ_API_KEY у .env та оновіть сторінку.','If .env is missing, copy .env.example to .env. Set GROQ_API_KEY in .env and refresh this page.');
async function run(body){
  const response=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({lang,...body})});
  const result=await response.json();
  if(!response.ok){
    const hints={key:keyHint(),401:t('Перевірте ключ Groq.','Check your Groq key.'),429:t('Ліміт Groq. Спробуйте пізніше.','Groq rate limit. Try later.')};
    throw Error(response.status===422?invalid():hints[result.detail]||t('Перевірте з’єднання та модель Groq.','Check the connection and Groq model.'));
  }
  return result;
}
$('work').oninput=()=>{version++;$('result').replaceChildren()};
$('work').onsubmit=async e=>{
  e.preventDefault();remember();
  const button=e.submitter||$('work').querySelector('.primary'), current=++version;
  button.disabled=true;
  $('result').textContent=t('Опрацювання…','Processing…');
  try{
    let args={};
    if(tab===2){
      for(const [k,v] of new FormData($('work')))args[k]=v.split(',').map(x=>{
        if(!x.trim()||!Number.isFinite(Number(x)))throw Error(invalid());return Number(x)
      });
    }else{
      const {goal,level,minutes,learners,technologies,topic,method}=values;
      args={goal,level,minutes:+minutes,learners:+learners,technologies};
      if(tab===1)Object.assign(args,{topic,method:method||null});
    }
    const r=await run({tool:names[tab],args});
    if(version===current){
      $('result').replaceChildren(output(r));
      $('result').scrollIntoView({block:'nearest',behavior:'smooth'});
    }
  }catch(err){if(version===current)$('result').textContent=err.message}
  finally{button.disabled=false}
};
function bubble(text,user=false){
  const el=document.createElement('div');
  el.className='bubble'+(user?' user':'');
  el.textContent=text;
  $('messages').append(el);
  return el;
}
function welcome(){
  $('messages').replaceChildren();
  bubble(t('Вітаю! Допоможу обрати метод, скласти план заняття або порівняти результати груп. З чого почнемо?','Hello! I can help choose a method, plan a session or compare group results. Where shall we start?'));
  const prompts=t([
    ['Підібрати метод','Порадь метод для аналізу інформації, 16 слухачів, 90 хвилин, поглиблений рівень, цифрова дошка.'],
    ['Створити план на 90 хв','Склади план на 90 хвилин для 16 слухачів. Тема «Критична оцінка джерел», мета — аналіз.'],
    ['Порівняти дві групи','Порівняй синтетичні оцінки. Контрольна до [60,64], після [72,76]. Експериментальна до [60,62], після [85,87].']
  ],[
    ['Choose a teaching method','Recommend a method for information analysis, 16 advanced learners, 90 minutes, digital board.'],
    ['Plan a 90-minute session','Plan a 90-minute session on evaluating sources for 16 learners. Goal: analysis.'],
    ['Compare two groups','Compare synthetic scores. Control before [60,64], after [72,76]. Experimental before [60,62], after [85,87].']
  ]);
  for(const [label,prompt] of prompts){
    const b=document.createElement('button');b.className='suggestion';b.innerHTML=label+icon('arrow');
    b.onclick=()=>{$('question').value=prompt;$('question').focus()};
    $('messages').append(b);
  }
}
function chatLabels(){
  $('spark').innerHTML=icon('spark');
  $('assistant').textContent=t('ШІ-асистент','AI assistant');
  $('status').textContent='Groq · '+(statusInfo.configured?statusInfo.model:t('потрібен ключ API','API key required'));
  $('clear').innerHTML=icon('clear');
  $('clear').title=t('Очистити чат','Clear chat');
  $('clear').setAttribute('aria-label',$('clear').title);
  $('question').placeholder=t('Напишіть повідомлення…','Write a message…');
  $('question').setAttribute('aria-label',$('question').placeholder);
  $('submit').innerHTML=icon('send');
  $('submit').setAttribute('aria-label',t('Надіслати','Send'));
  $('privacy').textContent=t('Groq отримує текст чату. Лише відкриті або синтетичні дані.','Groq receives chat text. Use public or synthetic data only.');
  if(!messages.length&&!waiting)welcome();
}
$('clear').onclick=()=>{messages=[];$('question').value='';welcome()};
$('question').onkeydown=e=>{
  if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();if(!waiting)$('send').requestSubmit()}
};
$('send').onsubmit=async e=>{
  e.preventDefault();
  const question=$('question').value.trim();
  if(!question||waiting)return;
  const log=$('messages');
  log.querySelectorAll('.suggestion').forEach(b=>b.remove());
  bubble(question,true);
  const pending=bubble(t('Опрацьовую…','Working…'));
  waiting=true;
  const lock=v=>['submit','clear','uk','en'].forEach(id=>$(id).disabled=v);
  lock(true);log.scrollTop=log.scrollHeight;
  try{
    const r=await run({question,history:messages.slice(-8)});
    const answer=r.answer||titles()[names.indexOf(r.tool)];
    pending.textContent=answer;
    if(r.tool)pending.append(output(r));
    messages.push({role:'user',content:question},{role:'assistant',content:answer.slice(0,4000)});
    if($('question').value.trim()===question)$('question').value='';
  }catch(err){pending.textContent=err.message;pending.classList.add('error')}
  finally{waiting=false;lock(false);log.scrollTop=log.scrollHeight}
};
function render(){
  document.documentElement.lang=lang;
  for(const k of ['uk','en']){
    $(k).className=k===lang?'active':'';
    $(k).setAttribute('aria-pressed',String(k===lang));
    $(k).onclick=()=>{if(lang!==k){
      const recalculate=!!$('result').querySelector('.output');
      remember();lang=k;localStorage.setItem('mei-lang',k);render();
      if(recalculate)$('work').requestSubmit($('work').querySelector('.primary'));
    }};
  }
  $('eyebrow').textContent=t('Професійна військова освіта','Professional military education');
  $('title').textContent=t('Робочий простір викладача','Instructor workspace');
  $('subtitle').textContent=t('Плануйте заняття й оцінюйте прогрес слухачів оперативного рівня.','Plan sessions and assess progress in operational-level education.');
  renderWork();chatLabels();
}
render();
fetch('/api/status').then(r=>r.json()).then(s=>{statusInfo=s;chatLabels()}).catch(()=>{$('status').textContent=t('Сервер недоступний','Server unavailable')});
