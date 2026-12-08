#!/usr/bin/env node
/**
 * Página de escucha del casting vocal (FASE 4.8, punto 2).
 *
 * Genera un HTML autocontenido (sin CDN, sin servicio) con las muestras de los
 * cuatro personajes, los A/B de casting, el diálogo y una hoja de decisión que
 * guarda en el navegador y exporta como Markdown para devolverla al agente.
 *
 * Lee:
 *   config/voces-elenco.json          casting y licencias
 *   config/locucion-voces-elenco.json guion y etiquetas de las 8 situaciones
 *   storage/audio/voces/manifest.json muestras sintetizadas (rutas, texto, voz)
 *   storage/qa/elenco-voces/metricas-voz.json  F0 medido (opcional)
 *
 * Escribe:
 *   storage/qa/elenco-voces/escucha.html   (fuera de Git: storage/ se ignora)
 *
 * La página es material interno de evaluación: no es una pieza de marca, no se
 * publica y no declara ninguna voz aprobada.
 */
import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const readJson = (p) => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const exists = (p) => fs.existsSync(path.join(root, p));

const casting = readJson('config/voces-elenco.json');
const script = readJson('config/locucion-voces-elenco.json');
const manifestFile = 'storage/audio/voces/manifest.json';
const metricsFile = 'storage/qa/elenco-voces/metricas-voz.json';
const outFile = 'storage/qa/elenco-voces/escucha.html';

if (!exists(manifestFile)) {
  console.error(`Falta ${manifestFile}. Correr primero: node scripts/build-voice-cast.mjs`);
  process.exit(1);
}

const manifest = readJson(manifestFile);
const metrics = exists(metricsFile) ? readJson(metricsFile) : null;
const pageDir = path.dirname(outFile);

/* ------------------------------------------------------------------ */
/* utilidades                                                          */
/* ------------------------------------------------------------------ */

const esc = (s) =>
  String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

/** Ruta del repo -> URL relativa a la página, codificada para file:// */
const url = (p) => {
  const rel = path.relative(pageDir, p).split(path.sep).join('/');
  return encodeURI(rel);
};

const secs = (s) => (s == null ? '—' : `${s.toFixed(2)} s`);
const hz = (v) => (v == null ? '—' : `${String(v).replace('.', ',')} Hz`);

const licenseLabel = (lic) => {
  if (!lic) return '—';
  const map = {
    'Apache-2.0': 'Apache-2.0',
    'CC0 1.0': 'CC0 1.0',
    Unlicense: 'Unlicense (dominio público)',
    'CC BY 3.0': 'CC BY 3.0 · atribución',
    'CC BY-SA 4.0': 'CC BY-SA 4.0 · atribución y compartir igual',
  };
  return map[lic] ?? lic;
};

const statusText = {
  'en-uso-p1': 'En uso desde P1 · registro en revisión',
  candidata: 'Candidata · sin aprobación',
  aprobada: 'Aprobada',
  rechazada: 'Rechazada en escucha · reemplazar',
  'en-ajuste': 'En ajuste · naturalidad',
};

const categoryOrder = script.categories.map((c) => c.id);
const categoryLabel = Object.fromEntries(script.categories.map((c) => [c.id, c.label]));

const characters = script.characters.map((id) => {
  const voice = casting.voices[id];
  const entries = manifest.entries
    .filter((e) => e.character === id && !e.scene)
    .sort((a, b) => categoryOrder.indexOf(a.sample) - categoryOrder.indexOf(b.sample));
  const detail = metrics?.characters?.[id] ?? null;
  return { id, voice, entries, detail };
});

const abDir = 'storage/audio/voces/_casting';
const abFiles = exists(abDir)
  ? fs.readdirSync(path.join(root, abDir)).filter((f) => f.endsWith('.wav')).sort()
  : [];

const scene = manifest.scenes?.[0] ?? null;
const avatarOf = (id) => `storage/blender/characters/${id}/renders/animkit/expr_rest.png`;

const variantsFile = 'storage/qa/elenco-voces/variantes/variantes.json';
const variants = exists(variantsFile) ? readJson(variantsFile) : null;

