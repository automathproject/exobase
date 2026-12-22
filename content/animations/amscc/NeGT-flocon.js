// Exercice NeGT : flocon de von Koch. F_0 est un triangle équilatéral de côté a et
// d'aire A_0 ; à chaque étape, chaque côté est remplacé par quatre côtés trois fois
// plus courts. F_n a 3·4^n côtés de longueur a/3^n, donc P_n = (4/3)^n P_0 → +∞,
// tandis que A_n = A_0 (1 + (1/3) Σ_{k=1}^{n} (4/9)^{k-1}) = A_0 (8/5 − (3/5)(4/9)^n) → (8/5) A_0.
// Le triangle est inscrit dans le cercle de rayon 1 (côté √3) ; toutes les figures y tiennent.
OYMWidgets.define('NeGT-flocon', {
  meta: {
    title: 'Le flocon de von Koch : périmètre infini, aire finie',
    description: "On choisit le nombre d'étapes de construction du flocon de von Koch : la figure se dessine dans le triangle de départ et son cercle circonscrit, et l'on compare le périmètre, multiplié par 4/3 à chaque étape, et l'aire, qui se rapproche de 8/5 de celle du triangle.",
    concepts: ['série géométrique', 'suite géométrique', 'somme géométrique', 'flocon de von Koch', 'fractale'],
    author: 'mnguyen',
    kit: 1,
  },
  intro: `On construit \\(F_n\\) en remplaçant chaque côté de \\(F_{n-1}\\) par quatre côtés
    trois fois plus courts. Faire varier le nombre d'étapes \\(n\\) : à gauche, la figure, dans
    le triangle de départ et son cercle circonscrit (pointillés) ; à droite, le périmètre
    \\(P_n\\) et l'aire \\(A_n\\), rapportés à ceux du triangle.`,
  state: { n: 3 },

  mount(root, { kit, state }) {
    const NMAX = 6;
    const R = 1; // rayon du cercle circonscrit au triangle de départ
    const clampN = (v) => Math.max(0, Math.min(NMAX, Math.round(Number(v) || 0)));
    let n = clampN(state.n);

    // Sommets de F_k, parcourus dans le sens direct : la pointe part vers l'extérieur.
    const cache = [];
    function flocon(k) {
      if (cache[k]) return cache[k];
      let pts = [90, 210, 330].map((d) => [R * Math.cos((d * Math.PI) / 180), R * Math.sin((d * Math.PI) / 180)]);
      for (let e = 0; e < k; e++) {
        const next = [];
        const c = Math.cos(-Math.PI / 3);
        const s = Math.sin(-Math.PI / 3);
        for (let i = 0; i < pts.length; i++) {
          const [ax, ay] = pts[i];
          const [bx, by] = pts[(i + 1) % pts.length];
          const dx = (bx - ax) / 3;
          const dy = (by - ay) / 3;
          next.push([ax, ay], [ax + dx, ay + dy], [ax + dx + c * dx - s * dy, ay + dy + s * dx + c * dy], [ax + 2 * dx, ay + 2 * dy]);
        }
        pts = next;
      }
      cache[k] = pts;
      return pts;
    }
    const perimetre = (k) => (4 / 3) ** k; // P_k / P_0
    const aire = (k) => 8 / 5 - (3 / 5) * (4 / 9) ** k; // A_k / A_0

    const [left, right] = kit.columns(root, { ratio: [1, 1] });

    const P = kit.plot(left, {
      w: 340, h: 340, x: [-1.12, 1.12], y: [-1.12, 1.12], margins: { l: 8, r: 8, t: 8, b: 8 },
      grid: false, zero: false, ticks: { x: [], y: [] }, maxWidth: 380,
      title: 'La figure F_n dans le triangle de départ et son cercle circonscrit',
    });
    const cercle = [];
    for (let i = 0; i <= 120; i++) cercle.push([R * Math.cos((i * Math.PI) / 60), R * Math.sin((i * Math.PI) / 60)]);
    P.poly(P.layer('cercle'), cercle, 'ref');
    P.layer('flocon'); // calque redessiné par draw(), entre le cercle et le triangle
    P.poly(P.layer('triangle'), [...flocon(0), flocon(0)[0]], 'ref');

    const ctl = kit.controls(left, { column: true });
    const sn = kit.slider(ctl, {
      label: "Nombre d'étapes \\(n\\) =", min: 0, max: NMAX, step: 1, value: n, show: (v) => String(v),
      onInput: (v) => { ticker.stop(); n = clampN(v); draw(); },
    });
    const ticker = kit.ticker(900);
    const row = kit.controls(ctl);
    kit.button(row, 'Construire pas à pas ▸', () => {
      n = 0;
      draw();
      ticker.start(() => {
        n += 1;
        draw();
        return n < NMAX;
      });
    });
    kit.button(row, 'Triangle \\(F_0\\)', () => { ticker.stop(); n = 0; draw(); });

    const Q = kit.plot(right, {
      w: 340, h: 260, x: [-0.4, NMAX + 0.4], y: [0, 6], maxWidth: 380, margins: { l: 34, r: 12, t: 12, b: 30 },
      labels: ['\\(n\\)', ''], ticks: { x: [0, 1, 2, 3, 4, 5, 6], y: [0, 1, 2, 3, 4, 5, 6] },
      title: "Périmètre et aire de F_n, rapportés à ceux du triangle, en fonction de n",
    });
    const lim = Q.layer('limite', false);
    Q.line(lim, -0.4, 1.6, NMAX + 0.4, 1.6, 'ref');
    Q.math(lim, -0.35, 1.6, '\\(\\tfrac85\\)', 'm', 'start', 0, -14);
    const out = kit.output(right);

    function draw() {
      sn.set(n);
      const g = P.layer('flocon');
      const pts = flocon(n);
      const d = pts.map((p, i) => `${i ? 'L' : 'M'}${P.X(p[0]).toFixed(1)} ${P.Y(p[1]).toFixed(1)}`).join('') + 'Z';
      kit.svg('path', { d, class: 'gr', style: 'fill:var(--oym-brand-soft);stroke-width:1.6;stroke-linejoin:round' }, g);

      const h = Q.layer('suites');
      const ks = Array.from({ length: n + 1 }, (_, k) => k);
      if (n > 0) {
        Q.poly(h, ks.map((k) => [k, perimetre(k)]), 'path soft');
        Q.poly(h, ks.map((k) => [k, aire(k)]), 'gr soft');
      }
      for (const k of ks) {
        Q.dot(h, k, perimetre(k), k === n ? 7 : 5, 'pt');
        Q.dot(h, k, aire(k), k === n ? 7 : 5, 'pt t');
      }
      Q.math(h, n, perimetre(n), '\\(P_n/P_0\\)', 'o', n > 3 ? 'end' : 'start', n > 3 ? -12 : 10, n > 3 ? 0 : -14);
      Q.math(h, n, aire(n), '\\(A_n/A_0\\)', 't', n > 3 ? 'end' : 'start', n > 3 ? -10 : 10, 16);

      const cotes = 3 * 4 ** n;
      kit.put(out, `<table>
        <tr><td>Nombre de côtés</td><td>\\(3\\times4^{${n}}=${cotes}\\)</td></tr>
        <tr><td>Longueur d'un côté</td><td>\\(a/3^{${n}}=${kit.tn(1 / 3 ** n, 4)}\\,a\\)</td></tr>
        <tr><td>Périmètre</td><td class="o">\\(P_{${n}}=\\left(\\tfrac43\\right)^{${n}}P_0\\approx${kit.tn(perimetre(n), 2)}\\,P_0\\)</td></tr>
        <tr><td>Aire</td><td class="t">\\(A_{${n}}\\approx${kit.tn(aire(n), 4)}\\,A_0\\)</td></tr>
        <tr><td>Écart à l'aire limite</td><td>\\(\\tfrac85A_0-A_{${n}}=\\tfrac35\\left(\\tfrac49\\right)^{${n}}A_0\\approx${kit.tn((3 / 5) * (4 / 9) ** n, 4)}\\,A_0\\)</td></tr>
      </table>`);
    }
    draw();
  },
});
