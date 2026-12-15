// Exercice qGRj, question 4 : f(x, y) = x³ − 3x²y + y³ a pour seul point critique
// (0, 0), où la hessienne est nulle. Sur la droite de direction u = (cos θ, sin θ),
// f(tu) = c(θ)·t³ avec c(θ) = cos³θ − 3cos²θ sin θ + sin³θ : f change de signe en
// traversant l'origine, ou est nulle sur toute la droite, donc (0, 0) n'est pas un
// extremum. Pour θ = 45°, c'est f(x, x) = −x³ de la correction.
// c s'annule pour trois directions (tan θ = 2 cos 40°, 2 cos 80°, 2 cos 160°, racines
// de t³ − 3t + 1) : la surface coupe le plan z = 0 selon trois droites et monte et
// descend trois fois autour de l'origine, une « selle de singe ».
OYMWidgets.define('qGRj-selle-singe', {
  meta: {
    title: "Une selle de singe : pas d'extremum en (0, 0)",
    description: "Surface z = x³ − 3x²y + y³ que l'on fait tourner. On choisit une droite passant par l'origine : la surface y est la cubique c(θ)t³, qui change de signe en 0, donc l'origine n'est ni un maximum ni un minimum.",
    concepts: ['point critique', 'extremum local', 'point selle', 'matrice hessienne', 'fonction de deux variables'],
    author: 'mnguyen',
    kit: 2,
  },
  intro: `Surface \\(z=f(x,y)=x^3-3x^2y+y^3\\) au-dessus de \\([-1,1]^2\\). On choisit
    une droite passant par l'origine, de direction \\(u=(\\cos\\theta,\\sin\\theta)\\) :
    la courbe orange est la surface au-dessus de cette droite (en vert d'eau dans
    le plan \\(z=0\\)), tracée à droite en fonction de \\(t\\).`,
  state: { deg: 45 },

  mount(root, { kit, state }) {
    const f = (x, y) => x ** 3 - 3 * x * x * y + y ** 3;
    const coef = (th) => {
      const a = Math.cos(th);
      const b = Math.sin(th);
      return a ** 3 - 3 * a * a * b + b ** 3;
    };
    // Directions où c s'annule, en degrés dans [0, 180[ : tan θ = 2 cos φ.
    const zeros = [40, 80, 160]
      .map((p) => (Math.atan(2 * Math.cos((p * Math.PI) / 180)) * 180) / Math.PI)
      .map((d) => (d + 180) % 180)
      .sort((p, q) => p - q);
    // Demi-longueur de la droite de direction θ dans le carré [−1, 1]².
    const reach = (th) => 1 / Math.max(Math.abs(Math.cos(th)), Math.abs(Math.sin(th)));

    let deg = Number(state.deg);
    if (!Number.isFinite(deg)) deg = 45;

    const [left, right] = kit.columns(root, { ratio: [3, 2] });
    const S = kit.plot3d(left, {
      w: 440, h: 440, x: [-1, 1], y: [-1, 1], z: [-3, 3], box: [1, 1, 0.8], view: [30, 25],
      labels: ['\\(x\\)', '\\(y\\)', '\\(z\\)'], ticks: { z: [-2, 0, 2] }, maxWidth: 520,
      title: 'Surface z = x³ − 3x²y + y³ au-dessus du carré [−1, 1]²',
    });
    S.surface(S.layer('surface'), f, { n: 30 });
    const g0 = S.layer('zeros');
    for (const d of zeros) {
      const th = (d * Math.PI) / 180;
      const r = reach(th);
      S.line(g0, [-r * Math.cos(th), -r * Math.sin(th), 0], [r * Math.cos(th), r * Math.sin(th), 0], 'ref');
    }

    const views = kit.controls(left);
    kit.button(views, 'Vue initiale', () => S.view(30, 25));
    kit.button(views, 'Vue de dessus', () => S.view(0, 90));
    kit.button(views, 'Au ras du plan \\(z=0\\)', () => S.view(S.angles[0], 4));

    const ctl = kit.controls(right, { column: true });
    const slider = kit.slider(ctl, {
      label: '\\(\\theta\\) =', min: 0, max: 179, step: 1, value: deg,
      show: (v) => `${v}°`,
      onInput: (v) => {
        deg = v;
        draw();
      },
    });
    const presets = kit.controls(ctl);
    const pick = (d) => {
      deg = d;
      slider.set(d);
      draw();
    };
    kit.button(presets, '\\(u\\propto(1,0)\\)', () => pick(0));
    kit.button(presets, '\\(u\\propto(1,1)\\)', () => pick(45));
    kit.button(presets, '\\(u\\propto(0,1)\\)', () => pick(90));
    kit.button(presets, '\\(f\\) nulle sur la droite', () => pick(Math.round(zeros[0])));

    const P = kit.plot(right, {
      w: 320, h: 220, x: [-1.5, 1.5], y: [-3, 3], maxWidth: 380,
      margins: { l: 36, b: 30 }, labels: ['\\(t\\)', '\\(f(tu)\\)'],
      ticks: { x: [-1, 0, 1], y: [-3, -2, -1, 0, 1, 2, 3] },
      title: 'Valeurs de f sur la droite choisie, en fonction de t',
    });
    const out = kit.output(right);
    const status = kit.html('div', { class: 'oym-status' }, right);

    function draw() {
      const th = (deg * Math.PI) / 180;
      const c = coef(th);
      const r = reach(th);
      const [ux, uy] = [Math.cos(th), Math.sin(th)];
      const nul = Math.abs(c) < 0.02;

      const g = S.layer('coupe');
      S.line(g, [-r * ux, -r * uy, 0], [r * ux, r * uy, 0], 'gr', { n: 30 });
      S.curve(g, (t) => [t * ux, t * uy, f(t * ux, t * uy)], -r, r, { cls: 'path', n: 120 });
      S.dot(g, 0, 0, 0, 6, 'pt k', { over: true });

      const h = P.layer('profil');
      P.fn(h, (t) => c * t ** 3, -r, r, 160, 'path');
      P.dot(h, 0, 0, 5, 'pt k');
      if (!nul) {
        P.dot(h, 0.8, c * 0.512, 5, 'pt');
        P.dot(h, -0.8, -c * 0.512, 5, 'pt');
      }

      kit.put(out, `<table>
        <tr><td>\\(u\\)</td><td class="n">(${kit.fmt(ux, 3)} ; ${kit.fmt(uy, 3)})</td></tr>
        <tr><td>\\(c(\\theta)=\\cos^3\\theta-3\\cos^2\\theta\\sin\\theta+\\sin^3\\theta\\)</td><td class="n"><b>${kit.fmt(c, 3)}</b></td></tr>
        <tr><td>\\(f(tu)\\)</td><td class="n">\\(${kit.tn(c, 3)}\\,t^3\\)</td></tr></table>`);
      if (nul) {
        kit.put(status, "\\(c(\\theta)\\) est presque nul : la droite est l'une des trois (en pointillés) où la surface coupe le plan \\(z=0\\). Sur les deux droites voisines, \\(f\\) change de signe.");
      } else {
        kit.put(status, `Sur cette droite, \\(f(tu)=c(\\theta)\\,t^3\\) est ${c > 0 ? 'négative pour \\(t<0\\) et positive pour \\(t>0\\)' : 'positive pour \\(t<0\\) et négative pour \\(t>0\\)'} : aussi près de l'origine que l'on veut, \\(f\\) prend des valeurs plus grandes et plus petites que \\(f(0,0)=0\\). <b>\\((0,0)\\) n'est ni un maximum ni un minimum local.</b>`);
      }
    }

    draw();
  },
});
