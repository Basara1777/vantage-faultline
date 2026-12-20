const $=id=>document.getElementById(id)
const esc=v=>String(v).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]))
const num=n=>n==null?'—':n.toLocaleString('en-US')
const ms=n=>n==null?'—':num(n)+' ms'
const secs=t=>t==null?'—':(t/1000).toFixed(3)+'s'
const cap=s=>esc(s.replaceAll('-',' ').replaceAll('_',' ').replace(/\b\w/g,l=>l.toUpperCase()))
const pad=n=>String(n).padStart(2,'0')
const rnd=r=>'S'+(r.series+1)+' · Round '+pad(r.round)
const modes={fixed:'Fixed',min_shift:'Min-Shift',rigid_follow:'Rigid Follow',relaxed:'Relaxed'}
const paths={
 network:'M5 8V5h5v5H5zM14 15h5v5h-5zM5 10v7h9M16 15V7h-6',
 chart:'M3 3v18h18M6 16h4v-5h5V7h6',grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 folder:'M2 7V4h7l3 3h9v4M2 7v12h17l3-9H6L2 19',
 notes:'M15 4H4v16h16V10M18 2l4 4L12 16l-5 1 1-5zM15 5l4 4',
 help:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M9 9a3 3 0 1 1 5 2l-2 2v1M12 17h.01',
 x:'M6 6l12 12M6 18 18 6',down:'M5 9l7 7 7-7',next:'M9 5l7 7-7 7',
 reset:'M3 10a9 9 0 1 1 1 7M3 4v6h6',tune:'M3 7h5m5 0h8M3 17h9m5 0h4M13 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0M17 17a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0',
 fixed:'M5 3v18M19 3v18M8 12h8',min_shift:'M3 6h10l-3-3m3 3-3 3M6 15h15l-4-4m4 4-4 4',
 rigid_follow:'M3 7h18l-3-3m3 3-3 3M3 17h18l-3-3m3 3-3 3',relaxed:'M3 6h4l10 12h4M18 15l3 3-3 3M3 18h4l3-4m4-4 3-4h4m-3-3 3 3-3 3',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 15v2',
 copy:'M8 8h12v13H8zM4 16H3V3h12v1',check:'M4 12l5 5L20 6',
 time:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 6v6l4 2',
 compare:'M4 8h16l-4-4M20 16H4l4 4',alert:'M12 3L2 21h20zM12 10v4m0 3v.1',
 target:'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v5m0 12v5M1 12h5m12 0h5M12 12h.01',
 shield:'M12 2l8 4v6q0 6-8 10-8-4-8-10V6zM8 12l3 3 5-6',
 damage:'M13 2L4 14h7l-1 8 10-13h-8z',download:'M12 2v13l-5-5m5 5 5-5M3 16v5h18v-5'
}
const icon=k=>`<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[k]}"/></svg>`
document.querySelectorAll('[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon))
let doc,idx=0,tab='stress',rule,delta,policy,base,match,editing,shifted,toastTimer,generation=0
const reviews=new Map()
const current=()=>doc.cases[idx]
const names=()=>rule.skills.map(cap)
const known=r=>r.times_ms.every(x=>x!==null)&&!gaps(r.times_ms).includes(0)&&rule.observable
const available=r=>known(r)&&margins(rule,r.times_ms)!==null
const options=(list,id)=>list.map(([k,v])=>`<option value="${k}" ${k===id?'selected':''}>${esc(v)}</option>`).join('')
const dataTag=()=>doc.source==='synthetic'?'SYNTHETIC DEMO':'LOCAL LICENSED'
function toast(msg) {
  clearTimeout(toastTimer)
  $('toast').textContent=msg
  $('toast').hidden=false
  toastTimer=setTimeout(()=>$('toast').hidden=true,3300)
}
function modal(title,html) {
  stopReplay()
  $('modalTitle').textContent=title
  $('content').innerHTML=html
  $('modal').showModal()
}
$('close').onclick=()=>$('modal').close()
$('modal').onclick=e=>{if(e.target===$('modal')) $('modal').close()}
$('load').onclick=()=>$('file').click()
$('file').onchange=async e=>{
  const f=e.target.files[0]
  e.target.value=''
  if(!f) return
  const token=++generation
  $('notice').hidden=false
  $('notice').textContent='Checking snapshot locally…'
  try {
    ensure(f.size<=32*1024*1024,'File exceeds the 32 MiB local limit.')
    const raw=await new Promise((resolve,reject)=>{
      const reader=new FileReader()
      reader.onload=()=>resolve(reader.result)
      reader.onerror=()=>reject(Error('Cannot read the selected file.'))
      reader.readAsText(f)
    })
    let incoming
    try { incoming=JSON.parse(raw) } catch {throw Error("Invalid JSON.")}
    await verifySnapshot(incoming)
    if(token!==generation)return
    loadDoc(incoming)
    toast(incoming.cases.length+' cases loaded locally')
  } catch(err) {
    if(token!==generation)return
    $('notice').textContent='Snapshot rejected. '+err.message+' Current case retained.'
  }
}
function loadDoc(d,initial='stress') {
  generation++
  doc=d
  $('notice').hidden=true
  tab=initial
  selectCase(0)
}
function selectCase(i) {
  field=false
  idx=i
  rule=structuredClone(current().rule)
  policy='min_shift'
  delta=doc.shift_ms
  match=null
  base=Math.max(0,current().rounds.findIndex(available))
  editing=shifted=false
  render()
}
function describe(c) {
  return c.label+' · '+c.side+' · '+c.rule.skills.join(' → ')+' · '+c.phase
}
$('choose').onclick=()=>{
  modal("Choose a case",`<input type="search" placeholder="Search team, map or skill" aria-label="Search cases" id="search">
    <div id="list"></div><button class="btn" id="restore">${icon('reset')}Reload built-in demo</button>`)
  function showList() {
    const words=$('search').value.toLowerCase().split(/\s+/)
    $('list').innerHTML=doc.cases.map((c,i)=>words.every(w=>describe(c).toLowerCase().includes(w))?
     `<button data-case="${i}" aria-pressed="${idx===i}"><span>${esc(c.label)}<small>${cap(c.side)} · ${c.rule.skills.map(cap).join(' → ')} · ${cap(c.phase)} · #${i+1}</small></span>${icon(idx===i?'check':'next')}</button>`:'').join('')||'<p>No matching cases.</p>'
  }
  $('search').oninput=showList
  $('list').onclick=e=>{
    const b=e.target.closest('[data-case]')
    if(b){$('modal').close();selectCase(+b.dataset.case)}
  }
  $('restore').onclick=()=>{$('modal').close();loadDoc(demo)}
  showList()
  $('search').focus()
}
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;render()})
$('help').onclick=()=>modal('Reading the workspace',`<p>Scout Brief summarizes two Cloud9 series. The built-in replay uses invented cases. Play the proposed schedule or scrub through casts. Cast origins stay fixed. Select a case from its name. Start with Signal / Cascade, Round 01. Switch from Fixed to Min-Shift to see how much the final cast must move. A paper schedule cannot establish tactical intent.</p>
<h3>Evidence boundaries</h3><p>The first two actions are tested over five seconds. Hits count timing pairs with a complete window. Censored means observation stopped before a follow-up could be confirmed. The timeline ends at 20 seconds or an earlier observation limit.</p>
<p>In What-If Mode only the timing network and comparison change. Exact tests, curves, pairing controls and denominators always describe the imported snapshot.</p>
<h3>Local only</h3><p>Only eligible participants may open licensed snapshots during the licensed period. No upload. Use a trusted offline copy. The rule hash detects inconsistencies, not the origin of a file.</p><p>Review notes stay in this tab until closed or refreshed. Exported notes and VOD pointers may be sensitive. Keep them local. The series index is local to the case, not a video timecode.</p>`)
function hint() {
  const s=current().statistics
  if([s.exposure,s.conditional].some(t=>t.method==='not_computed'))return 'Test withheld · donor limit exceeded'
  if(s.full<4)return 'Too few full windows for screening'
  if(s.hits<4)return 'Below the four-hit screen'
  if(s.series<2)return 'Single series · stability untested'
  return 'Exploratory screen only'
}
function syncMode() {
  $('mode').textContent=editing?'WHAT-IF MODE':''
  $('status').textContent=editing?'Snapshot statistics frozen · 5 s test window':'Snapshot · 5 s test window'
  document.body.classList.toggle('edited',editing)
  $('pinned').innerHTML='<span class="tag">'+dataTag()+'</span><span class="tag">EXPLORATORY</span>'+(editing?'<span class="tag amber">WHAT-IF MODE</span>':'')
  if($('reset'))$('reset').disabled=!editing
  if($('freeze'))$('freeze').textContent=editing?'WHAT-IF MODE · Original p/q, curves and rotation frozen':`Frozen snapshot (+${ms(doc.shift_ms)} stress) · 5 s test window`
}
const sourceObserver=new IntersectionObserver(([entry])=>{
  if(entry.target.isConnected&&!entry.target.closest('[hidden]'))$('pinned').hidden=entry.isIntersecting||entry.boundingClientRect.bottom>0
})
function render() {
  $('toast').hidden=true
  const c=current(), s=c.statistics
  document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.tab===tab))
  stopReplay()
  document.querySelector('.heading').hidden=tab==='brief'
  $('pinned').hidden=true
  sourceObserver.disconnect()
  if(tab==='brief'){
    scoutBrief()
    sourceObserver.observe(document.querySelector('.briefTop .badges'))
    return
  }
  sourceObserver.observe(document.querySelector('.identity .badges'))
  $('source').textContent=dataTag()
  $('caseName').textContent=c.label
  $('scope').innerHTML=`${cap(c.side)} · ${c.rule.scope==='opponent_hypothesis'?'Scouting hypothesis':'Own rule · confirmation flagged'} · ${names().join(' → ')}`
  $('quick').innerHTML=doc===demo?doc.cases.map((item,i)=>i===idx?'':`<button data-quick="${i}">${esc(item.label)} ${icon('next')}</button>`).join(''):''
  $('quick').querySelectorAll('button').forEach(b=>b.onclick=()=>selectCase(+b.dataset.quick))
  $('metrics').innerHTML=['Rounds (n)','Triggers','Full Window','Hits','Censored','Series'].map((v,i)=>
    `<div><small>${v}</small><strong>${num([s.n,s.triggers,s.full,s.hits,s.censored,s.series][i])}</strong></div>`).join('')
  if(tab==='stress') stressView()
  else if(tab==='heat') heatView()
  else evidenceView()
  syncMode()
}


