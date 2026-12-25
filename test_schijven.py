#!/usr/bin/env python3
"""Test voor belasting-schijven.html: JS-render vs salaris_calc.py, jaartoggle en statische inhoud."""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import salaris_calc as sc  # noqa: E402

PAGINA = os.path.join(HERE, "belasting-schijven.html")
html = open(PAGINA, encoding="utf-8").read()

fouten = []


def check(cond, msg):
    if not cond:
        fouten.append(msg)


# 1. Eerste regel moet de doctype zijn (geen junk-regel)
check(html.startswith("<!DOCTYPE html>"), "regel 1 is niet <!DOCTYPE html>")

# 2. Jaartoggle: beide jaren aanwezig als <option>, hoogste jaar is statisch gevuld
opties = re.findall(r'<option value="(\d{4})"', html)
check(sorted(opties) == ["2026", "2027"], "opties: %s" % opties)
check(html.count('id="jaar"') == 1, "precies één #jaar-select verwacht")

script = re.search(r"<script>\n    // Cijfers[\s\S]*?</script>", html).group(0)
script = script[len("<script>"):-len("</script>")]

HARNESS = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
eval(src);
const uit = {};
for (const jaar of ['2026', '2027']) {
    const raw = renderYear(jaar);
    const tekst = raw.replace(/<[^>]+>/g, ' ').replace(/&minus;/g, '-').replace(/&times;/g, 'x')
        .replace(/&ndash;/g, '-').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
    const netto = [...raw.matchAll(/Netto:<\/strong> \u20ac([\d.]+) per jaar/g)].map(m => Number(m[1].replace(/\./g, '')));
    uit[jaar] = { raw: raw, tekst: tekst, netto: netto };
}
const RealDate = Date;
global.Date = class extends RealDate {
    constructor(...a) { super(...(a.length ? a : ['2026-12-25T12:00:00Z'])); }
};
const standaardNu = standaardJaar();
global.Date = class extends RealDate {
    constructor(...a) { super(...(a.length ? a : ['2027-01-01T00:10:00Z'])); }
};
const standaardNieuw = standaardJaar();
console.log(JSON.stringify({
    jaren: uit, standaardNu: standaardNu, standaardNieuw: standaardNieuw
}));
"""

tmp = os.path.join(HERE, ".schijven_tmp.js")
open(tmp, "w", encoding="utf-8").write(script)
res = subprocess.run(["node", "-e", HARNESS, tmp, tmp], capture_output=True, text=True)
os.unlink(tmp)
if res.returncode != 0:
    sys.stderr.write(res.stderr)
    sys.exit("node-harnas mislukt")
uit = json.loads(res.stdout)

# 3. Default-jaar volgt het lopende kalenderjaar (25-12-2026 -> 2026, 01-01-2027 -> 2027)
check(uit["standaardNu"] == "2026", "default op 25-12-2026 is %s (verwacht 2026)" % uit["standaardNu"])
check(uit["standaardNieuw"] == "2027", "default op 01-01-2027 is %s (verwacht 2027)" % uit["standaardNieuw"])

# 4. Rekenvoorbeelden in de pagina == salaris_calc.py (witte tabel) / params_full (groene tabel)
for jaar in (2026, 2027):
    pagina_netto = uit["jaren"][str(jaar)]["netto"]
    check(len(pagina_netto) == 3, "%d: 3 rekenvoorbeelden verwacht, %d gevonden" % (jaar, len(pagina_netto)))

    verwacht = []
    for bruto in (36000, 60000):
        verwacht.append(sc.calc_bruto_netto(bruto, jaar)["netto_jaar"])
    # groen voorbeeld: 50.000, AOW-leeftijd bereikt
    g = sc.params_full(jaar, "groen")
    L = 50000
    lh = (g["B1"] * L if L <= g["A2"] else g["C2"] + g["B2"] * (L - g["A2"]) if L <= g["A3"]
          else g["C3"] + g["B3"] * (L - g["A3"]))
    ahk = g["AHK_MAX"] if L <= g["AHK_G1"] else max(0, g["AHK_MAX"] - g["AHK_RATE"] * (L - g["AHK_G1"]))
    ark_max = g["ARK_R1"] * g["ARK_G1"] + g["ARK_R2"] * (g["ARK_G2"] - g["ARK_G1"]) + g["ARK_R3"] * (g["ARK_G3"] - g["ARK_G2"])
    ark = (max(0, ark_max - g["ARK_RATE_OUT"] * (L - g["ARK_G3"])) if g["ARK_G3"] < L < g["ARK_G4"]
           else ark_max if L <= g["ARK_G3"] else 0)
    ouk = g["OUK_MAX"] if L <= g["OUK_G1"] else max(0, g["OUK_MAX"] - g["OUK_RATE"] * (L - g["OUK_G1"]))
    verwacht.append(L - max(0, lh - ahk - ark - ouk))

    for pn, vn in zip(pagina_netto, verwacht):
        check(abs(pn - vn) <= 3,
              "%d: netto in pagina %s wijkt af van python %s (verschil %s)" % (jaar, pn, round(vn), round(pn - vn)))

# 5. Componenten van schijf 1 tellen op tot het schijftarief
for jaar in (2026, 2027):
    for tabel in ("wit", "groen"):
        p = sc.params_full(jaar, tabel)
        som = p["IB_S1"] + p["PREMIE_AOW"] + p["PREMIE_ANW"] + p["WLZ_S1"]
        check(abs(som - p["B1"]) < 1e-9,
              "%d %s: componenten %.4f != schijf 1 %.4f" % (jaar, tabel, som, p["B1"]))
        check(abs(p["AOWANW_S1"] - (p["PREMIE_AOW"] + p["PREMIE_ANW"])) < 1e-9,
              "%d %s: AOWANW_S1 klopt niet" % (jaar, tabel))

# 6. Statische inhoud == renderYear(hoogste jaar) — geen drift tussen prerender en JS
hoogste = max(sc.PARAMS)
blok = re.search(r'<div id="inhoud">(.*?)</div>\s*\n\s*<footer>', html, re.S)
check(blok is not None, "statische inhoud niet gevonden")
if blok:
    statisch = re.sub(r"\s+", " ", blok.group(1)).strip()
    gerenderd = re.sub(r"\s+", " ", uit["jaren"][str(hoogste)]["raw"]).strip()
    check(statisch == gerenderd, "statische inhoud wijkt af van renderYear(%d)" % hoogste)

# 7. Kerncijfers staan in de tekst van beide jaren
kern = {
    2026: ["38.883", "35,75%", "17,85%", "3.115", "1.556", "5.685", "2.840", "2.067", "132.920", "41.123"],
    2027: ["39.337", "35,84%", "17,94%", "3.164", "1.585", "5.791", "2.900", "2.100", "136.740", "41.763"],
}
for jaar, tokens in kern.items():
    tekst = uit["jaren"][str(jaar)]["tekst"]
    for tok in tokens:
        check(tok in tekst, "%d: '%s' niet in de gerenderde tekst" % (jaar, tok))

# 8. Geen oude, onjuiste premie-splitsing meer in de tekst
for jaar in ("2026", "2027"):
    tekst = uit["jaren"][jaar]["tekst"]
    check("9,75% Wlz" not in tekst, "%s: foutieve '9,75%% Wlz' nog aanwezig" % jaar)

if fouten:
    print("SCHIJVEN-TEST MISLUKT")
    for f in fouten:
        print("  - " + f)
    sys.exit(1)

print("default 25-12-2026 -> %s | default 01-01-2027 -> %s" % (uit["standaardNu"], uit["standaardNieuw"]))
for jaar in ("2026", "2027"):
    print("%s netto voorbeelden: %s" % (jaar, ", ".join("EUR %d" % n for n in uit["jaren"][jaar]["netto"])))
print("SCHIJVEN-TEST GESLAAGD")