/* ------------------------------------------------------------------ */
/* bloques                                                             */
/* ------------------------------------------------------------------ */

const summaryRows = characters
  .map(({ id, voice, detail }) => {
    const alt = voice.alternative ? `<br><span class="muted">A/B: ${esc(voice.alternative.voice)}</span>` : '';
    return `<tr>
      <td><strong>${esc(voice.name)}</strong><br><span class="muted">${esc(voice.role)}</span></td>
      <td>${esc(voice.voice)}${alt}</td>
      <td>${esc(voice.language)} · ${esc(voice.quality)}${voice.speaker != null ? ` · spk ${esc(voice.speaker)}` : ''}</td>
      <td>${esc(licenseLabel(voice.license?.datasetLicense))}</td>
      <td class="num">${hz(detail?.f0_median_hz)}</td>
      <td class="num">${detail?.words_per_min ? `${String(detail.words_per_min).replace('.', ',')} ppm` : '—'}</td>
      <td>${esc(statusText[voice.status] ?? voice.status)}</td>
    </tr>`;
  })
  .join('\n');

const characterCards = characters
  .map(({ id, voice, entries, detail }) => {
    const rows = entries
      .map((e, i) => {
        const label = categoryLabel[e.sample] ?? e.sample;
        return `<li class="sample" data-audio="${i}">
          <div class="sample-head">
            <span class="tag">${esc(label)}</span>
            <span class="muted">${secs(e.duration)} · ${esc(e.voice)}${e.preset && e.preset !== 'rest' ? ` · preset ${esc(e.preset)}` : ''}</span>
          </div>
          <p class="line">${esc(e.text)}</p>
          <audio controls preload="none" src="${url(e.file)}"></audio>
        </li>`;
      })
      .join('\n');

    const lic = voice.license ?? {};
    const attribution = lic.attribution
      ? `<p class="attribution"><strong>Atribución obligatoria:</strong> ${esc(lic.attribution)}</p>`
      : `<p class="muted small">Sin atribución obligatoria (${esc(licenseLabel(lic.datasetLicense))}).</p>`;

    return `<section class="card character" id="${esc(id)}">
      <header class="char-head">
        <img class="avatar" src="${url(avatarOf(id))}" alt="${esc(voice.name)} en reposo">
        <div>
          <h2>${esc(voice.name)} <span class="muted small">· ${esc(voice.role)}</span></h2>
          <p class="muted small">${esc(voice.intent)}</p>
          <p class="small"><strong>${esc(voice.voice)}</strong> · ${esc(voice.language)} ·
            ${esc(voice.quality)}${voice.speaker != null ? ` · speaker ${esc(voice.speaker)}` : ''}</p>
          <p class="small">F0 mediana ${hz(detail?.f0_median_hz)}
            ${detail ? `(p10 ${hz(detail.f0_p10_hz)} – p90 ${hz(detail.f0_p90_hz)})` : ''}
            · ${detail?.samples ?? entries.length} muestras · voz sonora
            ${detail?.voiced_ratio != null ? Math.round(detail.voiced_ratio * 100) + ' %' : '—'}</p>
          ${attribution}
        </div>
      </header>
      <div class="toolbar">
        <button type="button" class="playall" data-character="${esc(id)}">Escuchar las ${entries.length} seguidas</button>
        <span class="muted small" data-status="${esc(id)}"></span>
      </div>
      <ol class="samples">
${rows}
      </ol>
    </section>`;
  })
  .join('\n');

const abBlock = abFiles.length
  ? `<section class="card" id="ab">
      <h2>A/B de casting</h2>
      <p class="muted small">Misma frase, otra voz. Sirve para decidir el registro de Rafa y el de Bruno
        sin cambiar el guion. Estos archivos no son parte de las 36 muestras.</p>
      ${abFiles
        .map(
          (f) => `<div class="abrow">
            <audio controls preload="none" src="${url(path.join(abDir, f))}"></audio>
            <code>${esc(f)}</code>
          </div>`
        )
        .join('\n')}
    </section>`
  : '';

