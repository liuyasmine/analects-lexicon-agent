const copy = {
  en: {
    welcome:'Welcome to the Analects Lexicon Agent',title:'Classical Chinese–English Lexicon',subtitle:'A lexicon-construction project focused on The Analects, a Classical Chinese text compiled more than 2,000 years ago. Explore saved entries, their source passages and the Agent’s revision history.',
    pageTitle:'Classical Chinese–English Lexicon · The Analects',brand:'Analects',brandSub:'LEXICON AGENT',refresh:'Refresh runs',api:'Tool API ↗',apiDocs:'API docs ↗',sourceName:'James Legge',observability:'AGENT PROCESS',projectName:'Analects Lexicon Agent',
    readOnly:'Read-only · No model calls',experiment:'Experiment',targets:'target characters',chapters:'construction chapters',dataNote:'View human evaluation ↓',
    browse:'Choose a character',inputLabel:'Enter one simplified or traditional target character',selectionNote:'30 characters sampled from 73 candidates by chapter-frequency group. Meanings still require review.',
    whyCompare:'One character. Four construction methods plus a separate curated resource.',comparisonNote:'The post-test human-curated lexicon is not a fifth held-out experiment. Switching entries makes no model calls.',
    run:'Saved run',loading:'Reading saved artifacts…',evidenceEyebrow:'SOURCE & CONTEXT',evidence:'Evidence & construction corpus',cited:'Recorded context',corpus:'Browse construction examples',
    trace:'Retrieval & revision trace',footer:'Published translations provide chapter context, not verified word alignment. Model outputs are not human-verified entries.',
    formal:'Main Experiment (30 Characters)',pilot:'Pilot Experiment (2 Characters: 道, 信)',placeholder:'One character, e.g. 问',query:'Look up',notRun:'Not run yet',saved:'saved',noRun:'No saved run',
    autoRun:'Latest saved run containing this character',senses:'senses',reviewed:'Recorded review status',curated:'Partially human-curated after test',senseLabel:'Original model sense',addedSense:'Human-added after test',revisedSense:'Human-revised after test',usageNotes:'Post-test usage notes',export:'Export JSON',
    info:'Experiment details',model:'Model',context:'Requested context window',revisionLimit:'Maximum revisions',pendingTitle:'No saved result for this method yet',
    pendingBody:'You can inspect another method now. When a batch finishes, use “Refresh runs” to read its saved entries.',
    notSavedTitle:'This run has not saved this character',notSavedBody:'The directory may contain only part of a batch. Choose another run, or refresh after the batch finishes.',
    noSenses:'This run proposed no senses. The empty list is the actual output, not human confirmation that no other use exists.',
    noCitesTitle:'Direct generation used no retrieved examples',noCitesBody:'This entry was generated without corpus context. Construction-set browsing is separate and must not be presented as evidence used by this run.',
    browseButton:'Browse construction examples',citedNotice:'These are recorded model citations or retrieval context. A valid chapter ID is not independent semantic verification.',
    fixedNotice:'These chapters formed the fixed retrieval context. They are not individually aligned to each generated sense.',
    searchNotice:'Keyword search reads the construction set only. A match here does not mean this entry used the chapter.',matches:'matching construction chapters',
    noMatches:'No construction chapter matches this character.',original:'COMPLETE CHINESE CHAPTER',translation:'JAMES LEGGE · COMPLETE CHAPTER',sourceNote:'Original source preserved. Chapter alignment does not certify semantic accuracy.',
    noEvidence:'No displayable citations were saved for this entry.',noTraceTitle:'No Agent trace to display here',
    noTraceBody:'Direct and fixed retrieval do not have an iterative Agent trace. Saved Agent steps appear here after those methods run.',
    pendingTrace:'No main-experiment Agent result is saved yet. Real 道/信 pilot traces are available for demonstration.',pilotTrace:'Inspect the earlier 道 Agent trace',
    calls:'model calls',fullChapters:'full chapters viewed',seconds:'recorded model seconds',draft:'Initial draft',revision:'Revision',
    viewed:'Viewed',fetched:'Newly fetched chapters',draftSenses:'Inspect this step’s senses',tokens:'Input / output tokens',recordedReason:'Original decision note (Chinese)',
    stop:'Stop reason',revision_limit_reached:'Revision limit reached',no_more_search_requested:'No further search requested',no_novel_passage_requested:'No novel passage requested',
    traceMissing:'The entry is saved, but its matching trace file was not found.',pilotSelection:'Original two-character pilot entries and traces, kept separate from the main 30-character experiment.',
    showEnglish:'Show English definition',showTranslation:'Show Legge’s English translation',savedTrace:'Saved trace',unresolved:'Unresolved IDs: ',
    pilotHistory:'Historical pilot record',pilotHistoryNote:'The two-revision setting is retained here as a development record. It is not a fifth main method and does not need to be rerun for the 30-character experiment.',
  },
  zh: {
    welcome:'欢迎使用《论语》词典构建助手',title:'古汉语—英语双语词典',subtitle:'以两千多年前逐步编集的《论语》为语料，展示词条、原文依据和智能体的修订过程。',
    pageTitle:'古汉语—英语双语词典 · 论语',brand:'论语',brandSub:'词典构建助手',refresh:'刷新结果',api:'工具接口 ↗',apiDocs:'接口说明 ↗',sourceName:'理雅各',observability:'智能体构建过程',projectName:'论语词典构建助手',
    readOnly:'只读查看 · 不调用模型',experiment:'实验范围',targets:'个目标字',chapters:'个构建集章节',dataNote:'查看人工评测 ↓',
    browse:'选择目标字',inputLabel:'输入一个简体或繁体目标字',selectionNote:'从73个候选字中，按构建集章频分组抽取30字。词义仍需人工核查。',
    whyCompare:'同一个字，四种构建方法及单独的人工修订词典',comparisonNote:'测试后人工修订版不是第五个留出测试实验；切换词条不会调用模型。',
    run:'运行记录',loading:'正在读取已保存结果……',evidenceEyebrow:'来源与上下文',evidence:'证据与构建集',cited:'本次词条的上下文',corpus:'浏览构建集用例',
    trace:'检索与修订过程',footer:'理雅各译文提供整章上下文，不是已核验的逐词对齐。模型输出不等于人工确认。',
    formal:'主实验（30字）',pilot:'预实验（2字：道、信）',placeholder:'输入单字，例如“问”',query:'查询',notRun:'待运行',saved:'已保存',noRun:'尚无运行记录',
    autoRun:'最近包含该字的已保存记录',senses:'个义项',reviewed:'已有复核状态记录',curated:'测试后部分人工修订',senseLabel:'原模型义项',addedSense:'测试后人工新增',revisedSense:'测试后人工修改',usageNotes:'测试后用法说明',export:'导出词条文件',
    info:'实验信息',model:'模型',context:'请求的上下文长度',revisionLimit:'最多修订次数',pendingTitle:'该方法尚无已保存结果',
    pendingBody:'可以先查看其他方法。批量运行完成后，点击“刷新结果”读取新词条。',
    notSavedTitle:'本次运行尚未保存该字',notSavedBody:'当前目录可能只包含部分结果。请选择其他运行记录，或在运行结束后刷新。',
    noSenses:'本次运行没有提出义项。这是模型实际返回的空列表，并不表示人工确认该字没有其他用法。',
    noCitesTitle:'直接生成没有使用检索例句',noCitesBody:'该词条由模型直接生成。另行浏览构建集，不代表本次生成使用过这些章节。',
    browseButton:'浏览构建集用例',citedNotice:'以下是模型记录的引用或检索上下文。章号有效，不等于义项已获得独立的语义验证。',
    fixedNotice:'这些章节是本次固定检索提供的上下文，没有逐义项对应关系，不能据此认定每个定义都有支持。',
    searchNotice:'关键词检索只读取构建集。这里找到的章节不一定被当前词条使用。',matches:'个构建集章节命中',
    noMatches:'构建集中没有找到该字。',original:'古文整章',translation:'理雅各 · 整章英译',sourceNote:'保留源文本；章节对齐并不等于语义已经核验。',
    noEvidence:'该词条没有保存可展示的引用。',noTraceTitle:'当前没有可展示的智能体轨迹',
    noTraceBody:'直接生成和固定检索没有迭代修订轨迹。智能体方法运行后可在这里查看实际步骤。',
    pendingTrace:'主实验的智能体结果尚未保存。可以查看预实验中“道、信”的真实轨迹。',pilotTrace:'查看预实验中“道”的智能体轨迹',
    calls:'次模型调用',fullChapters:'个已查看完整章节',seconds:'秒模型记录耗时',draft:'初次拟定义项',revision:'修订',
    viewed:'已查看',fetched:'补取章节',draftSenses:'查看本次义项',tokens:'输入／输出词元数',recordedReason:'原始决策说明',
    stop:'停止原因',revision_limit_reached:'达到修订上限',no_more_search_requested:'模型未要求继续检索',no_novel_passage_requested:'没有新的可读取章节',
    traceMissing:'词条已保存，但没有找到对应轨迹文件。',pilotSelection:'保留道、信两字预实验的原始结果与轨迹，与30字主实验分开。',
    showEnglish:'查看英文释义',showTranslation:'查看理雅各英文译文',savedTrace:'已保存轨迹',unresolved:'未找到的章号：',
    pilotHistory:'预实验历史记录',pilotHistoryNote:'最多修订2次仅保留为开发过程记录，不是正式比较的第五种方法，30字主实验不用重跑。',
  },
};
// The root page defaults to English; an explicit URL selects the Chinese interface.
const state = {lang:new URLSearchParams(location.search).get('lang')==='zh'?'zh':'en',catalog:null,experiment:'main_30_chars',method:'qwen_direct',word:'而',run:'',data:null,trace:null,view:'cited',search:null,request:0};
const $ = id => document.getElementById(id);
const t = key => copy[state.lang][key] || key;
const node = (tag, cls, text) => {const element=document.createElement(tag);if(cls)element.className=cls;if(text!==undefined&&text!==null)element.textContent=String(text);return element;};
const params = object => new URLSearchParams(Object.entries(object).filter(([,value])=>value!==''&&value!==null&&value!==undefined));

