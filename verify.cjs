// Independent streaming check using round starts, no ability supplement or Python parser.
const fs = require('node:fs')
const path = require('node:path')
const zlib = require('node:zlib')
const readline = require('node:readline')
const assert = require('node:assert/strict')
const { rounds } = JSON.parse(fs.readFileSync(path.join(__dirname, 'local/cache.json')))
const extra = path.join(__dirname, 'local/replication.json')
if (fs.existsSync(extra)) rounds.push(...JSON.parse(fs.readFileSync(extra)).rounds)
async function check() {
  let checked = 0, casts = 0
  const groupKey = r => JSON.stringify([r.series, r.session, r.game, r.team])
  for (const key of new Set(rounds.map(groupKey))) {
    const rows = rounds.filter(r => groupKey(r) === key)
    const sid = rows[0].series
    let session = 0
    const input = fs.createReadStream(path.join(process.argv[2], 'val', 'events_' + sid + '_grid.jsonl.zst'))
      .pipe(zlib.createZstdDecompress())
    let game, number, active, barrier, actors, team, lost, events
    for await (const line of readline.createInterface({ input })) {
      const m = JSON.parse(line)
      if (m.events.some(e => e.type === 'grid-started-feed')) session++
      if (session !== Number(rows[0].session)) continue
      for (const e of m.events) {
        if (e.type === 'series-started-game') {
          game = e.target.id
          number = 0
          active = false
        }
        if (game !== rows[0].game) continue
        if (e.type === 'game-started-round') {
          number++
          const state = e.seriesState.games.find(g => g.id === game)
          const us = state.teams.find(t => t.id === rows[0].team)
          team = us.id
          actors = new Set(us.players.map(p => p.id))
          assert.equal(actors.size, 5)
          const side = state.segments.find(s => s.sequenceNumber === number).teams.find(t => t.id === team).side
          assert.ok(side === rows[number - 1].side)
        }
        if (e.type === 'game-!started-round') number--
        if (e.type === 'round-ended-freezetime') {
          active = true
          lost = null
          events = []
          barrier = Date.parse(m.occurredAt)
        }
        if (!active) continue
        const ms = Date.parse(m.occurredAt) - barrier
        if (/killed-player$/.test(e.type) && lost === null) lost = ms
        if (e.type === 'player-used-ability' && actors.has(e.actor.id)) events.push([e.id, ms, e.target.id, e.actor.id])
        if (e.type === 'team-won-round') {
          const r = rows[number - 1]
          assert.ok(r.number === number && r.win === (team === e.actor.id))
          assert.ok(lost === r.first_loss && barrier === r.start)
          assert.ok(JSON.stringify(events) === JSON.stringify(r.casts.map(c => [c.id, c.ms, c.ability,c.player_id])))
          checked++
          casts += events.length
          active = false
        }
      }
    }
  }
  assert.equal(checked, rounds.length)
  console.log({ checked, casts })
}
check().catch(err => { console.error('Cross-check failed', err.stack.split('\n').find(x => x.includes('verify.cjs'))); process.exitCode = 1 })
