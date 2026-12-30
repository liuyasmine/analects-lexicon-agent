const copy = {
  en: {
    welcome:'Welcome to the Analects Lexicon',lead:'Let’s explore Classical Chinese from more than 2,000 years ago.',subtitle:'Pick a character from The Analects, see how four AI methods explain it, and read the original passages in Chinese and English.',start:'Start exploring',verse:'“Is it not pleasant to learn with a constant perseverance and application?” The Analects, 1.1',
    pageTitle:'Classical Chinese–English Lexicon · The Analects',brand:'Analects',brandSub:'Lexicon Agent',refresh:'Refresh runs',api:'Tool API ↗',apiDocs:'API docs ↗',
    quickWord:'Character',quickMethod:'Explained by',backToGrid:'All characters ↑',tryHint:'Not sure where to start? Try',
    browse:'Choose a character',inputLabel:'Enter one simplified or traditional target character',
    chooseMethod:'Choose who explains',methodHint:'The same character, explained in four different ways. Switch between them to compare.',readEntry:'Read the entry',readHint:'Definitions, passages from The Analects, and where each explanation came from.',ourAgent:'Our Agent',
    run:'Saved run',loading:'Opening the lexicon…',evidence:'Source passages',cited:'Used for this entry',corpus:'More examples',
    trace:'How the Agent worked',traceHint:'Its first draft, the chapters it chose, and its revision',footer:'English passages are by James Legge and are aligned by chapter, not word by word. Model definitions may contain errors.',
    placeholder:'Type a character, e.g. 问',query:'Look up',notRun:'Not run yet',noRun:'No saved run',
    senses:'senses',sense:'sense',reviewed:'Recorded review status',curated:'Partially human-curated after test',senseLabel:'Original model sense',addedSense:'Human-added after test',revisedSense:'Human-revised after test',usageNotes:'Post-test usage notes',export:'Export JSON',
    info:'Experiment details',model:'Model',context:'Requested context window',revisionLimit:'Maximum revisions',pendingTitle:'No saved result for this method yet',
    pendingBody:'You can inspect another method now. When a batch finishes, use “Refresh runs” to read its saved entries.',
    notSavedTitle:'This run has not saved this character',notSavedBody:'The directory may contain only part of a batch. Choose another run, or refresh after the batch finishes.',
    noSenses:'This run proposed no senses. The empty list is the actual output, not human confirmation that no other use exists.',
    noCitesTitle:'This method did not read any passages',noCitesBody:'The model answered from memory. You can still browse examples from the text, but they were not used to write this entry.',
    browseButton:'See examples from the text',citedNotice:'These are recorded model citations or retrieval context. A valid chapter ID is not independent semantic verification.',
    fixedNotice:'These chapters formed the fixed retrieval context. They are not individually aligned to each generated sense.',
    searchNotice:'Keyword search reads the construction set only. A match here does not mean this entry used the chapter.',matches:'matching construction chapters',
    noMatches:'No construction chapter matches this character.',original:'COMPLETE CHINESE CHAPTER',translation:'JAMES LEGGE · COMPLETE CHAPTER',sourceNote:'Original source preserved. Chapter alignment does not certify semantic accuracy.',
    noEvidence:'No displayable citations were saved for this entry.',noTraceTitle:'No Agent trace to display here',
    noTraceBody:'Direct and fixed retrieval do not have an iterative Agent trace. Saved Agent steps appear here after those methods run.',
    calls:'model calls',fullChapters:'full chapters viewed',seconds:'recorded model seconds',draft:'Initial draft',revision:'Revision',
    viewed:'Viewed',fetched:'Newly fetched chapters',draftSenses:'Inspect this step’s senses',tokens:'Input / output tokens',recordedReason:'Original decision note (Chinese)',
    stop:'Stop reason',revision_limit_reached:'Revision limit reached',no_more_search_requested:'No further search requested',no_novel_passage_requested:'No novel passage requested',
    traceMissing:'The entry is saved, but its matching trace file was not found.',
    showEnglish:'Show English definition',showTranslation:'Show Legge’s English translation',unresolved:'Unresolved IDs: ',
  },
  zh: {
    welcome:'欢迎来到《论语》词典',lead:'让我们一起探索两千多年前的古汉语。',subtitle:'从《论语》中选一个字，看看四种 AI 方法怎样解释它，再读一读中英对照的原文。',start:'开始探索',verse:'学习并且时常温习，不也是很高兴的事吗？——《论语》1.1',
    pageTitle:'古汉语—英语双语词典 · 论语',brand:'论语',brandSub:'词典构建助手',refresh:'刷新结果',api:'工具接口 ↗',apiDocs:'接口说明 ↗',
    quickWord:'当前的字',quickMethod:'解释者',backToGrid:'返回选字 ↑',tryHint:'不知道从哪里开始？试试',
    browse:'选一个字',inputLabel:'输入一个简体或繁体目标字',
    chooseMethod:'选择由谁来解释',methodHint:'同一个字，四种不同的解释方法。可以来回切换，比较它们的不同。',readEntry:'阅读词条',readHint:'释义、《论语》原文，以及每个解释的来源。',ourAgent:'我们的智能体',
    run:'运行记录',loading:'正在打开词典……',evidence:'原文出处',cited:'本词条使用的章节',corpus:'更多例句',
    trace:'智能体的工作过程',traceHint:'它的初稿、选读的章节和修改',footer:'英译出自理雅各，按章对应，不是逐词对应。模型写的释义可能有错误。',
    placeholder:'输入一个字，如“问”',query:'查询',notRun:'待运行',noRun:'尚无运行记录',
    senses:'个义项',sense:'个义项',reviewed:'已有复核状态记录',curated:'测试后部分人工修订',senseLabel:'原模型义项',addedSense:'测试后人工新增',revisedSense:'测试后人工修改',usageNotes:'测试后用法说明',export:'导出词条文件',
    info:'实验信息',model:'模型',context:'请求的上下文长度',revisionLimit:'最多修订次数',pendingTitle:'该方法尚无已保存结果',
    pendingBody:'可以先查看其他方法。批量运行完成后，点击“刷新结果”读取新词条。',
    notSavedTitle:'本次运行尚未保存该字',notSavedBody:'当前目录可能只包含部分结果。请选择其他运行记录，或在运行结束后刷新。',
    noSenses:'本次运行没有提出义项。这是模型实际返回的空列表，并不表示人工确认该字没有其他用法。',
    noCitesTitle:'这种方法没有读原文',noCitesBody:'模型直接凭记忆作答。你可以另外浏览原文例句，但写这个词条时没有用到它们。',
    browseButton:'看看原文例句',citedNotice:'以下是模型记录的引用或检索上下文。章号有效，不等于义项已获得独立的语义验证。',
    fixedNotice:'这些章节是本次固定检索提供的上下文，没有逐义项对应关系，不能据此认定每个定义都有支持。',
    searchNotice:'关键词检索只读取构建集。这里找到的章节不一定被当前词条使用。',matches:'个构建集章节命中',
    noMatches:'构建集中没有找到该字。',original:'古文整章',translation:'理雅各 · 整章英译',sourceNote:'保留源文本；章节对齐并不等于语义已经核验。',
    noEvidence:'该词条没有保存可展示的引用。',noTraceTitle:'当前没有可展示的智能体轨迹',
    noTraceBody:'直接生成和固定检索没有迭代修订轨迹。智能体方法运行后可在这里查看实际步骤。',
    calls:'次模型调用',fullChapters:'个已查看完整章节',seconds:'秒模型记录耗时',draft:'初次拟定义项',revision:'修订',
    viewed:'已查看',fetched:'补取章节',draftSenses:'查看本次义项',tokens:'输入／输出词元数',recordedReason:'原始决策说明',
    stop:'停止原因',revision_limit_reached:'达到修订上限',no_more_search_requested:'模型未要求继续检索',no_novel_passage_requested:'没有新的可读取章节',
    traceMissing:'词条已保存，但没有找到对应轨迹文件。',
    showEnglish:'查看英文释义',showTranslation:'查看理雅各英文译文',unresolved:'未找到的章号：',
  },
};
// Reader-facing names; the experiment IDs (E1–E4) stay visible for comparison with the paper.
const methodCopy = {
  gpt5_direct:{en:['GPT-5','Answers from memory'],zh:['GPT-5','凭记忆作答']},
  qwen_direct:{en:['Qwen','Answers from memory'],zh:['Qwen','凭记忆作答']},
  qwen_fixed_retrieval:{en:['Qwen + 8 chapters','Reads up to eight chapters first'],zh:['Qwen + 8章原文','先读最多八章原文']},
  qwen_agent_1rev:{en:['Qwen Agent','Chooses chapters and can revise its draft'],zh:['Qwen 智能体','自己选章节，可以修改初稿']},
  post_test_curated_e3:{en:['Human-edited version','Qwen + 8 chapters, corrected by the authors after the test'],zh:['人工修订版','在“Qwen + 8章原文”的基础上，由作者在测试后修订']},
};
const suggestions = ['使','得','說'];
// The root page defaults to English; an explicit URL selects the Chinese interface.
const state = {lang:new URLSearchParams(location.search).get('lang')==='zh'?'zh':'en',catalog:null,experiment:'main_30_chars',method:'qwen_agent_1rev',word:'使',run:'',data:null,trace:null,view:'cited',search:null,request:0};
const $ = id => document.getElementById(id);
const t = key => copy[state.lang][key] || key;
const node = (tag, cls, text) => {const element=document.createElement(tag);if(cls)element.className=cls;if(text!==undefined&&text!==null)element.textContent=String(text);return element;};
const params = object => new URLSearchParams(Object.entries(object).filter(([,value])=>value!==''&&value!==null&&value!==undefined));

