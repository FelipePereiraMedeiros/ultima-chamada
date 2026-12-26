# ver.sh "query" saida w h
cd /home/claude/real; cat > /tmp/v.mjs <<'J'
import { serve, launch } from '/home/claude/chamafp/tests/shot.mjs'; process.chdir('/home/claude/real'); const [, , q, out, w, h] = process.argv, s = await serve(), b = await launch(), p = await b.newPage({ viewport: { width: +w, height: +h } }); p.on('pageerror', (e) => console.log('ERRO', e.message.slice(0, 600))); p.on('console', (m) => { if (!/GPU stall|ReadPixels|404|INVALID_OP/.test(m.text())) console.log('>', m.text().slice(0, 500)); }); await p.goto(`http://localhost:${s.address().port}/tests/campeao.html?${q}`); await p.waitForFunction('window.ok', null, { timeout: 60000 }).catch(() => console.log('timeout')); await p.screenshot({ path: out, timeout: 90000 }); await b.close(); s.close();
J
node /tmp/v.mjs "$1" "$2" ${3:-1600} ${4:-900} | sort | uniq -c | cut -c1-600