const sceneBlock = scene
  ? `<section class="card" id="dialogo">
      <h2>Diálogo · ${esc(scene.label)}</h2>
      <p class="muted small">${esc(scene.lines.length)} turnos, ${secs(scene.duration)}.
        Es el germen del anuncio del punto 3, no una pieza publicable.</p>
      <audio controls preload="none" src="${url(scene.file)}"></audio>
      <ol class="timeline">
        ${scene.lines
          .map(
            (l) => `<li>
              <span class="time">${l.at.toFixed(2)}–${l.end.toFixed(2)} s</span>
              <span class="who">${esc(casting.voices[l.character]?.name ?? l.character)}</span>
              <span>${esc(l.text)}</span>
            </li>`
          )
          .join('\n')}
      </ol>
    </section>`
  : '';

const variantsBlock = variants
  ? `<section class="card" id="naturalidad">
      <h2>Ajuste de naturalidad</h2>
      <p class="muted small">La escucha del ${esc(variants.generatedAt?.slice(0, 10) ?? '')} puntuó las cuatro
        voces con 2: «natural, amigable, corrida y sobre todo nada robótico». Piper no tiene control de
        emoción, pero tres perillas mueven la prosodia. Estos barridos prueban esa hipótesis sobre la misma
        frase de conversación: no cambia el texto, solo la perilla.</p>
      <table>
        <thead><tr><th>Perfil</th><th class="num">Velocidad</th><th class="num">Variación</th>
          <th class="num">Fonemas</th><th class="num">Pausa</th></tr></thead>
        <tbody>
          ${variants.profiles
            .map(
              (p) => `<tr><td>${esc(p.label)}</td>
                <td class="num">${p.delta?.length_scale ? (p.delta.length_scale > 0 ? '+' : '') + p.delta.length_scale : '—'}</td>
                <td class="num">${p.delta?.noise_scale ? '+' + p.delta.noise_scale : '—'}</td>
                <td class="num">${p.delta?.noise_w ? '+' + p.delta.noise_w : '—'}</td>
                <td class="num">${p.delta?.sentence_silence ? p.delta.sentence_silence : '—'}</td></tr>`
            )
            .join('\n')}
        </tbody>
      </table>
      <p class="muted small">«Base» es lo que ya se escuchó arriba. Las variantes se escriben en
        <code>storage/qa/elenco-voces/variantes/</code>.</p>
      ${Object.entries(variants.characters ?? {})
        .map(
          ([id, ch]) => `<h3 style="margin-top:22px">${esc(ch.name)} <span class="muted small">· ${esc(ch.voice)}</span></h3>
          <ol class="samples">
            ${ch.samples
              .map(
                (s) => `<li class="sample">
                  <div class="sample-head"><span class="tag">${esc(s.label)}</span>
                    <span class="muted small">${secs(s.duration)} · noise ${s.params.noise_scale} ·
                      fonemas ${s.params.noise_w} · pausa ${s.params.sentence_silence} s ·
                      velocidad ${s.params.length_scale}</span></div>
                  <audio controls preload="none" src="${url(s.file)}"></audio>
                </li>`
              )
              .join('\n')}
          </ol>`
        )
        .join('\n')}
      ${
        variants.proposals?.length
          ? `<h3 style="margin-top:26px">Propuestas de voz (decisión pendiente)</h3>
          <p class="muted small">Cambian la voz del personaje, no solo la perilla. Se juzgan contra la
            versión vigente que está arriba.</p>
          ${variants.proposals
            .map(
              (p) => `<div class="sample">
                <div class="sample-head"><span class="tag">${esc(p.label)}</span>
                  <span class="muted small">${secs(p.duration)}${p.pitch ? ` · ${p.pitch > 0 ? '+' : ''}${p.pitch} st` : ''}</span></div>
                <p class="small muted">${esc(p.note)}</p>
                <audio controls preload="none" src="${url(p.file)}"></audio>
              </div>`
            )
            .join('\n')}`
          : ''
      }
    </section>`
  : '';

