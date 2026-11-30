# -*- coding: utf-8 -*-
"""Engelse nieuwsrubriek: en/news.html, en/news-<jjjj-mm>.html, en/news-module-<id>.html en en/news.xml.
Data: tools/nieuws.json (feiten, bronnen) + tools/nieuws-en.json (vertaling per Nederlandse titel). Wordt via exec geladen na tools/bouw-engels.py."""
NEN = json.load(open(R + 'tools/nieuws-en.json', encoding='utf-8'))

def e_item(i):
    t = NEN['items'].get(i['titel'])
    if t is None:  # nog niet vertaald: toon het Nederlandse bericht en meld het bij het bouwen
        print('WAARSCHUWING: geen Engelse vertaling in tools/nieuws-en.json voor:', i['titel'])
        t = {'titel': i['titel'], 'tekst': i['tekst'], 'praktijk': i.get('praktijk'), 'label': i['label'], 'bron': [n for n, _ in i['bron']]}
    return dict(i, titel_en=t['titel'], tekst_en=t['tekst'], praktijk_en=t['praktijk'], label_en=t['label'], bron_en=[(n, u) for n, (_, u) in zip(t['bron'], i['bron'])])
def e_id(i): return i['datum'] + '-' + slug(i['titel_en'])[:60].rstrip('-')
def e_mpad(mm): return f'news-{mm}.html'
def e_modpad(mid): return f'news-module-{mid}.html'
def e_mnaam(mm): j, m = mm.split('-'); return f'{MAANDEN_EN[int(m) - 1]} {j}'
E_MONTHS = [dict(m, items=[e_item(i) for i in m['items']]) for m in NIEUWS]
NB_NOOT_E = ('    <p class="klein">General information, not advice. Every item is based on an official source and summarised in our own words; always consult the source itself before making decisions. '
             'Do you see an error or miss something? Email <a href="mailto:info@dfobv.nl">info@dfobv.nl</a>. This English version is a convenience translation of the Dutch original; rules and exams are Dutch.</p>')

def e_item_html(i, kop='h3'):
    mods = i.get('modules', [])
    mtxt = 'All modules' if len(mods) >= 9 else ' · '.join(f'<a href="module-{m}.html">Wft {html.escape(NAAM_E[m])}</a>' for m in mods)
    return (f'    <article class="nb-item" id="{e_id(i)}">\n'
            f'      <p class="nb-meta"><span class="nb-label">{html.escape(i["label_en"])}</span> <time datetime="{i["datum"]}">{en_datum(i["datum"])}</time></p>\n'
            f'      <{kop}>{html.escape(i["titel_en"])}</{kop}>\n      <p>{html.escape(i["tekst_en"])}</p>\n'
            + (f'      <p class="nb-praktijk"><strong>What does this mean for you?</strong> {html.escape(i["praktijk_en"])}</p>\n' if i.get('praktijk_en') else '')
            + '      <p class="nb-bron"><strong>Source:</strong> ' + ' · '.join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(n)}</a>' for n, u in i['bron_en']) + '</p>\n'
            + (f'      <p class="nb-mods"><strong>Relevant for:</strong> {mtxt}</p>\n' if mtxt else '') + '    </article>\n')

def ld_news_e(pad, titel, omschrijving, items, datum):
    return {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': titel, 'description': omschrijving, 'inLanguage': 'en', 'dateModified': datum, 'url': canon_e(pad),
         'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'url': f'{canon_e(e_mpad(i["datum"][:7]))}#{e_id(i)}', 'name': i['titel_en']} for n, i in enumerate(items)]}},
        *[{'@type': 'NewsArticle', '@id': f'{canon_e(e_mpad(i["datum"][:7]))}#{e_id(i)}', 'headline': i['titel_en'], 'description': i['tekst_en'][:300], 'datePublished': i['datum'], 'dateModified': i['datum'],
           'inLanguage': 'en', 'author': {'@type': 'Organization', 'name': 'DFO BV', 'url': 'https://www.dfobv.nl/'}, 'publisher': {'@id': SITE + '#dfo'},
           'mainEntityOfPage': f'{canon_e(e_mpad(i["datum"][:7]))}#{e_id(i)}', 'isBasedOn': [u for _, u in i['bron_en']]} for i in items]]}