function range(id,label,min,max,value) {
  return `<div class="range"><div class="rangeLabel"><label for="${id}">${label}</label>
   ${id==='budget'?'<input id="useBudget" aria-label="Enable total budget" type="checkbox" '+(rule.total_budget_ms!==null?'checked':'')+'>':''}
   <button data-exact="${id}" title="Enter exact milliseconds" aria-label="Set exact ${id}" id="${id}Value">${ms(value)}</button></div>
   <input type="range" id="${id}" min="${min}" max="${max}" value="${value}" step="1"></div>`
}
function stressView() {
  const chain=rule.skills.length===3
  $('view').innerHTML=`<div class="workspace">
  <aside class="panel controls">
    <div class="row cap"><h2>${icon('tune')}Stress controls</h2><button id="reset" aria-label="Reset to Frozen Snapshot" title="Reset to Frozen Snapshot">${icon('reset')}Reset</button></div>
    <div class="group">
    ${range("delay","Delay "+names().at(-2),0,2000,delta)}
    <div class="presets">${[500,750,1000].map(t=>`<button data-delay="${t}">+${num(t)} ms</button>`).join('')}</div>
    ${range("deadline","Independent deadline",1,Math.max(rule.deadline,20000),rule.deadline)}
    ${chain?range("budget","Total budget",0,Math.max(20000,rule.total_budget_ms??0),rule.total_budget_ms??rule.deadline):''}
    <button class="row inline" id="windows">${icon('time')}Edit timing windows ${icon('next')}</button>
    </div>
    <div class="policies group"><h3>Response policy</h3>
    ${Object.entries(modes).map(([k,v])=>`<button data-policy="${k}">${icon(k)}${v}<span></span></button>`).join('')}</div>
    <div class="group contacts"><h3>Opening sample</h3><div id="counts"></div><div class="warning">${icon('alert')}${hint()}</div><div id="freeze"></div></div>
  </aside>
  <div class="stack">
   <section class="panel network"><div class="row cap"><div class="row diagramTabs"><button id="networkTab">${icon('network')}Timing network</button>
    <button id="fieldTab">${icon('target')}Cast origins</button></div>
    <div class="row meta"><span id="networkRound"></span><strong id="verdict"></strong></div></div>
    <div id="graph"></div><div id="transport"></div>
    <div id="result" aria-live="polite"></div>
   </section>
   <section class="comparison"><div class="row cap"><h2>${icon('compare')}Round comparison</h2>
   <span class="muted" id="compareStatus"></span><button id="openReport" class="btn">${icon('notes')}Coach brief</button></div><div class="pair" id="pair"></div></section>
  </div></div>`
  $('reset').onclick=()=>selectCase(idx)
  for(const key of ['delay','deadline','budget']) if($(key))$(key).oninput=()=>{
    if(key==='delay')delta=+$(key).value
    if(key==='deadline') rule.deadline=+$(key).value
    if(key==='budget') rule.total_budget_ms=+$(key).value
    change()
  }
  if(chain)$('useBudget').onchange=()=>{rule.total_budget_ms=$('useBudget').checked?+$('budget').value:null;change()}
  document.querySelectorAll('[data-exact]').forEach(b=>b.onclick=()=>{
    const el=$(b.dataset.exact)
    modal('Set exact timing',`<form id="precision"><label>${el.labels[0].innerHTML} (ms)
      <input id="milliseconds" type="number" step="1" min="${el.min}" max="${el.max}" required value="${el.value}"></label>
      <button class="primary">Apply timing</button></form>`)
    $('milliseconds').select()
    $('precision').onsubmit=e=>{
      e.preventDefault()
      el.value=$('milliseconds').value
      $('modal').close()
      el.oninput()
    }
  })
  document.querySelectorAll('[data-delay]').forEach(b=>b.onclick=()=>{
    $('delay').value=b.dataset.delay
    $('delay').oninput()
  })
  document.querySelectorAll('[data-policy]').forEach(b=>b.onclick=()=>{policy=b.dataset.policy;change()})
  $('windows').onclick=()=>{
    modal("Timing windows",`<p>Adjacent cast gaps in milliseconds. Changes affect the scenario only. Exact tests retain the original 5 s window.</p>
    <form id="edit">${rule.windows.map(([l,h],i)=>`<h3>${names()[i]} → ${names()[i+1]}</h3><div class="row inputs">
    <label>Minimum<input required type="number" id="lo${i}" min="1" max="20000" value="${l}"></label>
    <label>Maximum<input required type="number" id="hi${i}" min="1" max="20000" value="${h}"></label></div>`).join('')}
    <p id="windowError" role="alert"></p><button class="primary">Apply windows</button></form>`)
    $('edit').onsubmit=e=>{
      e.preventDefault()
      const w=rule.windows.map((_,i)=>[+$('lo'+i).value,+$('hi'+i).value])
      if(w.some(([l,h])=>l>h)){$('windowError').textContent="Minimum cannot exceed maximum.";return}
      rule.windows=w
      $('modal').close()
      change()
    }
  }
  update()
}
function change() {editing=true; match=null; syncMode(); update()}
function update() {
  for(const key of ['delay','deadline','budget']) {
    const el=$(key)
    if(!el)continue
    el.disabled=key==='budget'&&rule.total_budget_ms===null
    $(key+'Value').disabled=el.disabled
    $(key+'Value').textContent=el.disabled?'Off':(key==='delay'?'+':'')+ms(+el.value)
    el.style.setProperty('--fill',100*(el.value-el.min)/(el.max-el.min)+'%')
  }
  document.querySelectorAll('[data-delay]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.delay===delta))
  const rows=current().rounds, r=rows[base]
  const pool=rows.filter(available)
  const totals={feasible:0,conflict:0,unknown:0}
  const run=(row,m)=>stress(rule,row.times_ms,m,delta,row.limit_ms)
  pool.forEach(x=>totals[run(x,policy).status]++)
  $('counts').innerHTML=`<div class="row tally">${Object.entries(totals).map(([k,v])=>`<div class="${k}"><b>${v}</b>${cap(k)}</div>`).join('')}</div>
    <small>${pool.length} eligible of ${rows.length} triggers · Unknown if outside horizon</small>`
  const ok=r&&available(r)
  document.querySelectorAll('[data-policy]').forEach(b=>{
    const k=b.dataset.policy, result=ok?run(r,k).status:'unknown'
    b.setAttribute('aria-pressed',policy===k)
    b.querySelector('span').className=result
    b.querySelector('span').innerHTML=`<i></i>${cap(result)}`
  })
  const o=ok?run(r,policy):null, state=o?.status??'unknown'
  $('networkRound').textContent=r?rnd(r):'No trigger'
  $('verdict').className=state
  $('verdict').innerHTML=`${icon(state==='feasible'?'check':state==='conflict'?'x':'help')}${cap(state)}`
  drawReplay(r,o)
  $('openReport').onclick=()=>report(r,o)
  const slack=ok?margins(rule,r.times_ms):null, min=ok?run(r,'min_shift'):null
  $('result').innerHTML=`<div class="explain ${state}">${icon(state==='feasible'?'check':'alert')}<span>${explain(r,o)}</span></div>
    <div class="slacks">${[['Minimum shift',min?.min_shift_ms],['Fixed slack',slack?.fixed_slack_ms],['Adaptive max delay',slack?.adaptive_max_delta_ms]].map(([k,v],i)=>
     `<div title="${i?'Latest allowed delay for the perturbed cast':'Earliest last-cast adjustment under Min-Shift, across policies'}"><small>${k}</small><b id="slack${i}">${v==null?'—':num(v)+' <em>ms</em>'}</b></div>`).join('')}</div>`
  compare(o)
}
function explain(r,o) {
  if(!r)return "No observed baseline. Select another case."
  if(!o)return !known(r)?"Incomplete or tied observations. No simulation available.":"This baseline falls outside the current rule. Select another round or reset."
  const t=r.times_ms, [l,h]=rule.windows.at(-1), prev=t.at(-2)+delta
  const last=names().at(-1), mid=names().at(-2), tail=o.proposed_ms.at(-1)
  if(o.status==='unknown')return `Outside the observation horizon. The paper schedule is ${o.rule_status}.`
  if(t.length===3 && prev-t[0]>rule.windows[0][1])return `${mid} exceeds the first window by ${ms(prev-t[0]-rule.windows[0][1])}.`
  if(o.status==='conflict') {
    if(prev>rule.deadline)return `${mid} misses the independent deadline by ${ms(prev-rule.deadline)}.`
    if(tail!==null && tail-prev<(policy==='relaxed'?Math.min(-rule.relaxed_ms,l):l))
      return `${last} would occur ${ms((policy==='relaxed'?Math.min(-rule.relaxed_ms,l):l)-(tail-prev))} too early for the final window.`
    const need=tail??Math.max(t.at(-1),prev+l)
    if(rule.total_budget_ms!==null&&need>t[0]+rule.total_budget_ms)
      return `The chain needs ${ms(need-t[0])}. The total budget is ${ms(rule.total_budget_ms)}.`
    if(need>rule.deadline)return `${last} would miss the deadline by ${ms(need-rule.deadline)}.`
    return `The final gap exceeds the ${ms(h)} window.`
  }
  if(policy==='min_shift' && o.min_shift_ms) return `Delay ${last} by <b>${ms(o.min_shift_ms)}</b> to keep it ${ms(tail-prev)} after ${mid}.`
  if(policy==='rigid_follow')return `Both actions move by ${ms(delta)}, preserving their original gap.`
  if(policy==='relaxed')return `${last} stays fixed. The final gap may fall to ${ms(Math.min(-rule.relaxed_ms,l))}.`
  return `${last} can stay at ${secs(tail)} within the current windows.`
}
function glyph(i) {
  return [`<circle r="14"/><circle r="7"/><path d="M-21 0h11M21 0H10M0-21v11M0 21V10M0 0l14-14"/><circle r="2" fill="currentColor"/>`,
    `<path d="M-17 12Q-24-4-10-14Q-1-21 12-14Q-2-15-8-3M17-12Q24 4 10 14Q1 21-12 14Q2 15 8 3M-17 12Q-5 15 2 4L9-5Q13-10 17-12M-17 12Q-13 9-8 3L-3-4Q3-14 14-13"/>`,
    `<path fill="currentColor" stroke="none" d="M-20-15h10L3 0l-13 15h-10L-7 0ZM-3-15H7L20 0 7 15H-3L10 0Z"/>`][i]
}
function networkGraph(r,o) {
  const t=r.times_ms, after=o?.proposed_ms??t, label=names()
  const pos=t.length===3?[14,50,86]:[22,78]
  return `<div class="board">${t.map((v,i)=>{
    const proposed=after[i], change=proposed==null||v==null?0:proposed-v
    const color=i===0?'blue':i===t.length-2?'amber':'green'
    const d=gaps(after)[i], [lo,hi]=rule.windows[i]||[]
    const bad=d!=null&&(d>hi||d<(policy==='relaxed'&&i===t.length-2?Math.min(lo,-rule.relaxed_ms):lo))
    return `<div class="node ${color}" style="left:${pos[i]}%">
      <span class="role">${String.fromCharCode(65+i)} / P${1+i%2}</span>
      <svg viewBox="-43 -43 86 86" aria-hidden="true"><path class="frame" d="M0-41 36-21V21L0 41-36 21V-21Z"/>
      <path class="facet" d="M0-35 30-17V17L0 35-30 17V-17Z"/><g fill="none" stroke="currentColor" stroke-width="2">${glyph(i)}</g></svg>
      <strong>${label[i]}</strong><span class="stamp">${secs(proposed)}</span><small>${change?'+'+ms(change):proposed===null?'No time':'Unchanged'}</small>
     </div>${i===t.length-1?'':`<div class="wire ${bad?'bad':''}" style="left:${pos[i]}%;width:${pos[i+1]-pos[i]}%">
     <b>${ms(d)}</b><i></i><span>${policy==='relaxed'&&i===t.length-2?Math.min(lo,-rule.relaxed_ms):lo}–${hi} ms</span></div>`}`
  }).join('')}</div>`
}


const labelContact={damage:'Damage',losses:'Loss',boundary_damage:'Damage at boundary',post_damage:'Later damage',post_losses:'Later loss'}
function tags(r) {
  const g=gaps(r.times_ms)
  const labels=[]
  if(g.some(d=>d!==null&&d<0))labels.push('Reversed')
  if(g.some(d=>d>5000))labels.push('Late')
  if(r.has_tie)labels.push('Same ms')
  if(g.includes(null))labels.push('Incomplete')
  if(r.status==='censored')labels.push('Censored')
  for(const k of Object.keys(labelContact))if(r.contact_ms[k].length)labels.push(labelContact[k])
  return labels
}
function timeline(r,o,legend) {
  const times=[...r.times_ms,...(o?.proposed_ms??[]),...Object.values(r.contact_ms).flat()]
  const maxT=times.reduce((max,t)=>Number.isFinite(t)?Math.max(max,t):max,0)
  const span=Math.min(20000,Math.max(6000,Math.ceil((maxT+1500)/2000)*2000))
  const pct=x=>Math.min(100,100*x/span)
  const point=(x,cls,title)=>x==null?'':`<i class="${cls}" style="left:${pct(x)}%" title="${title} · ${ms(x)}"></i>`
  const contact=Object.entries(r.contact_ms).map(([k,values])=>values.map(x=>point(x,'contact',labelContact[k])).join('')).join('')
  return `<div class="timeline"><div class="tracks"><div class="axis">${[0,1,2,3,4].map(i=>`<span style="left:${25*i}%">${span*i/4000}s</span>`).join('')}</div>
    ${r.limit_ms<span?`<div class="stop" style="left:${pct(r.limit_ms)}%" title="Observation limit · ${ms(r.limit_ms)}"></div>`:''}
    ${contact}
    ${r.times_ms.map((x,i)=>{
      const y=o?.proposed_ms[i]
      return `<div class="track"><b title="${names()[i]}">${names()[i]}</b>
        ${point(x,'orig','Observed')}${y!=null&&x!=null&&y!==x?`<u style="left:${pct(x)}%;width:${pct(y)-pct(x)}%"></u>${point(y,'proposed','Proposed')}`:''}
        <span>${secs(x)}</span></div>`
    }).join('')}</div></div>
    <div class="row legend">${legend}${span<20000?`<div class="zoom">Axis zoomed to ${span/1000}s of 20s opening</div>`:''}</div>`
}
function refText(i) {
  const c=current(),r=c.rounds[i]
  return [dataTag(),describe(c),'Case '+(idx+1),rnd(r),'Patch '+r.patch,
    'Trace '+(i+1),'Freeze +'+secs(r.times_ms[0]),c.rule_hash.slice(0,10)].join(' | ')
}
const snapshotIds=new WeakMap()
let snapshotNumber=0
function snapshotKey(){
  if(!snapshotIds.has(doc))snapshotIds.set(doc,++snapshotNumber)
  return snapshotIds.get(doc)
}
const noteKey=(i,j)=>JSON.stringify([snapshotKey(),doc.source,idx,current().label,current().rule_hash,i,j,
  current().rounds[i]?.times_ms,current().rounds[j]?.times_ms])
function review(i,j) {
  const id=noteKey(i,j), note=reviews.get(id)
  modal('Coach review',`<p>${esc(current().label)} · ${rnd(current().rounds[i])}${j==null?'':' vs '+rnd(current().rounds[j])}</p>
    <div class="labels">${['Same Strat','Variant','Insufficient Evidence'].map(v=>`<button aria-pressed="${v===note?.label}" data-mark="${v}">${v}</button>`).join('')}</div>
    <label>Notes<textarea id="memo" maxlength="600" rows="4" placeholder="What should the coach verify on video?">${esc(note?.memo??'')}</textarea></label>
    <p>Stored in this tab only. Export before closing or refreshing.</p>
    <button class="primary" id="save">Save review</button>`)
  let choice=note?.label
  const buttons=[...document.querySelectorAll('[data-mark]')]
  $('save').disabled=!choice
  for(const b of buttons)b.onclick=()=>{
    choice=b.dataset.mark
    buttons.forEach(x=>x.setAttribute('aria-pressed',x===b))
    $('save').disabled=false
  }
  $('save').onclick=()=>{
    reviews.set(id,{source:doc.source,baseline:refText(i),comparison:j==null?null:refText(j),label:choice,
      memo:$('memo').value,policy,delta_ms:delta,rule:structuredClone(rule)})
    $('noteCount').textContent=reviews.size
    $('modal').close()
    update()
    toast('Review saved in this tab')
  }
}
$('notes').onclick=()=>{
  modal('Session reviews',`<p>${reviews.size} saved in this tab. Keep licensed references local.</p>
    <div class="notes">${Array.from(reviews.values(),n=>`<article><b>${esc(n.label)}</b><p>${esc(n.baseline)}</p><div>${esc(n.memo)}</div></article>`).join('')}</div>
    <button id="export" class="primary" ${reviews.size?'':'disabled'}>${icon('download')}Export reviews (.json)</button>`)
  $('export').onclick=()=>{
    const url=URL.createObjectURL(new Blob([JSON.stringify([...reviews.values()],null,2)],{type:'application/json'}))
    const a=document.createElement('a')
    a.href=url
    a.download='faultline-reviews.json'
    a.click()
    setTimeout(()=>URL.revokeObjectURL(url),1000)
  }
}
function roundCard(i,items,o,right=false,close=false) {
  const r=current().rounds[i]
  if(!r)return '<div class="panel empty">No other observed trigger for comparison.</div>'
  const flags=tags(r)
  const contacts=Object.entries(r.contact_ms).flatMap(([kind,v])=>v.map(t=>labelContact[kind]+' '+secs(t)))
  const legend=(right?'':'<span class="blue">●</span>Observed <span class="green">◆</span>Proposed')+
    (contacts.length?`<span class="amber">✦</span>${esc(contacts.join(' · '))}`:'')
  return `<article class="panel round">
   <div class="row cap"><div class="row"><span class="dot ${right?'green':'blue'}"></span>${!right?'Baseline':close?'Near match':'Comparison'}</div>
   <select aria-label="${right?'Comparison':'Baseline'} round" id="${right?'other':'base'}">${options(items,i)}</select>
   <button class="copy" data-copy="${i}" title="Copy VOD review pointer" aria-label="Copy ${right?'comparison':'baseline'} VOD pointer">${icon('copy')}</button></div>
   <div class="roundbody">
   <div class="row flags">Patch ${esc(r.patch)} ${flags.map(v=>`<span class="tag" title="${esc(contacts.join(' · '))}">${v.includes('amage')?icon('damage'):''}${v}</span>`).join('')}
     <span class="gap">Δ ${gaps(r.times_ms).map(ms).join(' / ')}</span></div>
   ${timeline(r,o,legend)}
   <div class="origin">Origin Zone <b>${r.origins.map(v=>v?'['+v.join(', ')+']':'—').join(' / ')}</b></div>
   </div></article>`
}
function compare(o) {
  const rows=current().rounds
  const hits=o?near(o.proposed_ms,base,rows,doc.tolerance_ms):[]
  const all=rows.map((r,i)=>[i,rnd(r)])
  const other=all.filter(([j])=>j!==base).sort(([a],[b])=>
    Number(hits.includes(b))-Number(hits.includes(a)) || Number(tags(rows[b]).length>0)-Number(tags(rows[a]).length>0))
  if(match==null||match===base)match=other[0]?.[0]??null
  $('compareStatus').textContent=hits.length?hits.length+' near '+(hits.length===1?'match':'matches')+' · ±250 ms per gap':
    (o?.proposed_ms.includes(null)||!o?'No complete proposal':'No near match within ±250 ms')
  const note=reviews.get(noteKey(base,match))
  $('pair').innerHTML=roundCard(base,all,o)+roundCard(match,other.map(([j,name])=>[j,name+(hits.includes(j)?' · Near':'')]),null,true,hits.includes(match))+
   `<div class="row reviewBar"><span>${icon('target')} ${doc.source==='synthetic'?'Synthetic rounds':'Historical rounds'} · Case-local series · 10 m cast origin cells</span>
     ${rows.length?`<button id="review" class="btn">${icon('notes')}${note?esc(note.label):'Coach review'}</button>`:''}</div>`
  if($('base'))$('base').onchange=()=>{base=+$('base').value;match=null;update();$('base').focus({preventScroll:true})}
  if($('other'))$('other').onchange=()=>{match=+$('other').value;update();$('other').focus({preventScroll:true})}
  if($('review'))$('review').onclick=()=>review(base,match)
  for(const b of document.querySelectorAll('[data-copy]'))b.onclick=async()=>{
    const text=refText(+b.dataset.copy)
    try{await navigator.clipboard.writeText(text);toast('VOD review pointer copied')}
    catch{modal('Copy VOD review pointer',`<textarea id="pointer" readonly>${esc(text)}</textarea>`);$('pointer').select()}
  }
}


const prob=x=>x===null?'—':x===0?'0':Number(x.toPrecision(4)).toString()
const frozen=()=>`<div class="row frozen">${icon('lock')}<span id="freeze"></span><span class="warning">${icon('alert')}${hint()}</span></div>`
function heatView() {
  const s=current().statistics, control=s.rotation, pool=rotateRows(current().rounds)
  const pairs=pool.map(({r,shift})=>({r,b:shifted?shift:r}))
  const points=[pairs.map(({r})=>r.xy_cm[0]),pairs.flatMap(({b})=>b.b_stream.map(x=>x.xy_cm))]
  const coords=points.flat()
  const bounds=[0,1].map(axis=>coords.map(x=>x[axis]))
  const centers=bounds.map(v=>v.length?(Math.max(...v)+Math.min(...v))/2:0)
  const width=Math.max(6000,...bounds.map(v=>Math.max(...v)-Math.min(...v)+2000))
  const scale=260/width
  function plot(j) {
    const x=(p)=>240+(p-centers[0])*scale,y=p=>150-(p-centers[1])*scale
    const step=scale*1000
    const groups=new Map()
    points[j].forEach(p=>groups.set(String(p),[p,(groups.get(String(p))?.[1]??0)+1]))
    return `<article class="panel map ${j?'amber':'blue'}"><div class="row cap"><h2>${icon("target")}${names()[j]}</h2><span>${points[j].length} casts</span></div>
      <svg class="plot" viewBox="0 0 480 300" role="img" aria-label="${names()[j]} cast origins">
      <defs><pattern id="mesh${j}" x="${x(0)}" y="${y(0)}" width="${step}" height="${step}" patternUnits="userSpaceOnUse"><path d="M0 ${step}V0H${step}" stroke="#424c57" fill="none"/></pattern>
      <radialGradient id="glow${j}"><stop stop-color="currentColor" stop-opacity=".6"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient></defs>
      <rect width="480" height="300" fill="url(#mesh${j})"/>
      ${[...groups.values()].sort(([a],[b])=>a[0]-b[0]||a[1]-b[1]).map(([p,m])=>`<g transform="translate(${x(p[0])} ${y(p[1])})"><title>${m} cast(s) · Zone ${p.map(v=>Math.floor(v/1000)).join(', ')}</title><circle r="${17+6*Math.sqrt(m)}" fill="url(#glow${j})"/><circle r="${3+Math.sqrt(m)}" fill="currentColor" stroke="#101418"/></g>`).join('')}
      <path d="M20 270v5h${step}v-5" stroke="currentColor" fill="none"/><text x="20" y="263">10 m</text>
      ${points[j].length?'':'<text x="240" y="150" text-anchor="middle">No eligible coordinates</text>'}</svg></article>`
  }
  $('view').innerHTML=`${frozen()}<div class="row intro"><div><h2>Heatmap Illusion</h2><p>Cast Origin Only — Not Landing Point</p></div>
    <div class="switch"><button id="observed" aria-pressed="${!shifted}">Observed Pairing</button><button id="shifted" aria-pressed="${shifted}">Within-Series Shifted Control</button></div></div>
    <div class="pair">${plot(0)}${plot(1)}</div>
    <section class="panel heatSummary"><div><small>5 s paired hits</small><div id="rotation"><strong class="${!shifted?(control.before?'green':'amber'):''}">${control.before}/${control.n}</strong> → <strong class="${shifted?(control.after?'green':'amber'):''}">${control.after}/${control.n}</strong></div></div>
    <div><h3>${control.n?'Both cast maps stay identical':'No eligible rotation sample'}</h3>
    <p>Only the second player’s cast stream moves to a different pairing within each series. The control retains each player’s time and origin distribution.</p>
    <div class="pairMarks">${pairs.map(({r,b})=>`<span title="${rnd(r)} · ${paired(r,b)?'Paired':'Unpaired'}" class="${paired(r,b)?'green':''}">${pad(r.round)}</span>`).join('')}</div>
    <p>Green marks pairs within 5 s. Conditional p = ${prob(s.conditional.p)} uses the original full paired sample (n = ${s.conditional.n}). A single rotation cannot establish dependency.</p></div></section>`
  $('observed').onclick=()=>{shifted=false;render()}
  $('shifted').onclick=()=>{shifted=true;render()}
}
function curvePlot(curve,index) {
  const x=t=>48+390*t/5000,y=p=>222-192*p
  const final=curve.at(-1)
  let path='M48 222'
  for(const p of curve) path+='H'+x(p.ms)+'V'+y(p.follow_cdf)
  if(final?.follow_cdf===1)path+='H438'
  const identifiable=final&&(final.ms===5000||final.follow_cdf===1)
  return `<article class="panel curve ${index?'blue':'green'}"><div class="row cap"><h2>${icon('chart')}${index?'Complete-Window Only':'KM (all triggers)'}</h2>
    <b>${identifiable?(100*final.follow_cdf).toFixed(1)+'%':'—'} at 5 s</b></div>
    <svg class="plot" viewBox="0 0 480 260" aria-label="Cumulative follow-up by elapsed second" role="img">
    ${[0,.25,.5,.75,1].map(f=>`<path d="M48 ${y(f)}h390" stroke="#303740"/><text x="40" text-anchor="end" y="${y(f)+4}">${f*100}%</text>`).join('')}
    ${[0,1,2,3,4,5].map(v=>`<text text-anchor="middle" x="${x(v*1000)}" y="245">${v}s</text>`).join('')}
    ${curve.length?`<path d="${path}" stroke="currentColor" stroke-width="3" fill="none"/>`:'<text x="240" y="120" text-anchor="middle">No eligible triggers</text>'}
    ${curve.map(p=>`<circle cx="${x(p.ms)}" cy="${y(p.follow_cdf)}" r="4" fill="currentColor"><title>${secs(p.ms)} · ${p.at_risk} at risk · ${p.events} follow-ups · ${p.censored} censored</title></circle>`).join('')}</svg></article>`
}
function evidenceView() {
  const s=current().statistics
  // Early follow-ups can be observed before a truncated window, even with zero censored triggers.
  const note=s.censored?'Early eliminations can affect observation. Compare both estimates.':
    !s.triggers?'No eligible triggers.':same(s.curves.km,s.curves.complete_only)?
    '0 censored — both curves match.':'0 censored — early follow-ups in incomplete windows enter KM only.'
  $('view').innerHTML=`${frozen()}<div class="intro"><h2>Follow-Up Survival</h2><p>Cumulative follow-up for ${names().slice(0,2).join(' → ')}. ${note}</p></div>
    <div class="pair">${curvePlot(s.curves.km,0)}${curvePlot(s.curves.complete_only,1)}</div>
    <article class="panel tests"><h2>Exact randomization</h2>
    <div class="data head">${['Test','Observed','Expected','p','q','Assignments'].map(v=>`<span>${v}</span>`).join('')}</div>
    ${['exposure','conditional'].map(k=>{
      const t=s[k]
      const assignments=t.assignments?.replace(/\B(?=(\d{3})+(?!\d))/g,',')??'Not computed'
      return `<div class="data"><b>${cap(k)} · n=${t.n}</b>${[t.observed,t.expected===null?'—':Number(t.expected.toFixed(4)),prob(t.p),prob(t.q),assignments].map((v,j)=>`<span data-label="${['Observed','Expected','p','q','Assignments'][j]}">${v}</span>`).join('')}</div>`
    }).join('')}
    <p>Exposure uses all eligible donor rounds. Conditional uses full triggers with a second cast. ${s.family_size?'BH adjustment across '+s.family_size+' candidates per test family.':'No BH family for this case. q is unavailable.'} ${s.conditional.method==='not_computed'||s.exposure.method==='not_computed'?'Tests with more than 16 donors per block are withheld.':''}</p></article>`
}
try {
  await verifySnapshot(demo)
  loadDoc(demo,'brief')
} catch(e) {
  $('notice').hidden=false
  $('notice').textContent='Cannot verify demo. '+e.message
}