async function api(path, options) {
  const response=await fetch(path,options);
  const data=await response.json();
  if(!response.ok){
    const message=typeof data.detail==='string'?data.detail:JSON.stringify(data.detail);
    const errors={'Unknown experiment.':'未知实验。','Enter one Chinese character.':'请输入一个汉字。','This character is not included in the selected experiment.':'这本词典只有30个字，没有收录这个字。请从下面的格子里选一个。','The selected run is not available for this method.':'该方法没有此运行记录。','This method is not available in the selected experiment.':'当前实验不使用此方法。','Unknown method.':'未知方法。','Request at most eight chapters at a time.':'一次最多读取八章。','Only construction-set chapter IDs are accepted.':'只能读取构建集章节。'};
    const friendly={'This character is not included in the selected experiment.':'This lexicon has 30 characters, and that one is not among them. Please choose one from the grid.'};
    throw new Error(state.lang==='zh'?(errors[message]||'读取失败，请稍后刷新重试。'):(friendly[message]||message));
  }
  return data;
}
function showError(message) {$('error').textContent=message||'';$('error').hidden=!message;}
function words() {return state.catalog?.experiments.find(item=>item.id===state.experiment)?.words || [];}
function runs() {return (state.catalog?.runs||[]).filter(run=>run.experiment===state.experiment&&run.method===state.method);}
function availableMethods() {return [...(state.catalog?.methods||[]),...(state.catalog?.curated_methods||[])];}

