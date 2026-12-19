// The frozen schema is embedded by build_web.py. Only its actual vocabulary is used.
const same = (a,b) => ordered(a) === ordered(b)
function ordered(x) {
  if(Array.isArray(x)) return '['+x.map(ordered).join(',')+']'
  if(x && typeof x==='object') return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+ordered(x[k])).join(',')+'}'
  return JSON.stringify(x)
}
async function fingerprint(rule) {
  if(!crypto.subtle) throw Error("Use the offline file, localhost or HTTPS to verify this rule.")
  const ascii = ordered(rule).replace(/[\u007f-\uffff]/g,x=>'\\u'+x.charCodeAt().toString(16).padStart(4,'0'))
  const hash = await crypto.subtle.digest('SHA-256',new TextEncoder().encode(ascii))
  return Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')
}
function conforms(v,s) {
  if(s.$ref) return conforms(v,schema.$defs[s.$ref.split('/').at(-1)])
  if(s.anyOf) return s.anyOf.some(sub=>conforms(v,sub))
  if(s.oneOf && s.oneOf.filter(sub=>conforms(v,sub)).length!==1) return false
  if('const' in s && !same(v,s.const)) return false
  if(s.enum && !s.enum.includes(v)) return false
  if(s.properties) {
    if(!v || typeof v!=='object' || Array.isArray(v)) return false
    if(s.required?.some(k=>!Object.hasOwn(v,k))) return false
    return Object.keys(v).every(k=>Object.hasOwn(s.properties,k) ? conforms(v[k],s.properties[k]) : s.additionalProperties!==false)
  }
  if(s.type==='array') return Array.isArray(v) && v.length>=(s.minItems??0) && v.length<=(s.maxItems??Infinity) &&
    (!s.uniqueItems || new Set(v).size===v.length) && v.every(x=>conforms(x,s.items))
  if(s.type==='null') return v===null
  if(s.type==='string') return typeof v==='string' && v.length>=(s.minLength??0) && (!s.pattern || new RegExp(s.pattern).test(v))
  if(s.type==='number'||s.type==='integer') return Number.isFinite(v) && (s.type==='number'||Number.isSafeInteger(v)) &&
    v>=(s.minimum??-Infinity) && v<=(s.maximum??Infinity)
  return s.type===undefined || typeof v===s.type
}
const gaps = times => times.slice(1).map((t,i)=>t===null||times[i]===null ? null : t-times[i])
const near = (t,base,rows,tolerance=250) => t.includes(null) ? [] :
  rows.flatMap((r,i)=>i!==base&&!r.times_ms.includes(null)&&gaps(r.times_ms).every((g,k)=>Math.abs(g-gaps(t)[k])<=tolerance)?[i]:[])
