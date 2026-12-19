// Offline test runner. Only synthetic inputs go to Edge.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {pathToFileURL} = require('node:url')
const cases = JSON.parse(fs.readFileSync("local/parity.json","utf8"))
function compute(engine,rows) {
  return rows.map(({rule,times,policy,delta,horizon}) => ({
    output:engine.stress(rule,times,policy,delta,horizon), margins:engine.margins(rule,times)
  }))
}
async function main() {
  const engine = await import(pathToFileURL("timing_engine.mjs"))
  const expected = cases.map(c=>c.expected)
  assert.deepStrictEqual(compute(engine,cases),expected)
  console.log("Node matches Python",cases.length)
  if (process.argv.includes("--edge")) {
    const {chromium}=require("playwright")
    const browser=await chromium.launch({channel:"msedge",headless:true})
    try {
      const page=await browser.newPage({offline:true})
      const url="data:text/javascript;base64,"+fs.readFileSync("timing_engine.mjs").toString("base64")
      const result=await page.evaluate(async ({url,rows})=>{
        const engine=await import(url)
        return rows.map(({rule,times,policy,delta,horizon})=>({
          output:engine.stress(rule,times,policy,delta,horizon), margins:engine.margins(rule,times)
        }))
      },{url,rows:cases})
      assert.deepStrictEqual(result,expected)
      console.log("Offline Edge matches Python",cases.length)
    } finally {await browser.close()}
  }
}
main().catch(e=>{console.error(e.message.slice(0,800));process.exitCode=1})