function methodText(id) {
  const method=availableMethods().find(item=>item.id===id);
  return methodCopy[id]?.[state.lang]||[method?.[state.lang]||id,''];
}
function chooseWord(word,target) {state.word=word;state.run='';state.search=null;loadEntry();scrollToStep(target);}
function chooseMethod(id,target) {state.method=id;state.run='';loadEntry();scrollToStep(target);}
function scrollToStep(id) {
  if(!id)return;
  const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
  $(id).scrollIntoView({behavior:calm?'auto':'smooth',block:'start'});
}

function methodButton(method) {
  const saved=state.catalog.runs.some(run=>run.experiment===state.experiment&&run.method===method.id);
  const active=state.method===method.id,agent=method.id==='qwen_agent_1rev';
  const button=node('button','method-button'+(active?' active':''));button.type='button';
  button.setAttribute('aria-pressed',String(active));
  const [name,description]=methodText(method.id);
  const top=node('span','method-top');
  if(/^E\d$/.test(method.short||''))top.append(node('span','method-tag',method.short));
  if(agent)top.append(node('span','agent-tag',t('ourAgent')));
  if(top.childNodes.length)button.append(top);
  button.append(node('span','method-title',name),node('span','method-status',saved?description:t('notRun')));
  button.onclick=()=>chooseMethod(method.id);
  return button;
}