async function api(path, options) {
  const response=await fetch(path,options);
  const data=await response.json();
  if(!response.ok){
    const message=typeof data.detail==='string'?data.detail:JSON.stringify(data.detail);
    const errors={'Unknown experiment.':'未知实验。','Enter one Chinese character.':'请输入一个汉字。','This character is not included in the selected experiment.':'本次实验未收录该字。','The selected run is not available for this method.':'该方法没有此运行记录。','This method is not available in the selected experiment.':'当前实验不使用此方法。','Unknown method.':'未知方法。','Request at most eight chapters at a time.':'一次最多读取八章。','Only construction-set chapter IDs are accepted.':'只能读取构建集章节。'};
    throw new Error(state.lang==='zh'?(errors[message]||'读取失败，请稍后刷新重试。'):message);
  }
  return data;
}
function showError(message) {$('error').textContent=message||'';$('error').hidden=!message;}
function words() {return state.catalog?.experiments.find(item=>item.id===state.experiment)?.words || [];}
function runs() {return (state.catalog?.runs||[]).filter(run=>run.experiment===state.experiment&&run.method===state.method);}
function availableMethods() {return [...(state.catalog?.methods||[]),...(state.experiment==='pilot_2_chars'?(state.catalog?.pilot_methods||[]):(state.catalog?.curated_methods||[]))];}

