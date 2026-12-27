/** Render the project screenshots in matching responsive gallery frames.
 * Run from the repository root with playwright-core and Edge installed.
 */
const {chromium} = require('playwright-core');
const {mkdirSync, readFileSync} = require('node:fs');
const {resolve} = require('node:path');

async function render() {
  mkdirSync('assets/previews', {recursive: true});
  const browser = await chromium.launch({channel: 'msedge'});
  try {
    const page = await browser.newPage({viewport: {width: 900, height: 600}});
    for (const name of ['prooflearn', 'guardian', 'nova', 'wifi', 'study', 'btis']) {
      const source = 'data:image/png;base64,' + readFileSync(resolve('assets', name + '.png'), 'base64');
      await page.setContent(`<style>
        body { margin:0; min-height:100vh; display:grid; place-items:center;
          background:linear-gradient(135deg,#215264,#0d2038 50%,#343265) }
        img { max-width:96vw; max-height:94vh; border-radius:8px;
          box-shadow:0 6px 20px #040e22aa }
      </style><img src="${source}">`);
      await page.locator('img').evaluate(img => img.decode());
      await page.screenshot({path: 'assets/previews/' + name + '.png'});
    }
  } finally {
    await browser.close();
  }
}

render().catch(error => {console.error(error); process.exitCode = 1;});