function renderStrings() {
  document.documentElement.lang=state.lang==='zh'?'zh-CN':'en';
  document.title=t('pageTitle');
  document.querySelectorAll('[data-i18n]').forEach(element=>{element.textContent=t(element.dataset.i18n);});
  $('wordInput').placeholder=t('placeholder');
  $('language').textContent=state.lang==='en'?'中文':'English';
  $('language').lang=state.lang==='en'?'zh-CN':'en';
  $('language').href=state.lang==='en'?'?lang=zh':'?lang=en';
  $('language').setAttribute('aria-label',state.lang==='en'?'Switch to Chinese':'切换到英文');
  $('wordGrid').setAttribute('aria-label',t('browse'));
  $('methodTabs').setAttribute('aria-label',t('chooseMethod'));
  $('runSelect').setAttribute('aria-label',t('run'));
  showError('');
}
function renderControls() {
  $('wordGrid').replaceChildren();
  words().forEach(word=>{
    const button=node('button','word-chip'+(word===state.word?' active':''),word);button.type='button';
    button.setAttribute('aria-pressed',String(word===state.word));
    button.onclick=()=>chooseWord(word,'stepMethod');$('wordGrid').append(button);
  });
  $('suggestions').replaceChildren(...suggestions.filter(word=>words().includes(word)).map(word=>{
    const button=node('button','suggestion',word);button.type='button';button.onclick=()=>chooseWord(word,'stepMethod');return button;
  }));
  $('methodWord').textContent=state.word;
  $('methodTabs').replaceChildren();
  state.catalog.methods.forEach(method=>$('methodTabs').append(methodButton(method)));
  $('curatedTabs').replaceChildren(...(state.catalog.curated_methods||[]).map(methodButton));
  $('quickWord').replaceChildren(...words().map(word=>new Option(word,word)));$('quickWord').value=state.word;
  $('quickMethod').replaceChildren(...availableMethods().map(method=>new Option(methodText(method.id)[0],method.id)));$('quickMethod').value=state.method;
  $('tracePanel').hidden=!state.method.startsWith('qwen_agent');
  $('runSelect').replaceChildren();
  const available=runs();
  if(!available.length){$('runSelect').append(new Option(t('noRun'),''));$('runSelect').disabled=true;}
  else{available.forEach(run=>$('runSelect').append(new Option(`${run.run_id} · ${run.saved_count}/${run.planned_count}`,run.id)));$('runSelect').disabled=false;if(state.run)$('runSelect').value=state.run;}
}
function empty(title,body,buttonText,onClick) {
  const element=node('div','empty-state');element.append(node('span','empty-symbol','◇'),node('h3','',title),node('p','',body));
  if(buttonText){const button=node('button','small-button',buttonText);button.type='button';button.onclick=onClick;element.append(button);}
  return element;
}
function markText(element,text,word) {
  String(text||'').split(word).forEach((part,index)=>{if(index)element.append(node('mark','',word));element.append(document.createTextNode(part));});
}
function methodName() {return methodText(state.method)[0];}

function appendEnglish(parent, text, className='sense-en', label='showEnglish') {
  if(!text)return;
  const paragraph=node('p',className,text);
  if(state.lang==='en'){parent.append(paragraph);return;}
  const details=node('details','translation-details');details.append(node('summary','',t(label)),paragraph);parent.append(details);
}

