#!/usr/bin/env python3
"""
Genereert belasting-schijven.html (jaaragnostische pagina met jaartoggle).

Bron van alle cijfers: salaris_calc.PARAMS + salaris_calc.GROEN (via params_full()).
Werkwijze:
  1. DATA (JSON) uit salaris_calc voor elk bekend jaar, witte + groene tabel.
  2. HTML-skelet met de jaar-switcher (default = het lopende kalenderjaar; valt terug
     op het hoogste bekende jaar).
  3. De statische inhoud wordt voor-gerenderd met de eigen JS-renderfunctie (node),
     zodat crawlers zonder JS het hoogste jaar zien en er maar één renderer is.

Volgend jaar: voeg het jaar toe aan PARAMS + GROEN in salaris_calc.py en draai
    python3 build_schijven.py
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import salaris_calc  # noqa: E402

OUT = os.path.join(HERE, "belasting-schijven.html")

NAV = """        <nav>
            <a href="/">Calculator</a>
            <a href="/dga-salaris.html">DGA salaris</a>
            <a href="/dga-loonaangifte.html">DGA loonaangifte</a>
            <a href="/salaris-per-beroep.html">Salaris per beroep</a>
            <a href="/cao-salarisschalen-2026.html">CAO schalen</a>
            <a href="/belasting-schijven.html">Belasting schijven</a>
            <a href="/hoe-bereken-je-netto-salaris.html">Hoe bereken je netto?</a>
            <a href="/faq.html">Veelgestelde vragen</a>
            <a href="/over-ons.html">Over ons</a>
        </nav>"""

BRON = {
    2026: "Cijferbijlage bij de Nieuwsbrief Loonheffingen 2026, uitgave 3 (3 maart 2026)",
    2027: "Cijferbijlage bij de Nieuwsbrief Loonheffingen 2027, uitgave 1 (10 december 2026)",
}


def bouw_data():
    data = {}
    for jaar in sorted(salaris_calc.PARAMS):
        wit = salaris_calc.params_full(jaar, "wit")
        groen = salaris_calc.params_full(jaar, "groen")
        entry = {"bron": BRON.get(jaar, "Belastingdienst")}
        for naam, p in (("wit", wit), ("groen", groen)):
            entry[naam] = {
                "label": "Witte tabel" if naam == "wit" else "Groene tabel",
                "groen": naam == "groen",
                "a2": p["A2"], "a3": p["A3"], "a2b": p["A2B"],
                "b1": p["B1"], "b2": p["B2"], "b3": p["B3"],
                "c2": p["C2"], "c3": p["C3"],
                "ib1": p["IB_S1"], "aow": p["PREMIE_AOW"], "anw": p["PREMIE_ANW"], "wlz": p["WLZ_S1"],
                "AHK_MAX": p["AHK_MAX"], "AHK_G1": p["AHK_G1"], "AHK_G2": p["AHK_G2"], "AHK_RATE": p["AHK_RATE"],
                "ARK_G1": p["ARK_G1"], "ARK_G2": p["ARK_G2"], "ARK_G3": p["ARK_G3"], "ARK_G4": p["ARK_G4"],
                "ARK_R1": p["ARK_R1"], "ARK_R2": p["ARK_R2"], "ARK_R3": p["ARK_R3"],
                "ARK_RATE_OUT": p["ARK_RATE_OUT"], "ARK_MAX": p["ARK_MAX"],
                "OUK_MAX": p["OUK_MAX"], "OUK_G1": p["OUK_G1"], "OUK_G2": p["OUK_G2"], "OUK_RATE": p["OUK_RATE"],
            }
        data[str(jaar)] = entry
    return data


PAGE = r"""<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Belasting Schijven 2027 en 2026 Nederland - Tarieven en Grenzen Uitgelegd</title>
    <meta name="description" content="Belasting schijven in Nederland: tarieven en grenzen voor 2027 en 2026, witte en groene tabel, heffingskortingen en arbeidskorting. Met rekenvoorbeelden. De pagina volgt automatisch het lopende belastingjaar.">
    <meta name="robots" content="index, follow">
    <link rel="canonical" href="https://salaris.hodc.nl/belasting-schijven.html">
    <meta property="og:type" content="article">
    <meta property="og:title" content="Belasting Schijven 2027 en 2026 Nederland - Tarieven en Grenzen">
    <meta property="og:description" content="Alle belasting schijven voor 2027 en 2026 duidelijk uitgelegd met rekenvoorbeelden.">
    <meta property="og:locale" content="nl_NL">
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Article",
      "headline": "Belasting Schijven 2027 en 2026 Nederland",
      "description": "Belasting schijven in Nederland voor 2027 en 2026: tarieven, grenzen, witte en groene tabel, heffingskorting, arbeidskorting en ouderenkorting.",
      "url": "https://salaris.hodc.nl/belasting-schijven.html",
      "inLanguage": "nl-NL",
      "publisher": { "@type": "Organization", "name": "salaris.hodc.nl" }
    }
    </script>

    <style>
        :root {
            --primary: #1a56db; --bg: #f8fafc; --card-bg: #ffffff;
            --text: #1e293b; --text-light: #64748b; --success: #16a34a;
            --green-bg: #f0fdf4; --green-border: #bbf7d0; --border: #e2e8f0;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--bg); color: var(--text); min-height: 100vh; padding: 20px; line-height: 1.7;
        }
        .container { max-width: 700px; margin: 0 auto; }
        nav { display: flex; gap: 20px; justify-content: center; padding: 12px 0; margin-bottom: 10px; flex-wrap: wrap; }
        nav a { color: var(--primary); text-decoration: none; font-size: 0.9rem; font-weight: 500; }
        nav a:hover { text-decoration: underline; }
        .header { text-align: center; margin-bottom: 20px; padding: 20px 0 10px; }
        .header h1 { font-size: 1.8rem; color: var(--primary); margin-bottom: 6px; }
        .header p { color: var(--text-light); font-size: 0.95rem; }
        .jaar-switch { display: flex; justify-content: center; align-items: center; gap: 10px; margin-top: 14px; }
        .jaar-switch label { font-size: 0.85rem; color: var(--text-light); font-weight: 600; }
        .jaar-switch select {
            font-size: 0.95rem; padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border);
            background: var(--card-bg); color: var(--text); font-weight: 600; cursor: pointer;
        }
        .jaar-hint { text-align: center; color: var(--text-light); font-size: 0.82rem; margin-top: 8px; }
        .jaar-hint button {
            background: none; border: none; color: var(--primary); font-size: 0.82rem;
            text-decoration: underline; cursor: pointer; font-weight: 600;
        }
        .card {
            background: var(--card-bg); border-radius: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08); padding: 28px; margin-bottom: 20px;
        }
        .card h2 { font-size: 1.3rem; color: var(--primary); margin-bottom: 12px; }
        .card h3 { font-size: 1.05rem; color: var(--text); margin-top: 18px; margin-bottom: 6px; }
        .card p { font-size: 0.92rem; color: var(--text-light); margin-bottom: 10px; }
        .card p.small { font-size: 0.85rem; color: var(--text-light); }
        .card ul { list-style: none; padding: 0; }
        .card ul li { font-size: 0.92rem; color: var(--text-light); padding: 6px 0; padding-left: 24px; position: relative; }
        .card ul li::before { content: '\2192'; position: absolute; left: 0; color: var(--primary); font-weight: 600; }
        .example-box { background: var(--green-bg); border: 1px solid var(--green-border); border-radius: 8px; padding: 16px; margin: 12px 0; font-size: 0.9rem; color: var(--text); }
        .example-box strong { color: #15803d; }
        .example-box .line { padding: 2px 0; }
        table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 0.9rem; }
        th { text-align: left; padding: 10px 12px; background: var(--bg); color: var(--text-light); font-weight: 600; border-bottom: 2px solid var(--border); }
        td { padding: 10px 12px; border-bottom: 1px solid var(--border); color: var(--text); }
        .btn-calc { display: inline-block; background: var(--primary); color: white; padding: 12px 28px; border-radius: 8px; text-decoration: none; font-weight: 600; margin-top: 16px; }
        .btn-calc:hover { background: #1549b8; }
        .bron { font-size: 0.8rem; color: var(--text-light); margin-top: 12px; }
        footer { text-align: center; padding: 20px 0; color: var(--text-light); font-size: 0.82rem; }
        footer a { color: var(--primary); text-decoration: none; }
        footer a:hover { text-decoration: underline; }
        @media (max-width: 500px) { .header h1 { font-size: 1.4rem; } .card { padding: 20px; } }
    </style>

<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6426090550720509"
     crossorigin="anonymous"></script>
</head>
<body>
    <div class="container">

__NAV__

        <div class="header">
            <h1>Belasting Schijven <span id="jaar-kop">__HOOGSTE__</span></h1>
            <p>Nederlandse inkomstenbelasting: tarieven, grenzen en heffingskortingen</p>
            <div class="jaar-switch">
                <label for="jaar">Belastingjaar</label>
                <select id="jaar">__OPTIONS__</select>
            </div>
            <div class="jaar-hint" id="jaar-hint"></div>
        </div>

        <div id="inhoud">__CONTENT__</div>

        <footer>
            <p>&copy; <span id="jaar-copy">__HOOGSTE__</span> salaris.hodc.nl &middot; <a href="/privacy-policy.html">Privacybeleid</a> &middot; <a href="/over-ons.html">Over ons</a></p>
            <p>Deze calculator is een hulpmiddel en geen fiscaal advies.</p>
        </footer>

    </div>

<script>
    // Cijfers komen uit salaris_calc.py (params_full): 1 bron voor calculator en deze pagina.
    var SCHIJVEN = __DATA__;

    function eur(n) {
        return '\u20ac' + Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    }
    function eur2(n) {
        var neg = n < 0; n = Math.abs(n);
        var f = n.toFixed(2).split('.');
        return (neg ? '-' : '') + '\u20ac' + f[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ',' + f[1];
    }
    function pr(x) {
        var v = Math.round(x * 100000) / 1000;
        var s = Math.abs(v * 100 - Math.round(v * 100)) < 1e-6 ? v.toFixed(2) : v.toFixed(3);
        return s.replace('.', ',') + '%';
    }

    function fLh(L, t) {
        if (L <= t.a2) return t.b1 * L;
        if (L <= t.a3) return t.c2 + t.b2 * (L - t.a2);
        return t.c3 + t.b3 * (L - t.a3);
    }
    function fAhk(L, t) {
        if (L <= t.AHK_G1) return t.AHK_MAX;
        if (L <= t.AHK_G2) return Math.max(0, t.AHK_MAX - t.AHK_RATE * (L - t.AHK_G1));
        return 0;
    }
    function fArk(L, t) {
        if (L <= 0) return 0;
        if (L <= t.ARK_G1) return t.ARK_R1 * L;
        if (L <= t.ARK_G2) return t.ARK_R1 * t.ARK_G1 + t.ARK_R2 * (L - t.ARK_G1);
        if (L <= t.ARK_G3) return t.ARK_R1 * t.ARK_G1 + t.ARK_R2 * (t.ARK_G2 - t.ARK_G1) + t.ARK_R3 * (L - t.ARK_G2);
        if (L < t.ARK_G4) return Math.max(0, t.ARK_MAX - t.ARK_RATE_OUT * (L - t.ARK_G3));
        return 0;
    }
    function fOuk(L, t) {
        if (!t.OUK_MAX) return 0;
        if (L <= t.OUK_G1) return t.OUK_MAX;
        if (L <= t.OUK_G2) return Math.max(0, t.OUK_MAX - t.OUK_RATE * (L - t.OUK_G1));
        return 0;
    }

    // Regel met de opbouw van een bedrag, afhankelijk van de band waarin L valt.
    function opbouwArk(L, t) {
        var b1 = t.ARK_R1 * t.ARK_G1;
        if (L <= t.ARK_G1) {
            return pr(t.ARK_R1) + ' &times; ' + eur(L) + ' = ' + eur(fArk(L, t));
        }
        if (L <= t.ARK_G2) {
            return eur(b1) + ' + ' + pr(t.ARK_R2) + ' &times; (' + eur(L) + ' &minus; ' + eur(t.ARK_G1) + ') = ' + eur(fArk(L, t));
        }
        if (L <= t.ARK_G3) {
            var b2 = t.ARK_R2 * (t.ARK_G2 - t.ARK_G1);
            return eur(b1) + ' + ' + eur(b2) + ' + ' + pr(t.ARK_R3) + ' &times; (' + eur(L) + ' &minus; ' + eur(t.ARK_G2) + ') = ' + eur(fArk(L, t));
        }
        if (L < t.ARK_G4) {
            return eur(t.ARK_MAX) + ' &minus; ' + pr(t.ARK_RATE_OUT) + ' &times; (' + eur(L) + ' &minus; ' + eur(t.ARK_G3) + ') = ' + eur(fArk(L, t));
        }
        return 'boven ' + eur(t.ARK_G4) + ': ' + eur(0);
    }

    function voorbeeldHtml(bruto, tabel, jaar, titel) {
        var t = SCHIJVEN[jaar][tabel];
        var lh = fLh(bruto, t), ahk = fAhk(bruto, t), ark = fArk(bruto, t), ouk = fOuk(bruto, t);
        var kortingen = ahk + ark + ouk;
        var nettoLh = Math.max(0, lh - kortingen);
        var netto = bruto - nettoLh;
        var h = '<h3>' + titel + '</h3><div class="example-box">';
        if (bruto <= t.a2) {
            h += '<div class="line"><strong>Loonheffing:</strong> ' + pr(t.b1) + ' &times; ' + eur(bruto) + ' = ' + eur(lh) + '</div>';
        } else {
            h += '<div class="line"><strong>Schijf 1:</strong> ' + pr(t.b1) + ' &times; ' + eur(t.a2) + ' = ' + eur(t.b1 * t.a2) + '</div>';
            if (bruto <= t.a3) {
                h += '<div class="line"><strong>Schijf 2:</strong> ' + pr(t.b2) + ' &times; (' + eur(bruto) + ' &minus; ' + eur(t.a2) + ') = ' + eur(t.b2 * (bruto - t.a2)) + '</div>';
            }
            h += '<div class="line"><strong>Loonheffing bruto:</strong> ' + eur(lh) + '</div>';
        }
        if (bruto <= t.AHK_G1) {
            h += '<div class="line"><strong>Algemene heffingskorting:</strong> ' + eur(ahk) + ' (maximum)</div>';
        } else if (bruto <= t.AHK_G2) {
            h += '<div class="line"><strong>Algemene heffingskorting:</strong> ' + eur(t.AHK_MAX) + ' &minus; ' + pr(t.AHK_RATE) + ' &times; (' + eur(bruto) + ' &minus; ' + eur(t.AHK_G1) + ') = ' + eur(ahk) + '</div>';
        } else {
            h += '<div class="line"><strong>Algemene heffingskorting:</strong> ' + eur(0) + ' (volledig afgebouwd)</div>';
        }
        h += '<div class="line"><strong>Arbeidskorting:</strong> ' + opbouwArk(bruto, t) + '</div>';
        if (t.OUK_MAX) {
            h += '<div class="line"><strong>Ouderenkorting:</strong> ' + eur(ouk) + '</div>';
        }
        h += '<div class="line"><strong>Netto loonheffing:</strong> ' + eur(lh) + ' &minus; ' + eur(kortingen) + ' = ' + eur(nettoLh) + '</div>';
        h += '<div class="line"><strong>Netto:</strong> ' + eur(netto) + ' per jaar, ' + eur2(netto / 12) + ' per maand</div>';
        h += '</div>';
        return h;
    }

    function renderYear(jaar) {
        var d = SCHIJVEN[jaar];
        var w = d.wit, g = d.groen;
        var h = '';

        h += '<div class="card">';
        h += '<h2>De drie belasting schijven in ' + jaar + '</h2>';
        h += '<p>In Nederland werkt de inkomstenbelasting met een progressief systeem: hoe meer je verdient, '
           + 'hoe hoger het percentage over het deel van je inkomen dat in een hogere schijf valt. '
           + 'Niet je hele inkomen wordt zwaarder belast, alleen het deel boven de schijfgrens.</p>';
        h += '<p>Voor ' + jaar + ' gelden deze tarieven (loonbelasting, en in schijf 1 inclusief premies volksverzekeringen):</p>';
        h += '<table><tr><th>Schijf</th><th>Inkomen (jaar)</th><th>Onder AOW-leeftijd</th><th>AOW-leeftijd bereikt</th></tr>' + '';
        h += '<tr><td>1</td><td>' + eur(0) + ' &ndash; ' + eur(w.a2) + '</td><td>' + pr(w.b1) + '</td><td>' + pr(g.b1) + '</td></tr>';
        h += '<tr><td>2</td><td>' + eur(w.a2) + ' &ndash; ' + eur(w.a3) + '</td><td>' + pr(w.b2) + '</td><td>' + pr(g.b2) + '</td></tr>';
        h += '<tr><td>3</td><td>&gt; ' + eur(w.a3) + '</td><td>' + pr(w.b3) + '</td><td>' + pr(g.b3) + '</td></tr>';
        h += '</table>';
        h += '<p><strong>Let op:</strong> de premies volksverzekeringen (AOW, Anw en Wlz) worden alleen in schijf 1 '
           + 'geheven. In schijf 2 en 3 betaal je alleen loonbelasting, daarom is het tarief in de witte en de groene '
           + 'tabel daar gelijk.</p>';
        h += '<p class="small">Ben je geboren in 1945 of eerder? Dan geldt voor schijf 1 een afwijkende grens van '
           + eur(g.a2b) + ' en loopt schijf 2b tot ' + eur(w.a3) + ' tegen ' + pr(g.b2) + '.</p>';
        h += '<p class="bron">Bron: <em>' + d.bron + '</em>.</p>';
        h += '</div>';

        h += '<div class="card">';
        h += '<h2>Witte tabel vs groene tabel</h2>';
        h += '<h3>Witte tabel (onder AOW-leeftijd)</h3>';
        h += '<p>De witte tabel geldt voor iedereen die de AOW-leeftijd nog niet heeft bereikt; dat is de '
           + 'standaardsituatie voor werkenden. In schijf 1 betaal je ' + pr(w.b1) + ': ' + pr(w.ib1)
           + ' inkomstenbelasting plus ' + pr(w.aow) + ' AOW-premie, ' + pr(w.anw) + ' Anw-premie en '
           + pr(w.wlz) + ' Wlz-premie.</p>';
        h += '<h3>Groene tabel (AOW-leeftijd bereikt)</h3>';
        h += '<p>De groene tabel geldt voor iedereen die de AOW-leeftijd heeft bereikt, ongeacht het geboortejaar. '
           + 'In schijf 1 betaal je ' + pr(g.b1) + ': ' + pr(g.ib1) + ' inkomstenbelasting, ' + pr(g.anw)
           + ' Anw-premie en ' + pr(g.wlz) + ' Wlz-premie. De AOW-premie (' + pr(w.aow) + ') vervalt, de Anw- en '
           + 'Wlz-premie blijven wel verschuldigd. Ook de heffingskortingen zijn in de groene tabel ongeveer half zo '
           + 'hoog, en AOW-gerechtigden krijgen de ouderenkorting erbij.</p>';
        h += '<p class="small">Voor wie in 1945 of eerder is geboren loopt schijf 1 in de groene tabel tot '
           + eur(g.a2b) + '; deze pagina rekent met de grens voor geboren in 1946 of later (' + eur(g.a2) + ').</p>';
        h += '</div>';

        h += '<div class="card">';
        h += '<h2>Heffingskortingen in ' + jaar + '</h2>';
        h += '<p>Naast de schijven zijn er kortingen die je netto te betalen belasting verlagen.</p>';
        h += '<h3>Algemene heffingskorting (AHK)</h3>';
        h += '<p>Iedereen in Nederland krijgt de AHK. Het maximum is ' + eur(w.AHK_MAX) + ' per jaar in de witte tabel '
           + 'en ' + eur(g.AHK_MAX) + ' in de groene tabel. Boven een inkomen van ' + eur(w.AHK_G1) + ' wordt de '
           + 'korting afgebouwd met ' + pr(w.AHK_RATE) + ' per euro extra inkomen (' + pr(g.AHK_RATE) + ' in de groene '
           + 'tabel), tot nihil bij ' + eur(w.AHK_G2) + '.</p>';
        h += '<h3>Arbeidskorting (ARK)</h3>';
        h += '<p>De ARK is alleen voor mensen met loon uit dienstbetrekking en verloopt in drie opbouwbanden met '
           + 'daarna een afbouw. Bedragen voor de witte tabel:</p>';
        h += '<ul>';
        h += '<li>Tot ' + eur(w.ARK_G1) + ': ' + pr(w.ARK_R1) + ' van je inkomen (maximaal ' + eur(w.ARK_R1 * w.ARK_G1) + ')</li>';
        h += '<li>' + eur(w.ARK_G1) + ' &ndash; ' + eur(w.ARK_G2) + ': ' + pr(w.ARK_R2) + ' over het deel erboven</li>';
        h += '<li>' + eur(w.ARK_G2) + ' &ndash; ' + eur(w.ARK_G3) + ': ' + pr(w.ARK_R3) + ' over het deel erboven</li>';
        h += '<li>Bij ' + eur(w.ARK_G3) + ': het maximum van ' + eur(w.ARK_MAX) + '</li>';
        h += '<li>Daarboven: afbouw met ' + pr(w.ARK_RATE_OUT) + ' per euro, tot ' + eur(0) + ' bij ' + eur(w.ARK_G4) + '</li>';
        h += '</ul>';
        h += '<p class="small">In de groene tabel liggen de percentages ongeveer de helft lager ('
           + pr(g.ARK_R1) + ' / ' + pr(g.ARK_R2) + ' / ' + pr(g.ARK_R3) + '), is het maximum ' + eur(g.ARK_MAX)
           + ' en is de afbouw ' + pr(g.ARK_RATE_OUT) + '.</p>';
        h += '<h3>Ouderenkorting (alleen groene tabel)</h3>';
        h += '<p>Voor mensen met de AOW-leeftijd is er een extra ouderenkorting van maximaal ' + eur(g.OUK_MAX)
           + '. Die wordt afgebouwd met ' + pr(g.OUK_RATE) + ' boven ' + eur(g.OUK_G1) + ' en is nihil boven '
           + eur(g.OUK_G2) + '.</p>';
        h += '</div>';

        h += '<div class="card">';
        h += '<h2>Rekenvoorbeelden ' + jaar + '</h2>';
        h += voorbeeldHtml(36000, 'wit', jaar, 'Voorbeeld 1: ' + eur(36000) + ' bruto per jaar, onder AOW-leeftijd');
        h += voorbeeldHtml(60000, 'wit', jaar, 'Voorbeeld 2: ' + eur(60000) + ' bruto per jaar, onder AOW-leeftijd');
        h += voorbeeldHtml(50000, 'groen', jaar, 'Voorbeeld 3: ' + eur(50000) + ' bruto per jaar, AOW-leeftijd bereikt');
        h += '<p>De bedragen zijn afgerond op hele euro\'s; de calculator rekent met de exacte percentages.</p>';
        h += '</div>';

        h += '<div class="card">';
        h += '<h2>Meer weten?</h2>';
        h += '<p>Wil je direct weten wat je netto overhoudt? De <a href="/">salaris calculator</a> rekent met dezelfde '
           + 'parameters als deze pagina, voor ' + jaar + '.</p>';
        h += '<a class="btn-calc" href="/">Bereken mijn netto salaris</a>';
        h += '</div>';

        return h;
    }

    // Default = het lopende kalenderjaar; valt terug op het hoogste jaar dat we kennen.
    function standaardJaar() {
        var nu = new Date().getFullYear();
        if (SCHIJVEN[String(nu)]) return String(nu);
        var jaren = Object.keys(SCHIJVEN).map(Number).sort(function (a, b) { return b - a; });
        return String(jaren[0]);
    }

    function toon(jaar) {
        document.getElementById('inhoud').innerHTML = renderYear(jaar);
        document.getElementById('jaar-kop').textContent = jaar;
        document.getElementById('jaar-copy').textContent = jaar;
        var nu = String(new Date().getFullYear());
        var hint = document.getElementById('jaar-hint');
        if (jaar !== nu && SCHIJVEN[nu]) {
            hint.innerHTML = 'Je bekijkt ' + jaar + '; het lopende belastingjaar is ' + nu
                + '. <button type="button" id="naar-nu">Bekijk ' + nu + '</button>';
            document.getElementById('naar-nu').addEventListener('click', function () {
                document.getElementById('jaar').value = nu;
                toon(nu);
            });
        } else {
            hint.innerHTML = 'Deze pagina staat op het lopende belastingjaar en verspringt automatisch op 1 januari.';
        }
    }

    function boot() {
        var sel = document.getElementById('jaar');
        sel.value = standaardJaar();
        toon(sel.value);
        sel.addEventListener('change', function () { toon(sel.value); });
    }

    if (typeof document !== 'undefined' && document.getElementById('jaar')) boot();
</script>
</body>
</html>
"""


def prerender(hoogste, data):
    """Render de statische inhoud met de eigen JS-renderfunctie (node)."""
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(PAGE.replace("__NAV__", NAV)
                  .replace("__DATA__", json.dumps(data, ensure_ascii=False, indent=1))
                  .replace("__OPTIONS__", "".join(
                      '<option value="%d">%d</option>' % (j, j) for j in sorted(map(int, data), reverse=True)))
                  .replace("__HOOGSTE__", str(hoogste))
                  .replace("__CONTENT__", ""))
    tmp.close()
    script = """const fs=require('fs');
const html=fs.readFileSync(%s,'utf8');
const m=html.match(/<script>\\n    \\/\\/ Cijfers[\\s\\S]*?<\\/script>/);
if(!m) throw new Error('app-script niet gevonden');
const src=m[0].replace(/^<script>/,'').replace(/<\\/script>$/,'');
eval(src);
process.stdout.write(renderYear('%d'));
""" % (json.dumps(tmp.name), hoogste)
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True)
    os.unlink(tmp.name)
    if res.returncode != 0:
        sys.stderr.write(res.stderr)
        sys.exit("node-prerender mislukt")
    return res.stdout


def main():
    data = bouw_data()
    hoogste = max(int(j) for j in data)
    content = prerender(hoogste, data)
    html = (PAGE.replace("__NAV__", NAV)
                .replace("__DATA__", json.dumps(data, ensure_ascii=False, indent=1))
                .replace("__OPTIONS__", "".join(
                    '<option value="%d"%s>%d</option>' % (j, " selected" if j == hoogste else "", j)
                    for j in sorted(map(int, data), reverse=True)))
                .replace("__HOOGSTE__", str(hoogste))
                .replace("__CONTENT__", content))
    io.open(OUT, "w", encoding="utf-8").write(html)
    print("OK: %s (%d bytes), jaren %s, statisch gevuld met %d"
          % (os.path.basename(OUT), len(html), sorted(map(int, data)), hoogste))


if __name__ == "__main__":
    main()