function rotateRows(rows) {
  const groups = new Map()
  for(const r of rows) {
    if(!r.full||r.limit_ms!==20000||!r.xy_cm[0]||r.b_stream.some(b=>!b.xy_cm)) continue
    if(!groups.has(r.series)) groups.set(r.series,[])
    groups.get(r.series).push(r)
  }
  return Array.from(groups.values()).flatMap(g=>g.map((r,i)=>({r,shift:g[(i+1)%g.length]})))
}
const paired = (r,b) => b.b_stream.some(x=>x.ms>r.times_ms[0] && x.ms<=r.times_ms[0]+5000)
function ensure(ok,why="Inconsistent case data.") { if(!ok) throw Error(why) }
function verifyCurve(rows,curve) {
  const counts=new Map()
  for(const r of rows) {
    const t=r.status==='follow'? gaps(r.times_ms)[0] : Math.min(5000,r.limit_ms-r.times_ms[0])
    if(!counts.has(t)) counts.set(t,{follow:0,no_follow:0,censored:0})
    counts.get(t)[r.status]++
  }
  let risk=rows.length, survival=1, last=-1
  ensure(counts.size===curve.length)
  for(const p of curve) {
    const c=counts.get(p.ms)
    ensure(c && last<p.ms && p.at_risk===risk && p.events===c.follow && p.admin===c.no_follow && p.censored===c.censored)
    survival*=1-p.events/risk
    ensure(Math.abs(p.follow_cdf-(1-survival))<1e-10)
    risk-=p.events+p.admin+p.censored
    last=p.ms
  }
}
function verifyCase(c) {
  const {rule,rounds,statistics:s}=c
  const n=rule.skills.length
  ensure(rule.windows.length===n-1 && rule.windows.every(([l,h])=>l<=h) && (n===3||rule.total_budget_ms===null))
  ensure(same(s.tested_skills,rule.skills.slice(0,2)) && rounds.length===s.triggers && s.n>=s.triggers)
  const full=rounds.filter(r=>r.full)
  ensure(full.length===s.full && full.filter(r=>r.status==='follow').length===s.hits &&
    rounds.filter(r=>r.status==='censored').length===s.censored)
  for(const test of [s.exposure,s.conditional]) {
    const exact=test.method==='exact'
    ensure(test.n===(test===s.exposure?s.full:full.filter(r=>r.b_stream.length).length) && test.observed===s.hits)
    ensure([test.p,test.expected,test.assignments].every(x=>(x!==null)===exact) && (test.q!==null)===(exact&&s.family_size!==null))
  }
  rounds.forEach((r,i)=>{
    const t=r.times_ms, limit=r.limit_ms
    ensure(t.length===n && r.origins.length===n && r.xy_cm.length===n && t[0]!==null && r.series<s.series &&
      t.every(x=>x===null||x<limit) && r.full===(t[0]+5000<limit))
    r.xy_cm.forEach((p,j)=>ensure(same(r.origins[j],p?p.map(x=>Math.floor(x/1000)):null)))
    let later=Infinity, earlier=-Infinity
    for(const b of r.b_stream) {
      ensure(b.ms<limit)
      if(b.ms>t[0]) later=Math.min(later,b.ms)
      else earlier=Math.max(earlier,b.ms)
    }
    ensure(t[1]===(later<Infinity?later:earlier>-Infinity?earlier:null))
    ensure(r.status===(later<=t[0]+5000?'follow':r.full?'no_follow':'censored'))
    for(const [kind,ms] of Object.entries(r.contact_ms))
      ensure(ms.every(x=>x>=t[0]&&x<=t[0]+5000&&x<20000&&(kind==='damage'?x<limit:kind.startsWith('post_')?x>limit:x===limit)))
    const baseline=(!rule.observable||t.includes(null)||gaps(t).includes(0))?'unknown':stress(rule,t,'fixed',0,limit).status
    ensure(r.baseline===baseline)
    const slack=margins(rule,t)
    for(const k of ['edge_slack_ms','fixed_slack_ms','adaptive_max_delta_ms']) ensure(same(r[k],slack?.[k]??null))
    if(!slack) return ensure(!r.matches&&!r.stress)
    ensure(r.matches && r.stress)
    for(const mode of rule.policies) {
      const o=stress(rule,t,mode,1000,limit)
      ensure(Object.keys(o).every(k=>same(o[k],r.stress[mode][k])) && same(near(o.proposed_ms,i,rounds),r.matches[mode]),"Stale stress or match data.")
    }
  })
  verifyCurve(rounds,s.curves.km)
  verifyCurve(full,s.curves.complete_only)
  const pool=rotateRows(rounds)
  ensure(same(s.rotation,{n:pool.length,before:pool.filter(({r})=>paired(r,r)).length,after:pool.filter(({r,shift})=>paired(r,shift)).length}))
}
async function verifySnapshot(doc) {
  ensure(doc?.version==='2.0.0',"Expected Contract 2.0.0.")
  ensure(['synthetic','licensed_local'].includes(doc.source),"Unsupported snapshot source.")
  ensure(conforms(doc,schema),"Missing or invalid fields for Contract 2.0.0.")
  const hashes=new Map()
  for(const c of doc.cases) {
    ensure((doc.source==='synthetic')===(c.phase==='synthetic'),"Mixed snapshot sources.")
    const key=ordered(c.rule)
    if(!hashes.has(key)) hashes.set(key,fingerprint(c.rule))
  }
  await Promise.all(hashes.values())
  for(const c of doc.cases) {
    ensure(await hashes.get(ordered(c.rule))===c.rule_hash,"Rule hash mismatch.")
    verifyCase(c)
  }
  return doc
}