const decisionRows = characters
  .map(({ id, voice }) => {
    const options = [voice.voice];
    if (voice.alternative?.voice) options.push(voice.alternative.voice);
    const radios = options
      .map(
        (v, i) => `<label class="opt"><input type="radio" name="voz-${esc(id)}" value="${esc(v)}"${
          i === 0 ? '' : ''
        }> ${esc(v)}</label>`
      )
      .join('');
    return `<tr data-char="${esc(id)}">
      <td><strong>${esc(voice.name)}</strong><br><span class="muted small">${esc(voice.voice)}${
        voice.alternative ? ` / ${esc(voice.alternative.voice)}` : ''
      }</span></td>
      <td>${radios}</td>
      <td><select name="puntaje-${esc(id)}">
        <option value="">—</option>
        ${[1, 2, 3, 4, 5].map((n) => `<option value="${n}">${n}</option>`).join('')}
      </select></td>
      <td><input type="text" name="motivo-${esc(id)}" placeholder="por qué sí o por qué no"></td>
    </tr>`;
  })
  .join('\n');

/* ------------------------------------------------------------------ */
/* HTML                                                               */
/* ------------------------------------------------------------------ */

const generated = new Date().toISOString().slice(0, 10);

const html = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Servi · Escucha del casting vocal (FASE 4.8)</title>
<style>
  :root {
    --crema: #FAF7F2;
    --oscuro: #0D0B08;
    --linea: #E3D9CB;
    --suave: #6B5F52;
    --papel: #FFFFFF;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 32px 20px 64px;
    background: var(--crema);
    color: var(--oscuro);
    font: 16px/1.55 "Segoe UI", system-ui, -apple-system, sans-serif;
  }
  main { max-width: 1040px; margin: 0 auto; }
  h1 { font-size: 30px; line-height: 1.2; margin: 0 0 6px; }
  h2 { font-size: 21px; margin: 0 0 8px; }
  p { margin: 6px 0; }
  .muted { color: var(--suave); }
  .small { font-size: 13px; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .card {
    background: var(--papel);
    border: 1px solid var(--linea);
    border-radius: 14px;
    padding: 20px 22px;
    margin: 18px 0;
  }
  .banner {
    border-left: 4px solid var(--oscuro);
    background: #FFF9EC;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 18px 0;
    font-size: 15px;
  }
  .banner strong { text-transform: uppercase; letter-spacing: .04em; font-size: 13px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--linea); vertical-align: top; }
  th { font-size: 12px; text-transform: uppercase; letter-spacing: .05em; color: var(--suave); }
  .char-head { display: flex; gap: 18px; align-items: flex-start; }
  .avatar { width: 104px; height: 182px; object-fit: cover; object-position: top center;
            border-radius: 12px; border: 1px solid var(--linea); background: var(--crema); }
  .samples { list-style: none; padding: 0; margin: 12px 0 0; }
  .sample { border-top: 1px solid var(--linea); padding: 12px 0 6px; }
  .sample-head { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; }
  .tag { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: .05em;
         background: var(--crema); border: 1px solid var(--linea); border-radius: 999px; padding: 2px 10px; }
  .line { margin: 6px 0 8px; }
  audio { width: 100%; max-width: 460px; height: 34px; }
  .sample.playing { background: #FFF9EC; }
  .toolbar { display: flex; gap: 12px; align-items: center; margin-top: 14px; flex-wrap: wrap; }
  button {
    font: inherit; font-size: 14px; padding: 7px 14px; border-radius: 999px;
    border: 1px solid var(--oscuro); background: var(--oscuro); color: var(--crema); cursor: pointer;
  }
  button.ghost { background: transparent; color: var(--oscuro); }
  button:hover { opacity: .88; }
  .timeline { padding-left: 0; list-style: none; }
  .timeline li { border-top: 1px solid var(--linea); padding: 8px 0; display: grid;
                 grid-template-columns: 110px 90px 1fr; gap: 10px; font-size: 14px; }
  .time { font-variant-numeric: tabular-nums; color: var(--suave); }
  .who { font-weight: 600; }
  .abrow { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin: 10px 0; }
  code { font-size: 12px; color: var(--suave); }
  .opt { display: inline-flex; gap: 6px; align-items: center; margin-right: 14px; }
  select, input[type="text"], input[type="date"] {
    font: inherit; font-size: 14px; padding: 6px 8px; border: 1px solid var(--linea);
    border-radius: 8px; background: var(--papel); color: var(--oscuro); width: 100%;
  }
  .attribution { font-size: 13px; background: var(--crema); border-radius: 8px; padding: 8px 10px; }
  footer { margin-top: 28px; font-size: 13px; color: var(--suave); }
  .copyarea { width: 100%; min-height: 120px; font-family: ui-monospace, Consolas, monospace;
              font-size: 12px; padding: 10px; border: 1px solid var(--linea); border-radius: 8px; }
  @media (max-width: 720px) {
    .char-head { flex-direction: column; }
    .avatar { width: 84px; height: 148px; }
    .timeline li { grid-template-columns: 1fr; }
    table { font-size: 13px; }
  }
  @media print { button, textarea { display: none; } .card { break-inside: avoid; } }
</style>
</head>
<body>
<main>
  <h1>Escucha del casting vocal · FASE 4.8</h1>
  <p class="muted">Rafa, Mateo, Doris y Bruno · cuatro voces Piper sintetizadas en local · costo $0.00.
    Generado el ${generated} por <code>scripts/build-listening-page.mjs</code>.</p>

  <div class="banner">
    <strong>${
      casting.listening
        ? `Escucha del ${esc(casting.listening.date)} (${esc(casting.listening.evaluator)}): ninguna voz aprobada.`
        : 'Ninguna voz está aprobada.'
    }</strong>
    ${
      casting.listening
        ? `${esc(casting.listening.result)} Las cuatro voces están en revisión: nada de lo que suena acá es una pieza publicable ni un testimonio.`
        : 'Esto es material de evaluación, no una pieza publicable ni un testimonio.'
    }
    La aprobación es auditiva: se escucha, se puntúa y se registra abajo.
  </div>

  <section class="card">
    <h2>Cómo escuchar</h2>
    <ul>
      <li>Auriculares, volumen cómodo, sin música de fondo. Las muestras están a −16 LUFS.</li>
      <li>Primero el personaje aislado; después el diálogo. La voz que sirve es la que sostiene el
        personaje <em>conversando</em>, no la que suena mejor sola.</li>
      <li>Palabras testigo para el acento: «cerrado», «cocina», «zapato», «grifería», «gasfitero», «breaker».</li>
      <li>El registro medido no decide: F0 describe una distribución, no un timbre. Se anota lo que se oye.</li>
    </ul>
  </section>

  <section class="card">
    <h2>Casting declarado</h2>
    <table>
      <thead><tr><th>Personaje</th><th>Voz</th><th>Idioma</th><th>Licencia del dataset</th>
        <th class="num">F0 mediana</th><th class="num">Ritmo</th><th>Estado</th></tr></thead>
      <tbody>
${summaryRows}
      </tbody>
    </table>
    <p class="muted small" style="margin-top:10px">F0 por YIN sobre todas las tramas sonoras de las ocho
      situaciones de cada personaje (<code>tools/verify/voice_metrics.py --manifest</code>).
      Referencia de habla adulta: hombre ≈ 85–155 Hz, mujer ≈ 165–255 Hz.</p>
  </section>

${characterCards}

${variantsBlock}

${abBlock}

${sceneBlock}

  <section class="card" id="decision">
    <h2>Hoja de decisión</h2>
    <p class="muted small">Se guarda en este navegador mientras no se borre. Al terminar, copiá el resumen
      y devolvelo: con eso se edita <code>config/voces-elenco.json</code> y se regenera la cadena.
      Se puntúa 1–5 (5 = sirve tal cual para el personaje y el público de Junín).</p>
    <p><label class="small">Fecha de la escucha
      <input type="date" id="fecha" style="width:auto"></label>
      <label class="small" style="margin-left:16px">Escuchado por
      <input type="text" id="oyente" placeholder="nombre" style="width:180px"></label></p>
    <table>
      <thead><tr><th>Personaje</th><th>Voz aprobada</th><th>Puntaje</th><th>Motivo</th></tr></thead>
      <tbody>
${decisionRows}
      </tbody>
    </table>
    <p><label class="small">Notas generales (acento, edad percibida, qué habría que cambiar)<br>
      <input type="text" id="notas" placeholder="opcional"></label></p>
    <div class="toolbar">
      <button type="button" id="copiar">Copiar resumen</button>
      <button type="button" class="ghost" id="descargar">Descargar .md</button>
      <button type="button" class="ghost" id="borrar">Borrar borrador</button>
      <span class="muted small" id="estado-guardado"></span>
    </div>
    <textarea class="copyarea" id="resumen" readonly placeholder="El resumen aparece acá."></textarea>
  </section>

  <footer>
    <p>Material interno de QA. No se publica, no se envía a clientes y no reemplaza la escucha.
      Audio en <code>storage/audio/voces/</code> y <code>storage/qa/elenco-voces/</code> (fuera de Git).
      Guion y parámetros: <code>config/locucion-voces-elenco.json</code> y <code>config/voces-elenco.json</code>.
      Protocolo completo: <code>docs/produccion/VOCES_ELENCO.md</code> §9.</p>
  </footer>
</main>

<script>
(function () {
  var KEY = 'servi-casting-${esc(casting.updated || generated)}';
  var chars = ${JSON.stringify(
    characters.map(({ id, voice }) => ({
      id,
      name: voice.name,
      voice: voice.voice,
      alternative: voice.alternative?.voice ?? null,
    }))
  )};

  /* --- reproducción secuencial por personaje --- */
  var playing = null;
  function stopAll() {
    document.querySelectorAll('audio').forEach(function (a) { a.pause(); });
    document.querySelectorAll('.sample.playing').forEach(function (s) { s.classList.remove('playing'); });
    document.querySelectorAll('[data-status]').forEach(function (s) { s.textContent = ''; });
    playing = null;
  }
  document.querySelectorAll('.playall').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-character');
      var card = document.getElementById(id);
      var audios = Array.prototype.slice.call(card.querySelectorAll('audio'));
      var status = card.querySelector('[data-status]');
      if (playing === id) { stopAll(); return; }
      stopAll();
      playing = id;
      var i = 0;
      function next() {
        if (playing !== id || i >= audios.length) { stopAll(); return; }
        var a = audios[i];
        var li = a.closest('.sample');
        document.querySelectorAll('.sample.playing').forEach(function (s) { s.classList.remove('playing'); });
        li.classList.add('playing');
        status.textContent = 'muestra ' + (i + 1) + ' de ' + audios.length;
        a.play();
        a.onended = function () { i += 1; next(); };
      }
      next();
    });
  });
  document.querySelectorAll('.sample audio').forEach(function (a) {
    a.addEventListener('play', function () {
      if (playing) return;
      document.querySelectorAll('.sample.playing').forEach(function (s) { s.classList.remove('playing'); });
      a.closest('.sample').classList.add('playing');
    });
    a.addEventListener('pause', function () {
      if (!playing) a.closest('.sample').classList.remove('playing');
    });
  });

  /* --- borrador local --- */
  function load() {
    try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; }
  }
  function save(data) {
    try { localStorage.setItem(KEY, JSON.stringify(data)); return true; } catch (e) { return false; }
  }
  function collect() {
    var data = { fecha: document.getElementById('fecha').value,
                 oyente: document.getElementById('oyente').value,
                 notas: document.getElementById('notas').value, voces: {} };
    chars.forEach(function (c) {
      var radio = document.querySelector('input[name="voz-' + c.id + '"]:checked');
      data.voces[c.id] = {
        voz: radio ? radio.value : '',
        puntaje: document.querySelector('select[name="puntaje-' + c.id + '"]').value,
        motivo: document.querySelector('input[name="motivo-' + c.id + '"]').value
      };
    });
    return data;
  }
  function apply(data) {
    if (!data) return;
    if (data.fecha) document.getElementById('fecha').value = data.fecha;
    if (data.oyente) document.getElementById('oyente').value = data.oyente;
    if (data.notas) document.getElementById('notas').value = data.notas;
    chars.forEach(function (c) {
      var v = data.voces && data.voces[c.id];
      if (!v) return;
      if (v.voz) {
        var r = document.querySelector('input[name="voz-' + c.id + '"]' + '[value="' + v.voz + '"]');
        if (r) r.checked = true;
      }
      document.querySelector('select[name="puntaje-' + c.id + '"]').value = v.puntaje || '';
      document.querySelector('input[name="motivo-' + c.id + '"]').value = v.motivo || '';
    });
    render();
  }
  function render() {
    var d = collect();
    var lines = ['## Decisión de casting · escucha del elenco', ''];
    lines.push('- Fecha: ' + (d.fecha || '(sin fecha)'));
    lines.push('- Escuchado por: ' + (d.oyente || '(sin nombre)'));
    lines.push('');
    lines.push('| Personaje | Voz aprobada | Puntaje | Motivo |');
    lines.push('|---|---|---|---|');
    chars.forEach(function (c) {
      var v = d.voces[c.id] || {};
      lines.push('| ' + c.name + ' | ' + (v.voz || '☐ sin decidir') + ' | ' + (v.puntaje || '—') + ' | ' + (v.motivo || '') + ' |');
    });
    if (d.notas) { lines.push(''); lines.push('Notas: ' + d.notas); }
    var out = lines.join('\\n');
    document.getElementById('resumen').value = out;
    var ok = save(d);
    document.getElementById('estado-guardado').textContent = ok ? 'borrador guardado' : 'sin almacenamiento local: usá Descargar .md';
    return out;
  }

  document.querySelectorAll('#decision input, #decision select').forEach(function (el) {
    el.addEventListener('input', render);
    el.addEventListener('change', render);
  });

  document.getElementById('copiar').addEventListener('click', function () {
    var text = render();
    var done = function () { document.getElementById('estado-guardado').textContent = 'resumen copiado'; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () {
        document.getElementById('resumen').select(); document.execCommand('copy'); done();
      });
    } else {
      document.getElementById('resumen').select(); document.execCommand('copy'); done();
    }
  });

  document.getElementById('descargar').addEventListener('click', function () {
    var blob = new Blob([render() + '\\n'], { type: 'text/markdown;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'decision-casting-' + (document.getElementById('fecha').value || '${generated}') + '.md';
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
  });

  document.getElementById('borrar').addEventListener('click', function () {
    if (!confirm('¿Borrar el borrador guardado en este navegador?')) return;
    try { localStorage.removeItem(KEY); } catch (e) {}
    document.querySelectorAll('input[type="radio"]').forEach(function (r) { r.checked = false; });
    document.querySelectorAll('select').forEach(function (s) { s.value = ''; });
    document.querySelectorAll('#decision input[type="text"]').forEach(function (i) { i.value = ''; });
    document.getElementById('fecha').value = '';
    render();
  });

  apply(load());
  if (!document.getElementById('fecha').value) document.getElementById('fecha').value = '${generated}';
  render();
})();
</script>
</body>
</html>
`;

fs.mkdirSync(path.dirname(path.join(root, outFile)), { recursive: true });
fs.writeFileSync(path.join(root, outFile), html, 'utf8');

/* ------------------------------------------------------------------ */
/* verificación: cada archivo referenciado existe                      */
/* ------------------------------------------------------------------ */
const refs = [...html.matchAll(/src="([^"]+)"/g)].map((m) => m[1]);
const missing = refs
  .map((r) => decodeURI(r))
  .filter((r) => !fs.existsSync(path.join(root, pageDir, r)));

console.log(`@@PAGE@@ ${outFile} · ${(html.length / 1024).toFixed(1)} KB · ${refs.length} audios/imágenes`);
console.log(`@@PAGE@@ personajes ${characters.length} · muestras ${characters.reduce((n, c) => n + c.entries.length, 0)} · A/B ${abFiles.length} · escena ${scene ? 1 : 0}`);
if (missing.length) {
  console.error(`@@PAGE@@ FALTAN ${missing.length} archivos:`);
  missing.forEach((m) => console.error('  -', m));
  process.exit(1);
}
console.log('@@PAGE@@ ok: todos los archivos referenciados existen');
