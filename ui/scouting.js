// Published aggregate only. No case IDs, coordinates or per-round records.
// Provenance: docs/VALIDATION_V2.md, Lotus attack, two later series.
const lotus = {
  finding:'Arc Rose followed Haunt within five seconds in 12 of 13 complete windows.',
  review:'Was the setup different, or did the timing change?',
  limit:'Conditional p = 0.00617 · BH q = 0.9692. None of 551 candidate pairs passed every original screen.',
  stress:'Delay Haunt by 1 s and hold Arc Rose fixed. Under a 15 s deadline, 8 of 11 eligible schedules conflict. Moving both by 1 s keeps all 11 feasible.'
}
function emblem(rose) {
  const mark=rose?Array.from({length:6},(_,i)=>`<path transform="rotate(${i*60})" d="M0-6L-8-17 0-31 8-17Z"/>`).join('')+'<circle r="4"/>':
    '<path d="M-32-8Q0-34 32-8L20 8 0 21-20 8Z M-27-14L-31-25-12-17 M27-14L31-25 12-17"/><circle cy="-3" r="12"/><path d="M0-12L4-3 0 7-4-3Z M-14 16L-9 24M14 16L9 24"/>'
  return `<svg class="${rose?'green':'blue'}" viewBox="-58 -58 116 116" fill="none" stroke="currentColor" aria-hidden="true">
    <circle r="51" opacity=".25" stroke-dasharray="2 4"/><path d="M0-45 40-23V23L0 45-40 23V-23Z" class="facet"/>
    <path d="M-43-15V-25L-34-30 M43 15V25L34 30 M-43 15V25L-34 30 M43-15V-25L34-30" stroke-width="2"/>
    <g stroke-width="2.3" stroke-linejoin="round">${mark}</g></svg>`
}
function scoutBrief(){
  document.body.classList.remove('edited')
  $('status').textContent='Source · GRID analysis / Validation V2'
  $('view').innerHTML=`<div class="scout">
    <div class="row briefTop"><div class="badges row"><span class="tag">GRID aggregate</span><span class="tag">Exploratory</span></div>
    <button id="lotusPrint" class="btn">${icon('notes')}Coach brief</button></div>
    <div class="hero panel"><div class="headline">
      <div class="kicker"><i class="dot"></i> VCT AMERICAS &nbsp; / &nbsp; LOTUS &nbsp; / &nbsp; ATTACK</div>
      <h1>Cloud9<span> · </span>Lotus</h1>
      <div class="bigStat"><strong>12</strong> / 13</div>
      <p>Arc Rose followed Haunt within <b>5 seconds</b> in 12 of 13 complete windows.</p>
    </div>
    <div class="sequence">
      <div class="castPair"><div>${emblem(false)}Haunt<small>Trigger</small></div><div class="interval"><b>0 &lt; Δ ≤ 5 s</b><i></i></div><div>${emblem(true)}Arc Rose<small>Follow-up</small></div></div>
      <div class="row stripKey"><span class="green">12 paired</span><span class="amber">1 exception</span></div>
      <div class="strip" aria-label="12 paired windows and one exception, grouped by result">${'<i></i>'.repeat(12)}<i></i></div>
      <small>Grouped by result · No round order shown</small>
    </div></div>
    <div class="briefGrid"><section class="panel evidenceCard">
      <div class="row"><h2>Evidence</h2><div class="switch"><button id="sample">Observed</button><button id="paperTest">+1 s test</button></div></div>
      <div id="reading" aria-live="polite"></div>
    </section><section class="panel task">
      <div class="kicker">${icon('target')} VOD REVIEW</div>
      <h2>Start with the exception.</h2><p>${lotus.review}</p>
      <p>Compare the opening positions and first contact against a paired round before calling this a set play.</p>
    </section></div>
    <div class="row enterDemo"><div><b>Try a separate timing scenario</b><p>Signal / Cascade uses synthetic casts. It does not replay Cloud9.</p></div>
      <button class="primary" id="tryDemo">Open synthetic demo ${icon('next')}</button></div>
  </div>`
  const read=test=>{
    $('sample').setAttribute('aria-pressed',!test)
    $('paperTest').setAttribute('aria-pressed',test)
    $('reading').innerHTML=test?
      `<h3 class="amber">Hypothetical · 11 eligible baselines</h3><p>${lotus.stress}</p><small>Exploratory timing constraints only. No outcome estimate.</small>`:
      `<h3>20 attack rounds · 14 triggers · 13 full windows</h3><p>Two later series produced 4/4 and 8/9 pairs. <b>Dependency remains unconfirmed.</b></p><small>${lotus.limit}</small>`
  }
  $('sample').onclick=()=>read(false)
  $('paperTest').onclick=()=>read(true)
  read(false)
  $('pinned').innerHTML='<span class="tag">GRID AGGREGATE</span><span class="tag">EXPLORATORY</span>'
  $('tryDemo').onclick=()=>{loadDoc(demo);window.scrollTo(0,0);$('view').focus({preventScroll:true})}
  $('lotusPrint').onclick=()=>showReport('GRID AGGREGATE','Cloud9 · Lotus / Attack',[
    ['Observed pattern',lotus.finding+' Across two later VCT Americas series, 20 attack rounds produced 14 triggers. The series splits were 4/4 and 8/9.'],
    ['Review the exception',lotus.review+' Compare starting positions and first contact against a paired round.'],
    ['Hypothetical timing test',lotus.stress],
    ['Evidence limits',lotus.limit+' This observation cannot establish intent or a required sequence.'],
    ['Source','GRID · Validation V2 · Aggregate only. Individual rounds require authorized local review.']
  ])
}