function senseExample(example) {
  const zh=state.lang==='zh';
  const labels=zh ? {
    citation:'模型引用的构建集章节',
    reviewed:'人工评分匹配的测试词例（2 分）',
    partial:'人工评分部分匹配的测试词例（1 分）',
    curation:'人工修订依据 · 测试集',
    context:'构建集参考例句 · 仅匹配字形，未核实此义项',
  } : {
    citation:'Chapter cited by the model',
    reviewed:'Human-scored test example · Exact match (2/2)',
    partial:'Human-scored test example · Partial match (1/2)',
    curation:'Example used in human curation · Test set',
    context:'Construction example · Character match only, sense unverified',
  };
  const block=node('div','sense-example');
  block.append(node('p','example-label',labels[example.kind]));
  example.passages.forEach((row,index)=>{
    const passage=node(index?'details':'div','example-passage');
    const heading=node(index?'summary':'div','example-source',row.passage_id+' · '+(zh?'理雅各英译':'James Legge'));
    const original=node('p','original-text');
    if(row.zh.includes('⟦')){
      const [before,rest]=row.zh.split('⟦');
      const [target,after]=rest.split('⟧');
      original.append(before,node('mark','',target),after);
    }else{
      markText(original,row.zh,state.word);
    }
    passage.append(heading,original,node('p','translation-text',row.en));
    block.append(passage);
  });
  return block;
}


function renderEntry() {
  const panel=$('entryPanel');panel.replaceChildren();const data=state.data;
  if(!data){panel.append(node('div','loading-state',t('loading')));return;}
  if(data.status!=='ready'){panel.append(empty(t(data.status==='not_saved'?'notSavedTitle':'pendingTitle'),t(data.status==='not_saved'?'notSavedBody':'pendingBody')));return;}
  const entry=data.entry,senses=entry.senses||[];
  const header=node('div','entry-header');header.append(node('div','entry-character',data.word));
  const title=node('div','entry-title');title.append(node('h3','',`${senses.length} ${t(senses.length===1?'sense':'senses')}`));
  const sub=node('div','entry-sub');sub.append(node('span','',methodName()),node('span','','·'),node('span','',entry.model||data.run.model));
  const curated=state.method==='post_test_curated_e3';
  const reviewed=['reviewed','verified','human_verified'].includes(entry.review_status);
  if(curated||reviewed)sub.append(node('span','badge reviewed',t(curated?'curated':'reviewed')));
  title.append(sub);header.append(title);
  const download=node('button','export-button',t('export'));download.type='button';download.onclick=()=>{
    const url=URL.createObjectURL(new Blob([JSON.stringify(entry,null,2)],{type:'application/json'}));
    const link=node('a');link.href=url;link.download=`${data.word}_${state.method}_${data.run.run_id}.json`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };header.append(download);panel.append(header);
  const list=node('div','sense-list');
  senses.forEach((sense,index)=>{
    const card=node('article','sense-card');const top=node('div','sense-top');
    const senseType=sense.curation_action==='added_after_test'?'addedSense':sense.curation_action==='revised_after_test'?'revisedSense':'senseLabel';
    top.append(node('span','sense-id',sense.sense_id||`S${index+1}`),node('span','sense-kicker',t(senseType)));
    (sense.evidence_passage_ids||[]).forEach(id=>{
      const link=node('button','citation-link',id);link.type='button';link.onclick=()=>{
        state.view='cited';renderEvidence();const target=document.getElementById('passage-'+id.replaceAll('.','-'));
        if(target){target.open=true;target.scrollIntoView({behavior:'smooth',block:'center'});}
      };top.append(link);
    });
    card.append(top,node('p','sense-zh',sense.definition_zh||''));
    appendEnglish(card,sense.definition_en);
    const example=data.sense_examples?.[sense.sense_id];
    if(example)card.append(senseExample(example));
    list.append(card);
  });
  if(!senses.length)list.append(node('p','context-notice',t('noSenses')));
  panel.append(list);
  if(curated && (entry.post_test_usage_notes||[]).length){
    const notes=node('section','sense-list');notes.append(node('h4','',t('usageNotes')));
    entry.post_test_usage_notes.forEach(item=>notes.append(node('p','context-notice',item.note_en)));
    panel.append(notes);
  }
  const details=node('details','run-details');details.append(node('summary','',t('info')));
  const facts=node('dl');[[t('run'),data.run.run_id],[t('model'),data.run.model],[t('context'),data.run.num_ctx??'—'],[t('revisionLimit'),data.run.max_revisions??'—']].forEach(([label,value])=>{facts.append(node('dt','',label),node('dd','',value));});
  details.append(facts);panel.append(details);
}

