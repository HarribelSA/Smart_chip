const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('http://localhost:8090/promo.html'); await p.evaluate(() => document.fonts.ready);
  const FPS = 30, N = 46 * FPS;
  for (let i = 0; i < N; i++) {
    await p.evaluate((t) => setT(t), i / FPS);
    await p.screenshot({ path: `frames/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close(); console.log('done', N);
})();
