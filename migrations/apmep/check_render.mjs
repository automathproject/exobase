// Render check: replicate OpenYourMath's block conversion (preprocessing + pandoc) and KaTeX math rendering.
// Usage: node check_render.mjs <dir-with-tex>
import fs from 'fs';
import path from 'path';
import os from 'os';
import { execFileSync } from 'child_process';

const OYM = '/home/maxime/Documents/COET/git/plateformes/openyourmath-v2';
const utils = await import(path.join(OYM, 'scripts/utils/tex2html-utils.js'));
const { MACRO_REGISTRY } = await import(path.join(OYM, 'src/lib/macros.js'));
const katex = (await import(path.join(OYM, 'node_modules/katex/dist/katex.mjs'))).default;

const macros = {};
for (const m of MACRO_REGISTRY) if ((m.mode ?? 'math') === 'math') macros['\\' + m.name] = m.value;

function blocks(src) {
  const out = [];
  const re = /\\(texte|question|indication|reponse)\{/g;
  let m;
  while ((m = re.exec(src))) {
    let depth = 1, i = re.lastIndex;
    for (; i < src.length && depth > 0; i++) {
      if (src[i] === '\\') { i++; continue; }
      if (src[i] === '{') depth++;
      else if (src[i] === '}') depth--;
    }
    out.push({ type: m[1], body: src.slice(re.lastIndex, i - 1), line: src.slice(0, m.index).split('\n').length });
  }
  return out;
}

const decode = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
const dir = process.argv[2];
let nErr = 0, nBlocks = 0;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'oymcheck-'));
for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.tex')).sort()) {
  const src = fs.readFileSync(path.join(dir, f), 'utf8');
  for (const b of blocks(src)) {
    nBlocks++;
    // OYM extracts tikzpicture before pandoc
    let body = b.body.replace(/\\begin\{tikzpicture\}[\s\S]*?\\end\{tikzpicture\}/g, 'TIKZFIGURE');
    body = utils.wrapAlignWithDollar ? utils.wrapAlignWithDollar(body) : body;
    const pre = utils.preprocessLatex(utils.markItemLabels(utils.expandExercicesCommands(body)));
    const doc = `\\documentclass{article}\n\\usepackage{amsmath}\n\\begin{document}\n${pre}\n\\end{document}\n`;
    const input = path.join(tmp, 'in.tex');
    fs.writeFileSync(input, doc);
    let html = '', log = '';
    try {
      html = execFileSync('pandoc', [input, '-f', 'latex+smart', '-t', 'html', '--mathjax', '--wrap=preserve', '--verbose'],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    } catch (e) { html = e.stdout || ''; log = String(e.stderr || e.message); }
    // capture pandoc's skipped commands (stderr of a successful run)
    try {
      execFileSync('pandoc', [input, '-f', 'latex+smart', '-t', 'html', '--mathjax', '--verbose', '-o', path.join(tmp, 'o.html')],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    } catch (e) { log += String(e.stderr || ''); }
    const errs = [];
    const skipped = (log.match(/Skipped '[^']*'/g) || []).filter(s => !/Skipped '\\(medskip|smallskip|bigskip|vspace|hspace|noindent|centering|hfill|setlength|newline|par|footnotesize|small)\b/.test(s));
    errs.push(...skipped);
    if (/pandoc: |Error/.test(log) && !skipped.length) errs.push('pandoc: ' + log.split('\n').find(l => /rror|pandoc:/.test(l)));
    for (const mm of html.matchAll(/<span class="math (inline|display)">\\[\(\[]([\s\S]*?)\\[\)\]]<\/span>/g)) {
      const tex = decode(mm[2]);
      try { katex.renderToString(tex, { displayMode: mm[1] === 'display', throwOnError: true, macros: { ...macros }, strict: 'ignore', trust: true }); }
      catch (e) { errs.push('KaTeX: ' + e.message.replace(/\s+/g, ' ').slice(0, 160)); }
    }
    const text = decode(html.replace(/<span class="math[\s\S]*?<\/span>/g, '').replace(/<[^>]+>/g, ' '));
    const raw = text.match(/\\[A-Za-z]+/g);
    if (raw) errs.push('LaTeX brut dans le texte : ' + [...new Set(raw)].join(' '));
    if (errs.length) { nErr += errs.length; console.log(`${f}:${b.line} [${b.type}]\n  - ` + [...new Set(errs)].join('\n  - ')); }
  }
}
console.log(`\n${nBlocks} blocs vérifiés, ${nErr} problème(s).`);
