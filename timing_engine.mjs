// Independent interval solution for the v2 pair / three-action topology only.
// Input times and deltas are integer milliseconds, relative to freeze end.
export function stress(rule, times, policy, delta, horizon) {
  if (rule.version !== "2.0" || !rule.policies.includes(policy) ||
      !Number.isSafeInteger(delta) || delta < 0 ||
      !["fixed","rigid_follow","min_shift","relaxed"].includes(policy)) {
    throw new RangeError("Unsupported rule or perturbation")
  }
  if (!rule.observable || times.length !== rule.skills.length ||
      times.some(t => t === null)) return { status: "unknown", rule_status: "unknown", within_horizon: null }
  if (!times.every(t => Number.isSafeInteger(t) && t >= 0)) throw new RangeError("Invalid observation")
  const t = times.slice()
  const k = t.length - 2
  t[k] += delta
  const [low, high] = rule.windows[k]
  const lower = policy === "relaxed" ? Math.min(low,-rule.relaxed_ms) : low
  const upper = Math.min(rule.deadline, t[k]+high,
    rule.total_budget_ms === null ? Infinity : t[0]+rule.total_budget_ms)
  if (policy === "rigid_follow") t[k+1] += delta
  if (policy === "min_shift") t[k+1] = Math.max(t[k+1],t[k]+low)
  const firstGap = t[1] - t[0]
  const ok = t.every(v => v <= rule.deadline) &&
    (!k || (firstGap >= rule.windows[0][0] && firstGap <= rule.windows[0][1])) &&
    t[k+1] >= t[k]+lower && t[k+1] <= upper
  if (!ok && policy === "min_shift") t[k+1] = null
  const inside = horizon == null ? null : t.some(v => v !== null && v >= horizon)
    ? false : t[k+1] === null ? null : true
  const status = ok ? "feasible" : "conflict"
  return { status: inside === false ? "unknown" : status, rule_status: status,
    within_horizon: inside, proposed_ms: t,
    min_shift_ms: ok && policy === "min_shift" ? t[k+1] - times[k+1] : null }
}

export function margins(rule,times) {
  if (times.includes(null) || times.some((v,i) => i && times[i-1]===v) ||
      stress(rule,times,"fixed",0,null).status !== "feasible") return null
  const k = times.length - 2
  const cap = Math.min(rule.deadline,k ? times[0]+rule.windows[0][1] : Infinity)
  const lastCap = Math.min(rule.deadline,
    rule.total_budget_ms === null ? Infinity : times[0]+rule.total_budget_ms)
  const low = rule.windows[k][0]
  return {
    fixed_slack_ms: Math.min(cap,times[k+1]-low)-times[k],
    adaptive_max_delta_ms: rule.policies.includes("min_shift") ? Math.min(cap,lastCap-low)-times[k] : null,
    edge_slack_ms: rule.windows.map(([l,h],i) => {
      const gap = times[i+1]-times[i]
      return { lead: gap-l, follow: h-gap }
    })
  }
}