function passageCard(passage,preview=false) {
  const card=node('details','passage-card');card.id='passage-'+passage.passage_id.replaceAll('.','-');
  const summary=node('summary');summary.append(node('span','passage-id',passage.passage_id));
  const excerpt=node('span','passage-preview');markText(excerpt,passage.preview_zh||(passage.zh||'').slice(0,65),state.word);summary.append(excerpt,node('span','expand-symbol','＋'));card.append(summary);
  const content=node('div','passage-content');card.append(content);let loaded=false;const word=state.word;
  function fill(row){
    content.replaceChildren(node('p','passage-label',t('original')));const original=node('p','original-text');markText(original,row.zh,word);
    content.append(original);
    if(state.lang==='en')content.append(node('p','passage-label',t('translation')));
    appendEnglish(content,row.en,'translation-text','showTranslation');
    content.append(node('p','passage-footnote',t('sourceNote')));loaded=true;
  }
  if(!preview)fill(passage);
  card.addEventListener('toggle',async()=>{
    if(card.open&&!loaded){content.replaceChildren(node('p','context-notice',t('loading')));
      try{const response=await api('/api/tools/get_passages',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ids:[passage.passage_id]})});fill(response.passages[0]);}
      catch(error){content.replaceChildren(node('p','context-notice',error.message));}
    }
  });return card;
}
function renderEvidence() {
  $('citedTab').classList.toggle('active',state.view==='cited');$('corpusTab').classList.toggle('active',state.view==='corpus');
  const list=$('evidenceList');list.replaceChildren();
  if(state.view==='corpus'){
    $('evidenceNotice').textContent=t('searchNotice');
    if(!state.search){list.append(node('div','loading-state',t('loading')));return;}
    $('evidenceNotice').textContent+=` ${state.search.total} ${t('matches')}`;
    if(!state.search.items.length)list.append(node('p','context-notice',t('noMatches')));
    state.search.items.forEach(row=>list.append(passageCard(row,true)));return;
  }
  $('evidenceNotice').textContent=t(state.method==='qwen_fixed_retrieval'?'fixedNotice':'citedNotice');
  if(['gpt5_direct','qwen_direct'].includes(state.method)){
    list.append(empty(t('noCitesTitle'),t('noCitesBody'),t('browseButton'),showCorpus));return;
  }
  const passages=state.data?.passages||[];
  if(!passages.length){list.append(empty(t('noEvidence'),'',t('browseButton'),showCorpus));return;}
  passages.forEach(row=>list.append(passageCard(row)));
  if(state.data.unresolved_evidence_ids?.length)list.append(node('p','context-notice',t('unresolved')+state.data.unresolved_evidence_ids.join(', ')));
}
async function showCorpus() {
  state.view='corpus';renderEvidence();const word=state.word;
  try{const result=await api('/api/tools/search_corpus?'+params({word,limit:8}));if(state.word===word){state.search=result;renderEvidence();}}
  catch(error){showError(error.message);}
}

