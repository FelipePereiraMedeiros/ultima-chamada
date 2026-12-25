/* Navegação: grade de 1 m, A* com custo por célula e caminho simplificado por linha reta livre. */
export function makeNav(N, blocked, cost) {
  const H = N / 2, size = N * N;
  const g = new Float32Array(size), from = new Int32Array(size), seen = new Uint32Array(size), done = new Uint32Array(size);
  const heap = new Int32Array(size * 2), key = new Float32Array(size * 2);
  let gen = 0, hn = 0;
  const cell = (x, z) => { const c = Math.floor(x + H), r = Math.floor(z + H); return c < 0 || r < 0 || c >= N || r >= N ? -1 : r * N + c; };
  const push = (i, k) => {
    let p = hn++;
    while (p > 0) { const q = (p - 1) >> 1; if (key[q] <= k) break; heap[p] = heap[q]; key[p] = key[q]; p = q; }
    heap[p] = i; key[p] = k;
  };
  const pop = () => {
    const top = heap[0], i = heap[--hn], k = key[hn];
    let p = 0;
    for (;;) { let c = p * 2 + 1; if (c >= hn) break; if (c + 1 < hn && key[c + 1] < key[c]) c++; if (key[c] >= k) break; heap[p] = heap[c]; key[p] = key[c]; p = c; }
    heap[p] = i; key[p] = k;
    return top;
  };
  function nearestFree(x, z) {
    const c = cell(x, z);
    if (c >= 0 && !blocked[c]) return c;
    for (let r = 1; r < 14; r++) {
      let best = -1, bd = 1e9;
      for (let dz = -r; dz <= r; dz++) for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dz)) !== r) continue;
        const k = cell(x + dx, z + dz), d = dx * dx + dz * dz;
        if (k >= 0 && !blocked[k] && d < bd) { bd = d; best = k; }
      }
      if (best >= 0) return best;
    }
    return -1;
  }
  const cx = (i) => (i % N) - H + 0.5, cz = (i) => Math.floor(i / N) - H + 0.5;
  function clear(x0, z0, x1, z1) {
    const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 0.4);
    for (let i = 1; i < n; i++) { const t = i / n, c = cell(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t); if (c < 0 || blocked[c]) return false; }
    return true;
  }
  const NB = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]];
  /* extra(i): custo a mais da célula (névoa, por exemplo) */
  function find(x0, z0, x1, z1, extra = null) {
    const s = nearestFree(x0, z0), e = nearestFree(x1, z1);
    if (s < 0 || e < 0) return null;
    gen++; hn = 0;
    const ex = e % N, ez = Math.floor(e / N);
    const h = (i) => { const dx = Math.abs((i % N) - ex), dz = Math.abs(Math.floor(i / N) - ez); return Math.max(dx, dz) + 0.414 * Math.min(dx, dz); };
    g[s] = 0; from[s] = -1; seen[s] = gen; push(s, h(s));
    let ok = false;
    while (hn) {
      const i = pop();
      if (i === e) { ok = true; break; }
      if (done[i] === gen) continue;
      done[i] = gen;
      const c = i % N, r = (i / N) | 0;
      for (const [dx, dz, w] of NB) {
        const cc = c + dx, rr = r + dz;
        if (cc < 0 || rr < 0 || cc >= N || rr >= N) continue;
        const j = rr * N + cc;
        if (blocked[j] || done[j] === gen) continue;
        if (dx && dz && (blocked[r * N + cc] || blocked[rr * N + c])) continue;
        const ng = g[i] + w * (cost[j] + (extra ? extra(j) : 0));
        if (seen[j] !== gen || ng < g[j]) { g[j] = ng; from[j] = i; seen[j] = gen; push(j, ng + h(j)); }
      }
    }
    if (!ok) return null;
    const raw = [];
    for (let i = e; i >= 0; i = from[i]) raw.push([cx(i), cz(i)]);
    raw.reverse();
    const out = [];
    let a = 0;
    while (a < raw.length - 1) {
      let b = Math.min(raw.length - 1, a + 14);
      while (b > a + 1 && !clear(raw[a][0], raw[a][1], raw[b][0], raw[b][1])) b--;
      out.push(raw[b]); a = b;
    }
    return out.length ? out : [raw[raw.length - 1]];
  }
  return { N, cell, find, clear, nearestFree, cx, cz, blocked };
}