// Playback uses the same schedule as the verdict. No interpolation of player movement.
let field=false, frameId=0
function stopReplay(){
  cancelAnimationFrame(frameId)
  frameId=0
  if($('play'))$('play').textContent='▶ Play'
}
function origins(r,times){
  const pts=r.xy_cm.filter(Boolean)
  const axes=[0,1].map(j=>pts.length?pts.map(p=>p[j]):[0])
  const span=axes.map(a=>Math.max(...a)-Math.min(...a))
  const mid=axes.map(a=>(Math.max(...a)+Math.min(...a))/2)
  const scale=Math.min(330/Math.max(1,span[0]),122/Math.max(1,span[1]),.105)
  const x=a=>220+(a-mid[0])*scale, y=a=>94-(a-mid[1])*scale
  const step=1000*scale
  const color=['blue','amber','green']
  return `<div class="field"><svg viewBox="0 0 440 188" role="img" aria-label="Static cast origins on a 10 metre grid">
    <defs><pattern id="fieldGrid" width="${step}" height="${step}" x="${x(0)}" y="${y(0)}" patternUnits="userSpaceOnUse">
    <path d="M0 ${step}V0H${step}" stroke="#556574" fill="none"/></pattern></defs>
    <rect width="440" height="188" fill="url(#fieldGrid)"/>
    <path stroke="#8695a7" fill="none" d="M6 26V6H26M414 6H434V26M6 162V182H26M414 182H434V162"/>
    ${r.xy_cm.map((p,i)=>!p?'':`<g class="pin ${color[i]}" data-idx="${i}" transform="translate(${x(p[0])} ${y(p[1])})">
      <title>${names()[i]} · ${secs(times[i])}</title><circle r="24" fill="currentColor" opacity=".12"/>
      <circle r="17" fill="#10151a" stroke="currentColor" stroke-width="1.5"/>
      <g transform="scale(.52)" fill="none" stroke="currentColor" stroke-width="3">${glyph(i)}</g></g>`).join('')}
    </svg><div class="castList">${times.map((t,i)=>`<div data-idx="${i}" class="${color[i]}"><b>P${1+i%2} · ${names()[i]}</b> ${secs(t)}${!r.xy_cm[i]?' · No origin':''}</div>`).join('')}
    <small>10 m grid · Cast origin only<br>Positions held fixed</small></div></div>`
}
function drawReplay(r,o,observed=false){
  stopReplay()
  const shown=observed?null:o
  const times=shown?.proposed_ms??r?.times_ms
  const draw=()=>{
    $('networkTab').setAttribute('aria-pressed',!field)
    $('fieldTab').setAttribute('aria-pressed',field)
    $('graph').innerHTML=r?(field?origins(r,times):networkGraph(r,shown)):'<p>No observed trigger in this sample.</p>'
  }
  draw()
  $('fieldTab').disabled=!r
  $('transport').hidden=!r
  $('transport').innerHTML=''
  if(!r)return
  const end=Math.max(1000,...times.filter(Number.isFinite))
  $('transport').innerHTML=`<button id="play">▶ Play</button><select id="track" aria-label="Playback schedule" ${o?'':'disabled'}>
    ${o?'<option value="proposal">Proposed</option>':''}<option value="baseline" ${observed?'selected':''}>Observed</option></select>
    <input id="seek" aria-label="Replay time in milliseconds" type="range" min="0" max="${end}" value="${end}">
    <output id="clock" for="seek"></output>`
  $('track').onchange=()=>{
    drawReplay(r,o,$('track').value==='baseline')
    $('track').focus({preventScroll:true})
  }
  const seek=$('seek')
  function paint(t){
    seek.value=t
    seek.style.setProperty('--fill',100*t/end+'%')
    $('clock').textContent=secs(t)
    document.querySelectorAll('#graph .node, #graph [data-idx]').forEach((el,j)=>{
      const at=times[el.dataset.idx??j]
      el.classList.toggle('pending',at===null||t<at)
      el.classList.toggle('justCast',at!==null&&t>=at&&t-at<300&&t<end)
    })
  }
  for(const id of ['fieldTab','networkTab'])$(id).onclick=()=>{field=id==='fieldTab';draw();paint(+seek.value)}
  seek.oninput=()=>{stopReplay();paint(+seek.value)}
  $('play').onclick=()=>{
    if(frameId)return stopReplay()
    const first=performance.now()-(+seek.value===end?0:+seek.value)
    $('play').textContent='Ⅱ Pause'
    function tick(){
      const t=Math.min(end,Math.round(performance.now()-first))
      paint(t)
      if(t>=end)stopReplay()
      else frameId=requestAnimationFrame(tick)
    }
    tick()
  }
  paint(end)
}

