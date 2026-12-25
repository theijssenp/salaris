// Test: index.html calculator-JS in beide belastingjaren tegen salaris_calc.py
const fs = require('fs');
const cp = require('child_process');

const html = fs.readFileSync('/home/pieter/hodc/salaris-beroepen/index.html', 'utf8');
const blocks = html.match(/<script>[\s\S]*?<\/script>/g) || [];
const inline = blocks.filter(b => b.includes('const PARAMS'));
if (inline.length !== 1) { console.error('inline script niet gevonden'); process.exit(1); }
const script = inline[0].replace(/^<script>/, '').replace(/<\/script>$/, '');

function makeEl() {
  return {
    style: {}, className: '', innerHTML: '', textContent: '', value: '',
    classList: { toggle() {}, add() {}, remove() {} },
    addEventListener() {},
  };
}

function run(jaar, bruto, periode, aow) {
  const els = {};
  const id = k => els[k] || (els[k] = makeEl());
  id('jaar').value = String(jaar);
  id('bruto').value = String(bruto);
  id('periode').value = periode;
  id('aow').value = aow;
  global.document = {
    getElementById: id,
    querySelectorAll: () => [],
  };
  eval(script);
  return {
    nettoJaar: els['netto-jaar'].textContent,
    nettoMaand: els['netto-maand'].textContent,
    lh: els['lh-maand'].textContent,
    eff: els['eff-tarief'].textContent,
    tabel: els['tabelText'].textContent,
    paramsWit: els['params-wit'].innerHTML,
    paramsGroen: els['params-groen'].innerHTML,
  };
}

// Python-referentie (witte tabel, jaar-specifiek)
function pyNetto(brutoJaar, jaar) {
  const out = cp.execSync(`python3 -c "import salaris_calc as s; r=s.calc_bruto_netto(${brutoJaar}, ${jaar}); print(r['netto_jaar'], r['loonheffing_netto_jaar'])"`,
    { cwd: '/home/pieter/hodc/salaris-beroepen' }).toString().trim().split(' ');
  return { netto: parseFloat(out[0]), lh: parseFloat(out[1]) };
}

function parseNL(s) {
  return parseFloat(s.replace('€', '').replace(/\./g, '').replace(',', '.'));
}

let ok = true;
for (const jaar of [2027, 2026]) {
  for (const brutoMaand of [1500, 2000, 3000, 4000, 5000, 7000, 12000]) {
    const r = run(jaar, brutoMaand, 'maand', 'nee');
    const ref = pyNetto(brutoMaand * 12, jaar);
    const jsNetto = parseNL(r.nettoJaar);
    const jsLh = parseNL(r.lh) * 12;
    const dNetto = Math.abs(jsNetto - ref.netto);
    const dLh = Math.abs(jsLh - ref.lh);
    const good = dNetto < 0.02 && dLh < 0.15;
    if (!good) ok = false;
    console.log(`${jaar} ${String(brutoMaand).padStart(5)}/mnd  py=${ref.netto.toFixed(2)}  js=${jsNetto.toFixed(2)}  lh py=${ref.lh.toFixed(2)} js=${jsLh.toFixed(2)}  ${good ? 'OK' : 'FOUT'}  [${r.tabel}]`);
  }
}

// groene tabel: 2026 max AHK 1556 / ARK 2840 / OUK 2067; 2027 max AHK 1585 / OUK 2100
const g26 = run(2026, 3000, 'maand', 'ja');
const g27 = run(2027, 3000, 'maand', 'ja');
console.log('groen 2026 3000/mnd ->', g26.nettoMaand, '|', g26.tabel);
console.log('groen 2027 3000/mnd ->', g27.nettoMaand, '|', g27.tabel);
if (g26.nettoMaand === g27.nettoMaand) { console.error('FOUT: groen 2026 == 2027'); ok = false; }

// paneelteksten moeten het juiste jaar tonen
const p27 = run(2027, 3000, 'maand', 'nee');
const p26 = run(2026, 3000, 'maand', 'nee');
console.log('\n--- params-wit 2027 ---\n' + p27.paramsWit.replace(/<br>/g, '\n').replace(/<[^>]+>/g, ''));
console.log('\n--- params-wit 2026 ---\n' + p26.paramsWit.replace(/<br>/g, '\n').replace(/<[^>]+>/g, ''));
if (!p27.paramsWit.includes('39.337') || !p26.paramsWit.includes('38.883')) { console.error('FOUT: paneel toont verkeerde schijf'); ok = false; }
if (!p27.paramsWit.includes('3.164') || !p26.paramsWit.includes('3.115')) { console.error('FOUT: paneel toont verkeerde AHK'); ok = false; }
if (!p27.paramsGroen.includes('2.100') || !p26.paramsGroen.includes('2.067')) { console.error('FOUT: paneel toont verkeerde OUK'); ok = false; }

// dropdown-default in de HTML zelf
if (!/<option value="2027" selected>/.test(html)) { console.error('FOUT: 2027 niet default in dropdown'); ok = false; }

console.log(ok ? '\nJAAR-TOGGLE TEST GESLAAGD' : '\nJAAR-TOGGLE TEST GEFALGD');
process.exit(ok ? 0 : 1);
