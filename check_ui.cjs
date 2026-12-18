// Optional Playwright smoke test. Local pages only, no traces or screenshots.
const { chromium } = require("playwright")
const { pathToFileURL } = require("node:url")
const path = require("node:path")
const assert = require("node:assert/strict")
async function check() {
  const browser = await chromium.launch({channel:"msedge", headless:true})
  try {
    for (const width of [390,1280]) {
      const page = await browser.newPage({viewport:{width,height:900},offline:true})
      for (const [name, count] of [["review",4],["pearl",8]]) {
        await page.goto(pathToFileURL(path.resolve("local", name + ".html")).href)
        assert.equal(await page.locator("article").count(),count)
        assert.ok(!await page.locator("body").innerText().then(s=>s.includes("[[")))
        await page.locator("summary").first().click()
        assert.ok(await page.locator("pre").first().isVisible())
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth))
        if(name==="review"){
          await page.locator("select").selectOption("reversed")
          assert.equal(await page.locator("article:visible").count(),3)
        }
        console.log(width,name,"ok")
      }
      await page.close()
    }
  } finally { await browser.close() }
}
check().catch(e=>{ console.error(e.message); process.exitCode=1 })