for n, m in enumerate(E_MONTHS):
    pad = e_mpad(m['maand']); naam = e_mnaam(m['maand'])
    nieuwer = E_MONTHS[n - 1] if n > 0 else None; ouder = E_MONTHS[n + 1] if n + 1 < len(E_MONTHS) else None
    dat = max(i['datum'] for i in m['items']); k = len(m['items'])
    inh = (f'    <p class="lead">{html.escape(NEN["maanden"].get(m["maand"], m["samenvatting"]))}</p>\n'
           f'    <p class="meta-regel">{k} {"item" if k == 1 else "items"} · reference date for legislation {PEIL_EN}</p>\n'
           + ''.join(e_item_html(i, 'h2') for i in m['items'])
           + '    <nav class="nb-blader" aria-label="Other months">' + (f'<a href="{e_mpad(ouder["maand"])}">← {e_mnaam(ouder["maand"])}</a>' if ouder else '<span></span>')
           + '<a href="news.html">All months</a>' + (f'<a href="{e_mpad(nieuwer["maand"])}">{e_mnaam(nieuwer["maand"])} →</a>' if nieuwer else '<span></span>') + '</nav>\n  '
           + NIEUWSBRIEVEN_E + NB_NOOT_E)
    t = f'Wft news {naam}: what changed for advisers'; o = f'The current Wft news of {naam}: {NEN["maanden"].get(m["maand"], m["samenvatting"])}'
    pagina_e(pad, t, o, f'Wft news {naam}', 'News per month', inh, actief='news.html', ld=ld_news_e(pad, t, o, m['items'], dat), datum=dat, kruimel=f'News {naam}', og_type='article')

alle_e = [i for m in E_MONTHS for i in m['items']]
laatste_e = alle_e[:3]; dat_e = max(i['datum'] for i in alle_e)
def mod_items_e(mid): return [i for i in alle_e if mid in i.get('modules', [])]
inh = ('    <p class="lead">Every month the current news for financial advisers: legislation, supervision, permanent education and exams. Only items with an official source, briefly summarised and with what it means for you.</p>\n'
       f'    <p class="meta-regel">Last updated {en_datum(dat_e)} · <a href="news.xml">Follow via feed (Atom)</a></p>\n'
       '    <h2>Latest items</h2>\n' + ''.join(e_item_html(i) for i in laatste_e)
       + '    <h2 id="news-per-module">News per module</h2>\n    <ul class="kolommen">' + ''.join(f'<li><a href="{e_modpad(x["id"])}">Wft {html.escape(x["naam"])}</a> ({len(mod_items_e(x["id"]))})</li>' for x in MODS_E if mod_items_e(x['id'])) + '</ul>\n'
       + '    <h2 id="news-per-month">News per month</h2>\n    <div class="kaarten">'
       + ''.join(f'<article class="kaart"><h3><a href="{e_mpad(m["maand"])}">{e_mnaam(m["maand"])}</a></h3><p>{html.escape(NEN["maanden"].get(m["maand"], m["samenvatting"]))}</p></article>' for m in E_MONTHS)
       + '</div>\n    <p class="klein">Months without confirmed news are not listed. For the quarterly overview per module: <a href="whats-new.html">What’s new</a>.</p>\n  ' + NIEUWSBRIEVEN_E + NB_NOOT_E)
pagina_e('news.html', 'Wft news per month for financial advisers', 'Every month the current news on the Wft, BGfo, TRHK, PE and exams, with an official source and what it means for you.', 'Wft news', 'Current, month by month', inh,
         actief='news.html', ld=ld_news_e('news.html', 'Wft news per month', 'The current Wft news per month.', alle_e, dat_e), datum=dat_e, kruimel='News')