function methodButton(method) {
  const methodRuns=state.catalog.runs.filter(run=>run.experiment===state.experiment&&run.method===method.id);
  const saved=new Set(methodRuns.flatMap(run=>run.saved_words).filter(word=>words().includes(word)));
  const button=node('button','method-button'+(state.method===method.id?' active':''));button.type='button';
  button.setAttribute('aria-pressed',String(state.method===method.id));
  const title=node('span','method-title');
  if(method.short)title.append(node('small','',method.short));
  title.append(document.createTextNode(method[state.lang]||method.en));
  button.append(title,node('span','method-status',methodRuns.length?`${saved.size}/${words().length} ${t('saved')}`:t('notRun')));
  button.onclick=()=>{state.method=method.id;state.run='';loadEntry();};
  return button;
}

function renderStrings() {
  document.documentElement.lang=state.lang==='zh'?'zh-CN':'en';
  document.title=t('pageTitle');
  document.querySelectorAll('[data-i18n]').forEach(element=>{element.textContent=t(element.dataset.i18n);});
  $('wordInput').placeholder=t('placeholder');$('searchButton').setAttribute('aria-label',t('query'));
  $('experiment').options[0].textContent=t('formal');$('experiment').options[1].textContent=t('pilot');
  $('language').textContent=state.lang==='en'?'中文':'English';
  $('language').lang=state.lang==='en'?'zh-CN':'en';
  $('language').href=state.lang==='en'?'?lang=zh':'?lang=en';
  $('language').setAttribute('aria-label',state.lang==='en'?'Switch to Chinese':'切换到英文');
  $('wordGrid').setAttribute('aria-label',t('browse'));
  $('methodTabs').setAttribute('aria-label',t('whyCompare'));
  $('runSelect').setAttribute('aria-label',t('run'));
  showError('');
}
function renderControls() {
  renderEvaluation();
  $('experiment').value=state.experiment;
  $('targetCount').textContent=words().length;$('gridCount').textContent=words().length;
  $('chapterCount').textContent=state.catalog.discovery_chapters;
  $('selectionNote').textContent=t(state.experiment==='pilot_2_chars'?'pilotSelection':'selectionNote');
  $('wordGrid').replaceChildren();
  words().forEach(word=>{
    const button=node('button','word-chip'+(word===state.word?' active':''),word);button.type='button';
    button.setAttribute('aria-pressed',String(word===state.word));
    button.onclick=()=>{state.word=word;state.run='';state.search=null;loadEntry();};$('wordGrid').append(button);
  });
  $('methodTabs').replaceChildren();
  state.catalog.methods.forEach(method=>$('methodTabs').append(methodButton(method)));
  if(state.experiment==='main_30_chars'){
    (state.catalog.curated_methods||[]).forEach(method=>$('methodTabs').append(methodButton(method)));
  }
  $('pilotHistory').hidden=state.experiment!=='pilot_2_chars';
  $('pilotHistoryMethods').replaceChildren();
  if(state.experiment==='pilot_2_chars'){
    (state.catalog.pilot_methods||[]).forEach(method=>$('pilotHistoryMethods').append(methodButton(method)));
  }
  $('runSelect').replaceChildren();
  const available=runs();
  if(!available.length){$('runSelect').append(new Option(t('noRun'),''));$('runSelect').disabled=true;}
  else{available.forEach(run=>$('runSelect').append(new Option(`${run.run_id} · ${run.saved_count}/${run.planned_count}`,run.id)));$('runSelect').disabled=false;if(state.run)$('runSelect').value=state.run;}
  $('runHint').textContent=available.length?t('autoRun'):'';
}
function empty(title,body,buttonText,onClick) {
  const element=node('div','empty-state');element.append(node('span','empty-symbol','◇'),node('h3','',title),node('p','',body));
  if(buttonText){const button=node('button','small-button',buttonText);button.type='button';button.onclick=onClick;element.append(button);}
  return element;
}
function markText(element,text,word) {
  String(text||'').split(word).forEach((part,index)=>{if(index)element.append(node('mark','',word));element.append(document.createTextNode(part));});
}
function methodName() {return availableMethods().find(method=>method.id===state.method)?.[state.lang]||state.method;}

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