function showReport(source,title,sections){
  modal('Coach brief',`<article class="sheet"><div class="kicker">FAULTLINE &nbsp; / &nbsp; ${source} · EXPLORATORY</div>
    <h2>${esc(title)}</h2>${sections.map(([h,p])=>`<section><h3>${h}</h3><p>${p}</p></section>`).join('')}</article>
    <button class="primary" id="printBrief">${icon('download')}Print / Save PDF</button>`)
  $('printBrief').onclick=()=>window.print()
}
window.addEventListener('beforeprint',()=>{
  const sheet=document.querySelector('#modal[open] .sheet')
  $('paper').replaceChildren()
  if(sheet)$('paper').append(sheet.cloneNode(true))
})
window.addEventListener('afterprint',()=>$('paper').replaceChildren())
function report(r,o){
  const c=current(), s=c.statistics, other=c.rounds[match], note=reviews.get(noteKey(base,match))
  const describeRow=row=>row?`${rnd(row)} · Patch ${esc(row.patch)} · ${row.times_ms.map(secs).join(' / ')} ${tags(row).map(esc).join(' · ')}`:'Unavailable'
  const recovery=r&&available(r)?stress(rule,r.times_ms,'min_shift',delta,r.limit_ms):null
  const nearMatch=o&&other&&near(o.proposed_ms,base,c.rounds,doc.tolerance_ms).includes(match)
  const scope=rule.scope==='opponent_hypothesis'?'Scouting hypothesis':'Own rule · confirmation flagged'
  const gapsText=rule.windows.map(([lo,hi],i)=>ms(policy==='relaxed'&&i===rule.windows.length-1?Math.min(lo,-rule.relaxed_ms):lo)+' to '+ms(hi)).join(' / ')
  const exception=s.full-s.hits
  const changed=note&&(note.policy!==policy||note.delta_ms!==delta||!same(rule,note.rule))
  showReport(dataTag()+(editing?' · WHAT-IF MODE':' · FROZEN'),c.label,[
    ['Frozen evidence',`${cap(c.side)} · ${scope} · ${names().join(' → ')}<br>${s.hits}/${s.full} complete windows paired the first two casts within 5 s. ${exception} outside that pairing. ${s.triggers} triggers · ${s.censored} censored. Conditional p = ${prob(s.conditional.p)}, q = ${prob(s.conditional.q)}. ${hint()}.`],
    ['Scenario',`${modes[policy]} · Delay ${names().at(-2)} by ${ms(delta)} · Deadline ${ms(rule.deadline)} · Budget ${rule.total_budget_ms===null?'off':ms(rule.total_budget_ms)}<br>Allowed gaps · ${gapsText}`],
    ['Schedule · '+cap(o?.status??'unknown'),`${explain(r,o)}<br>Proposed · ${o?o.proposed_ms.map(secs).join(' / '):'Unavailable'} · Min-Shift recovery · ${ms(recovery?.min_shift_ms)}${recovery?.status==='unknown'?' (outside horizon)':''}`],
    ['Video check',`Baseline · ${describeRow(r)}<br>${nearMatch?'Near match':'Comparison'} · ${describeRow(other)}<br>Check setup and contact before treating similar timing as the same play.`],
    ['Coach review',note?`${esc(note.label)} · Saved under ${modes[note.policy]} +${ms(note.delta_ms)}${changed?' · Different scenario':''}<br>${esc(note.memo)}`:'No review saved for this selection.'],
    ['Limits',`${doc.source==='synthetic'?'Invented rounds.':'PRIVATE · Keep this licensed brief offline.'} Scenario edits leave statistics frozen. Timing alone cannot establish intent, ability effects or outcomes. Rule ${esc(c.rule_hash.slice(0,10))} (snapshot).`]
  ])
}