function renderTrace() {
  const container=$('traceContent');container.replaceChildren();
  if(!state.trace?.available){
    container.append(empty(t('noTraceTitle'),t('noTraceBody')));return;
  }
  const trace=state.trace,calls=trace.model_calls||[];
  const totalTime=calls.reduce((sum,call)=>sum+(Number(call.duration_ns)||0),0)/1e9;
  const stats=node('div','trace-stats');
  [[calls.length,t('calls')],[(trace.final_seen_passage_ids||[]).length,t('fullChapters')],[totalTime?totalTime.toFixed(1):'—',t('seconds')]].forEach(([value,label])=>{const stat=node('div');stat.append(node('strong','',value),node('span','',label));stats.append(stat);});container.append(stats);
  const timeline=node('div','timeline');
  calls.forEach((call,index)=>{
    const step=node('article','timeline-step');step.append(node('h3','',index===0?t('draft'):`${t('revision')} ${index}`));
    const seen=call.seen_passage_ids||[],fetched=call.selected_next_ids||[];
    const reason=state.lang==='zh'?`本次已查看${seen.length}个完整章节，随后补取${fetched.length}个新章节。`:`Viewed ${seen.length} complete chapters; fetched ${fetched.length} additional chapter(s) after this step.`;
    step.append(node('p','timeline-reason',reason||''));
    const ids=node('div','trace-ids');seen.forEach(id=>ids.append(node('span','',id)));step.append(ids);
    step.append(node('p','trace-meta',`${t('tokens')}: ${call.prompt_tokens??'—'} / ${call.generated_tokens??'—'}${fetched.length?' · '+t('fetched')+': '+fetched.join(', '):''}`));
    if(call.senses?.length){const draft=node('details','draft-details');draft.append(node('summary','',`${t('draftSenses')} (${call.senses.length})`));call.senses.forEach(sense=>{draft.append(node('p','',sense.definition_zh||''));appendEnglish(draft,sense.definition_en);});step.append(draft);}
    if(call.decision_reason_zh){const raw=node('details','draft-details');raw.append(node('summary','',t('recordedReason')),node('p','',call.decision_reason_zh));step.append(raw);}
    timeline.append(step);
  });container.append(timeline,node('p','stop-reason',`${t('stop')}: ${t(trace.stop_reason||'—')}`));
}

async function loadEntry(candidate=state.word) {
  const request=++state.request;showError('');renderControls();
  // Keep the previous entry in place while loading so the page does not jump.
  $('entryPanel').setAttribute('aria-busy','true');
  try{
    const data=await api('/api/entry?'+params({word:candidate,experiment:state.experiment,method:state.method,run_id:state.run}));
    if(request!==state.request)return;
    state.data=data;state.word=data.word;state.run=data.run?.id||'';state.trace=null;state.search=null;
    renderControls();renderEntry();renderEvidence();renderTrace();
    if(state.method.startsWith('qwen_agent')&&data.status==='ready'){
      const trace=await api('/api/trace?'+params({word:state.word,experiment:state.experiment,method:state.method,run_id:state.run}));
      if(request!==state.request)return;state.trace=trace;renderTrace();
    }
    if(state.view==='corpus')showCorpus();
  }catch(error){if(request===state.request){showError(error.message);if(state.data)state.word=state.data.word;renderControls();renderEntry();$('error').scrollIntoView({block:'center'});}}
  finally{if(request===state.request)$('entryPanel').removeAttribute('aria-busy');}
}
async function refresh() {
  $('refresh').disabled=true;
  try{
    state.catalog=await api('/api/catalog');
    if(!availableMethods().some(method=>method.id===state.method))state.method='qwen_agent_1rev';
    if(!words().includes(state.word))state.word=words()[0];
    state.run='';
    await loadEntry();
  }
  catch(error){showError(error.message);}
  finally{$('refresh').disabled=false;}
}
$('lookupForm').addEventListener('submit',event=>{event.preventDefault();const word=$('wordInput').value.trim();if(word){state.run='';loadEntry(word).then(()=>{if($('error').hidden)scrollToStep('stepMethod');});}});
$('runSelect').addEventListener('change',()=>{state.run=$('runSelect').value;loadEntry();});
$('refresh').onclick=refresh;
$('quickWord').addEventListener('change',()=>chooseWord($('quickWord').value,'stepEntry'));
$('quickMethod').addEventListener('change',()=>chooseMethod($('quickMethod').value,'stepEntry'));
// The quick bar appears once the character grid and method cards have scrolled away.
const updateQuickBar=()=>{$('quickBar').hidden=$('stepMethod').getBoundingClientRect().bottom>64;};
addEventListener('scroll',updateQuickBar,{passive:true});addEventListener('resize',updateQuickBar);
$('citedTab').onclick=()=>{state.view='cited';renderEvidence();};$('corpusTab').onclick=showCorpus;
$('language').onclick=event=>{
  event.preventDefault();state.lang=state.lang==='en'?'zh':'en';
  const url=new URL(location.href);url.searchParams.set('lang',state.lang);history.replaceState(null,'',url);
  renderStrings();if(state.catalog){renderControls();renderEntry();renderEvidence();renderTrace();}
};
renderStrings();refresh();
