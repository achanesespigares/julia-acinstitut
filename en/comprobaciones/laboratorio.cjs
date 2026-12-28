// laboratorio.cjs · ejecuta en Chromium los 28 ejemplos del laboratorio con el intérprete del libro, y tres programas que no
// salen bien: un error de sintaxis, algo que el laboratorio no sabe hacer y un bucle sin fin. Con la web servida:
//     node en/comprobaciones/laboratorio.cjs [http://localhost:8123/en]
const { chromium } = require('playwright');
const BASE = process.argv[2] || 'http://localhost:8123/en';
(async () => {
  const b = await chromium.launch();
  for (const w of [1280, 390]) {
    const p = await (await b.newContext({ viewport: { width: w, height: 1000 } })).newPage();
    p.on('console', m => { if (m.type() === 'error') console.log('  consola:', m.text().slice(0, 200)); });
    p.on('pageerror', e => console.log('  error:', e.message.slice(0, 200)));
    await p.goto(BASE + '/chapters/lab'); await p.locator('.lab select').waitFor();
    const ejecuta = async () => {
      await p.locator('.lab-boton').click();
      await p.waitForFunction(() => { const q = r => { for (const e of r.querySelectorAll('*')) { if (e.matches('.lab-boton')) return e; if (e.shadowRoot) { const x = q(e.shadowRoot); if (x) return x; } } return null; }; return !q(document).disabled; }, null, { timeout: 60000 });
    };
    const n = await p.locator('.lab select option').count();
    for (let i = 0; i < n - 1; i++) {
      const nombre = await p.locator('.lab select option').nth(i + 1).textContent();
      await p.locator('.lab select').selectOption(String(i));
      await ejecuta();
      const aviso = await p.locator('.lab-mensaje').innerText();
      const fin = aviso ? 'AVISO ' + aviso : await p.locator('.lab-res .tz-sig').evaluate(el => {
        const c = el.closest('.lab-res .tz'); let k = 0; while (!el.disabled && k++ < 2100) el.click();
        return c.querySelector('.tz-cuenta').textContent + ' | ' + c.querySelector('.tz-consola').textContent.trim().split('\n').slice(-2).join(' ⏎ ') + ' | ' + c.querySelector('.tz-narr').textContent.slice(0, 160) + (c.scrollWidth > c.clientWidth + 1 ? ' SE SALE' : '');
      });
      console.log(w, nombre, '→', fin);
    }
    for (const cod of ['x = (3 + 4\ny = 2', 'using CSV', 'i = 0\nwhile true\n    i += 1\nend', 'mutable struct Box n::Int end\nb = Box(3)']) {
      await p.locator('.lab textarea').fill(cod); await ejecuta();
      const aviso = await p.locator('.lab-mensaje').innerText();
      console.log(w, JSON.stringify(cod), '→', aviso || await p.locator('.lab-res .tz-sig').evaluate(el => { const c = el.closest('.tz'); let k = 0, t = ''; while (!el.disabled && k++ < 2100) { el.click(); if (k === 1) t = c.querySelector('.tz-narr').textContent.slice(0, 200); } return t + ' … ' + c.querySelector('.tz-mem').innerText.slice(-140).replace(/\n+/g, ' ⏎ '); }));
    }
    console.log(w, 'desborde', await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth));
  }
  await b.close();
})();