$('evaluationLink').onclick=()=>{$('evaluation').open=true;};
function renderEvaluation(){
  const panel=$('evaluation');
  const scores=state.scores;
  panel.hidden=state.experiment!=='main_30_chars'||!scores?.overall.length||!scores.rows.length;
  $('evaluationLink').hidden=panel.hidden;
  if(panel.hidden)return;
  const zh=state.lang==='zh', methods=state.catalog.methods;
  const overall=scores.overall;
  const first=overall[0];
  const summary=$('evalSummary');
  summary.replaceChildren(document.createTextNode(zh?'人工评测结果':'Human evaluation'),
    node('span','',zh?`${first.evaluated_words} 个字 · ${first.test_occurrences} 个测试词例`:`${first.evaluated_words} characters · ${first.test_occurrences} test occurrences`));
  const body=$('evalBody');
  body.replaceChildren();
  function table(headers,rows){
    const wrapper=node('div','scroll'),table=node('table'),head=table.createTHead().insertRow();
    headers.forEach(label=>{const cell=node('th','',label);cell.scope='col';head.append(cell);});
    const tbody=table.createTBody();
    for(const row of rows){
      const tr=tbody.insertRow();
      row.forEach((value,i)=>{
        const cell=node(i?'td':'th',value==='N/A'?'na':'',value);
        if(!i)cell.scope='row';
        tr.append(cell);
      });
    }
    wrapper.append(table);
    body.append(wrapper);
    return table;
  }
  const main=table(zh?['方法','准确覆盖率','2 分','1 分','0 分','总分']:['Method','Exact coverage','Score 2','Score 1','Score 0','Total points'],
    methods.map(m=>{
      const r=overall.find(x=>x.method===m.id);
      if(!r)return [m.short+' · '+m[state.lang],'—','—','—','—','—'];
      return [m.short+' · '+m[state.lang],(100*r.exact_coverage).toFixed(1)+'%',r.score_2,r.score_1,r.score_0,r.total_points+'/'+r.max_points];
    }));
  for(const col of [1,5]){
    const cells=Array.from(main.tBodies[0].rows,row=>row.cells[col]);
    const max=Math.max(...cells.map(c=>parseFloat(c.textContent)));
    cells.filter(c=>parseFloat(c.textContent)===max).forEach(c=>c.classList.add('best'));
  }
  body.append(node('p','',zh?'2 分表示准确覆盖，1 分表示部分覆盖，0 分表示缺失或错误。这里只评估四组原始词典。':'2 = exact match, 1 = partial match, 0 = missing or incorrect. Scores apply to the four original lexicons before human curation.'));
  body.append(node('h3','',zh?'逐字得分':'Scores by character'));
  body.append(node('p','',zh?'「舉」和「多」在测试集中没有出现，因此没有分数（N/A）。':'舉 and 多 did not occur in the test set, so neither received a score (N/A).'));
  const byWord=table([zh?'目标字':'Character',zh?'测试词例':'Test occurrences',...methods.map(m=>m.short)],
    words().map(w=>{
      const rows=scores.rows.filter(r=>r.word===w);
      return [w,rows[0]?.test_occurrences||'—',...methods.map(m=>{
        const r=rows.find(x=>x.method===m.id);
        return r?.max_points?r.total_points+'/'+r.max_points:'N/A';
      })];
    }));
  for(const tr of byWord.tBodies[0].rows){
    tr.cells[0].classList.add('char');
    if(tr.cells[0].textContent===state.word)tr.classList.add('selected');
  }
}