for mod in MODS_E:
    mid, naam = mod['id'], mod['naam']; its = mod_items_e(mid); pad = e_modpad(mid)
    if not its: continue
    dat = max(i['datum'] for i in its); inh = (f'    <p class="lead">The current news for the module Wft {html.escape(naam)}: legislation, supervision, PE and exams, with an official source. News that affects all modules is included.</p>\n'
           f'    <p class="meta-regel">{len(its)} {"item" if len(its) == 1 else "items"} · <a href="module-{mid}.html">To the module and the practice questions</a></p>\n')
    huidige = ''
    for i in its:
        if i['datum'][:7] != huidige: huidige = i['datum'][:7]; inh += f'    <h2>{e_mnaam(huidige)}</h2>\n'
        inh += e_item_html(i, 'h3')
    inh += ('    <h2>News of another module</h2>\n    <ul class="kolommen">' + ''.join(f'<li><a href="{e_modpad(x["id"])}">Wft {html.escape(x["naam"])}</a></li>' for x in MODS_E if x['id'] != mid and mod_items_e(x['id']))
            + '</ul>\n    <p><a href="news.html">All news per month</a></p>\n  ' + NIEUWSBRIEVEN_E + NB_NOOT_E)
    t = f'Wft {naam}: news and changes'; o = f'The current news for the module Wft {naam}, per month and with an official source.'
    pagina_e(pad, t, o, f'News Wft {html.escape(naam)}', 'News per module', inh, actief='news.html', ld=ld_news_e(pad, t, o, its, dat), datum=dat, kruimel=f'News {naam}')
    p_ = R + f'en/module-{mid}.html'; s_ = open(p_, encoding='utf-8').read()
    blok_ = (f'<h2 id="news-{mid}">News for this module</h2>\n<ul class="nb-lijst">'
             + ''.join(f'<li><time datetime="{i["datum"]}">{en_datum(i["datum"])}</time> <a href="{e_mpad(i["datum"][:7])}#{e_id(i)}">{html.escape(i["titel_en"])}</a></li>' for i in its[:4])
             + f'</ul>\n<p><a href="{pad}">All news for Wft {html.escape(naam)}</a></p>\n')
    ank = re.search(r'<h2 id="cdfd-exam-terms', s_)
    if ank and 'nb-lijst' not in s_: open(p_, 'w', encoding='utf-8').write(s_[:ank.start()] + blok_ + s_[ank.start():])

# Atom-feed
feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">\n  <title>Wft news — Wft Permanent Actueel</title>\n  <subtitle>The current Wft news per month for financial advisers</subtitle>\n'
        f'  <link rel="self" href="{SITE}en/news.xml"/>\n  <link href="{SITE}en/news.html"/>\n  <id>{SITE}en/news.html</id>\n  <updated>{dat_e}T00:00:00Z</updated>\n  <author><name>DFO BV</name><uri>https://www.dfobv.nl/</uri></author>\n')
for i in alle_e:
    u = f'{SITE}en/{e_mpad(i["datum"][:7])}#{e_id(i)}'
    feed += f'  <entry><title>{html.escape(i["titel_en"], quote=True)}</title><link href="{u}"/><id>{u}</id><updated>{i["datum"]}T00:00:00Z</updated><category term="{html.escape(i["label_en"], quote=True)}"/><summary>{html.escape(i["tekst_en"][:400], quote=True)}</summary></entry>\n'
open(R + 'en/news.xml', 'w', encoding='utf-8').write(feed + '</feed>\n')

# blok op de Engelse homepage
_blok = ('<section class="nb-home" aria-labelledby="nbh-kop"><h2 id="nbh-kop">Wft news</h2><ul>'
         + ''.join(f'<li><time datetime="{i["datum"]}">{en_datum(i["datum"])}</time> <a href="{e_mpad(i["datum"][:7])}#{e_id(i)}">{html.escape(i["titel_en"])}</a></li>' for i in laatste_e)
         + '</ul><p><a href="news.html">All news per month →</a></p></section>\n')
_s = open(R + 'en/index.html', encoding='utf-8').read(); _a = '<section class="nieuwsbrieven"'
if _a in _s and 'nb-home' not in _s: open(R + 'en/index.html', 'w', encoding='utf-8').write(_s.replace(_a, _blok + _a, 1))
