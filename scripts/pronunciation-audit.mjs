/**
 * Auditoría de pronunciación del sistema de voz.
 *
 * No sintetiza audio: consulta a espeak-ng (el fonemizador que usa Piper) y
 * compara la transcripción IPA con la esperada. Así los errores de acentuación
 * se detectan por texto y no "de oído".
 *
 * Qué controla:
 * - cada palabra del lexicón: que su IPA coincida con la registrada;
 * - cada línea del guion: que no queden nasales finales [m] sospechosas ni
 *   deslizamientos [iʲ] en la conjunción «y»;
 * - que las reglas del lexicón efectivamente cambien la transcripción.
 *
 * Uso:
 *   node scripts/pronunciation-audit.mjs
 *   node scripts/pronunciation-audit.mjs --config config/locucion-p1e.json
 *   node scripts/pronunciation-audit.mjs --json
 */

import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { args, root } from './lib.mjs';

const options = args();
const lexiconFile = path.join(root, String(options.lexicon ?? 'config/locucion-lexicon.json'));
const scriptFile = path.join(root, String(options.config ?? 'config/locucion-p1e.json'));

const lexicon = JSON.parse(fs.readFileSync(lexiconFile, 'utf8'));
const script = JSON.parse(fs.readFileSync(scriptFile, 'utf8'));
const voice = lexicon.voice ?? 'es-419';

/** Pide a Python la transcripción IPA de una lista de frases. */
function phonemize(texts) {
  const payload = JSON.stringify(texts);
  const python = `
import json, sys
from piper.phonemize_espeak import EspeakPhonemizer
phonemizer = EspeakPhonemizer()
texts = json.loads(sys.stdin.read())
out = []
for text in texts:
    sentences = phonemizer.phonemize(${JSON.stringify(voice)}, text)
    out.append(["".join(sentence) for sentence in sentences])
json.dump(out, sys.stdout, ensure_ascii=False)
`;
  const result = spawnSync('python', ['-c', python], {
    input: payload,
    encoding: 'utf8',
    env: { ...process.env, PYTHONUTF8: '1' }
  });
  if (result.status !== 0) {
    throw new Error(`espeak-ng falló:\n${result.stderr}`);
  }
  return JSON.parse(result.stdout);
}

function applyRules(text) {
  let out = text;
  for (const rule of lexicon.rules ?? []) {
    out = out.replace(new RegExp(rule.pattern, 'g'), rule.replace);
  }
  return out.replace(/\s+/g, ' ').trim();
}

const words = lexicon.words ?? [];
const rawWords = words.map((word) => word.written);
const lines = script.lines ?? [];
const rawLines = lines.map((line) => line.text);
const normalizedLines = rawLines.map(applyRules);

const ipaWords = phonemize(rawWords);
const ipaLines = phonemize(rawLines);
const ipaLinesNormalized = phonemize(normalizedLines);

const problems = [];
const report = [];

/* 1. Palabras del lexicón ------------------------------------------------ */
words.forEach((word, index) => {
  const actual = (ipaWords[index] ?? []).join(' ');
  const expected = word.ipa;
  const ok = !expected || actual.includes(expected);
  report.push({ kind: 'word', id: word.written, expected, actual, ok });
  if (!ok) {
    problems.push(`«${word.written}»: se esperaba [${expected}] y espeak-ng produce [${actual}].`);
  }
});

/* 2. Líneas completas ---------------------------------------------------- */
function sentenceIssues(ipa, lineId) {
  const found = [];
  if (/tambjˈem/.test(ipa)) {
    found.push(`«también» termina en [m] en ${lineId}.`);
  }
  if (/\biʲ ˈ?[ií]/.test(ipa)) {
    found.push(`«y» sin convertir a «e» ante /i/ en ${lineId}.`);
  }
  return found;
}

lines.forEach((line, index) => {
  const before = (ipaLines[index] ?? []).join(' | ');
  const after = (ipaLinesNormalized[index] ?? []).join(' | ');
  const issues = sentenceIssues(after, line.id);
  const changed = before !== after;
  report.push({ kind: 'line', id: line.id, before, after, changed, issues });
  problems.push(...issues);
});

/* 3. Las reglas deben tener efecto -------------------------------------- */
for (const rule of lexicon.rules ?? []) {
  const sample = rule.example?.split('→')[0]?.trim();
  if (!sample) continue;
  const [before, after] = phonemize([sample, applyRules(sample)]);
  const changed = (before ?? []).join('') !== (after ?? []).join('');
  report.push({ kind: 'rule', id: rule.id, before: (before ?? []).join(' | '), after: (after ?? []).join(' | '), ok: changed });
  if (!changed) problems.push(`La regla «${rule.id}» no cambia la transcripción de su ejemplo.`);
}

if (options.json === true) {
  console.log(JSON.stringify({ voice, report, problems }, null, 2));
} else {
  console.log(`Voz fonemizada: ${voice}\n`);

  console.log('Palabras del lexicón');
  for (const row of report.filter((item) => item.kind === 'word')) {
    console.log(`  ${row.ok ? 'OK  ' : 'MAL '} ${row.id.padEnd(14)} [${row.actual}]`);
  }

  console.log('\nLíneas');
  for (const row of report.filter((item) => item.kind === 'line')) {
    console.log(`  ${row.issues.length ? 'REV ' : 'OK  '} ${row.id}${row.changed ? ' (normalizada)' : ''}`);
    console.log(`        ${row.after}`);
    if (row.changed) console.log(`        antes: ${row.before}`);
  }

  console.log('\nReglas');
  for (const row of report.filter((item) => item.kind === 'rule')) {
    console.log(`  ${row.ok ? 'OK  ' : 'MAL '} ${row.id}: ${row.before} → ${row.after}`);
  }

  if (problems.length) {
    console.log(`\n${problems.length} problema(s):`);
    problems.forEach((item) => console.log(`  - ${item}`));
  } else {
    console.log('\nSin problemas de pronunciación detectados.');
  }
}

process.exit(problems.length ? 1 : 0);