function renderEntry() {
  const panel=$('entryPanel');panel.replaceChildren();const data=state.data;
  if(!data){panel.append(node('div','loading-state',t('loading')));return;}
  if(data.status!=='ready'){panel.append(empty(t(data.status==='not_saved'?'notSavedTitle':'pendingTitle'),t(data.status==='not_saved'?'notSavedBody':'pendingBody')));return;}
  const entry=data.entry,senses=entry.senses||[];
  const header=node('div','entry-header');header.append(node('div','entry-character',data.word));
  const title=node('div','entry-title');title.append(node('h2','',`${senses.length} ${t('senses')}`));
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
    const notes=node('section','sense-list');notes.append(node('h3','',t('usageNotes')));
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
  const container=$('traceContent');container.replaceChildren();$('traceBadge').textContent=state.trace?.available?t('savedTrace'):'';$('traceBadge').hidden=!state.trace?.available;
  if(!state.trace?.available){
    const main=state.experiment==='main_30_chars';
    const pending=main&&state.method.startsWith('qwen_agent');
    container.append(empty(t('noTraceTitle'),t(pending?'pendingTrace':'noTraceBody'),main?t('pilotTrace'):null,main?()=>{
      state.experiment='pilot_2_chars';state.method='qwen_agent_1rev';state.word='道';state.run='';state.search=null;loadEntry();
    }:null));return;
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
  $('entryPanel').replaceChildren(node('div','loading-state',t('loading')));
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
  }catch(error){if(request===state.request){showError(error.message);renderEntry();}}
}
async function refresh() {
  $('refresh').disabled=true;
  try{
    state.catalog=await api('/api/catalog');
    state.scores=await api('/api/evaluation').catch(()=>null);
    if(!availableMethods().some(method=>method.id===state.method))state.method='qwen_direct';
    if(!words().includes(state.word))state.word=words()[0];
    state.run='';
    await loadEntry();
  }
  catch(error){showError(error.message);}
  finally{$('refresh').disabled=false;}
}
$('lookupForm').addEventListener('submit',event=>{event.preventDefault();const word=$('wordInput').value.trim();if(word){state.run='';loadEntry(word);}});
$('experiment').addEventListener('change',()=>{state.experiment=$('experiment').value;if(!availableMethods().some(method=>method.id===state.method))state.method='qwen_direct';state.word=words()[0];state.run='';state.search=null;loadEntry();});
$('runSelect').addEventListener('change',()=>{state.run=$('runSelect').value;loadEntry();});
$('refresh').onclick=refresh;
$('citedTab').onclick=()=>{state.view='cited';renderEvidence();};$('corpusTab').onclick=showCorpus;
$('language').onclick=event=>{
  event.preventDefault();state.lang=state.lang==='en'?'zh':'en';
  const url=new URL(location.href);url.searchParams.set('lang',state.lang);history.replaceState(null,'',url);
  renderStrings();if(state.catalog){renderControls();renderEntry();renderEvidence();renderTrace();}
};
renderStrings();refresh();
