"""Build the offline portal from the three sibling codices. No network required."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import quote

HOME = Path(__file__).resolve().parents[1]
BOOKS = {'ds': 'DarkSouls', 'bb': 'Bloodborne', 'er': 'EldenRing'}
GAMES = {'ds': 'Dark Souls', 'bb': 'Bloodborne', 'er': 'Elden Ring'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def snippet(value, size=160):
    if isinstance(value, list):
        value = ' '.join(map(str, value))
    s = re.sub(r'\s+', ' ', re.sub(r'[*' + chr(96) + ']', '', str(value or ''))).strip()
    return s if len(s) <= size else s[:size].rsplit(' ', 1)[0] + '…'


def route(k, page, ident, era=''):
    ident = quote(str(ident), safe='')
    if k == 'er':
        return '#' + page + '/' + (era + '/' if era else '') + ident
    param = {'story': 'chapter', 'dialogue': 'speaker', 'items': 'item' if k == 'ds' else 'id'}.get(page, 'id')
    p = f'era={era}&' if era else ''
    return f'#{page}?{p}{param}={ident}'


def compile_book(k, repo):
    data = repo/'data'
    lore = data/'lore'
    # The compiler has already pinned the cited variants and dialogue lines.
    compiled = (repo/'assets'/'data'/f'{k}_story.js').read_text(encoding='utf-8-sig')
    marker = '["story"]' if k == 'ds' else f'window.{k.upper()}_STORY'
    start = compiled.index('{', compiled.index(marker))
    story = json.loads(compiled[start:compiled.rindex('}')+1])
    world = read(lore/'cosmology_factions.json')
    endings = read(lore/'endings.json')
    if isinstance(endings, dict):
        endings = endings['endings']
    dialogue = read(data/'dialogue/dialogue_master.json')
    items = read(data/'items/items_master.json')
    entries, eras, people = [], [], {}
    def add(kind, obj, href, label, description='', aliases=(), title=None, **extra):
        row = dict(k=k, t=kind, h=href, n=title or obj.get('name') or obj['title'],
                   g=label, s=snippet(description), a=[a for a in aliases if a], **extra)
        if obj.get('dlc'):
            row['dlc'] = obj['dlc']
        if obj.get('games') or obj.get('game'):
            row['games'] = obj.get('games') or [obj['game']]
        entries.append(row)
        return row

    for src in sorted(lore.glob('characters_*.json')):
        chars = read(src)
        for c in chars['characters'] if isinstance(chars, dict) else chars:
            add('Character', c, route(k,'characters',c['id']), c.get('category'), c.get('summary'), c.get('aliases') or [])
            for alias in (c['name'], c['id'], *(c.get('aliases') or [])):
                if alias:
                    people.setdefault(alias.casefold(), c['id'])
    for i, era in enumerate(story['eras'], 1):
        chapters = []
        for c in era['chapters']:
            summary = snippet(c.get('summary') or c.get('content') or c.get('subtitle'), 340)
            row = add('Chronicle', c, route(k,'story',c['id'],era['id'] if k != 'ds' else ''),
                      era['title'], summary, c['key_figures'], era=i, chapter=c['id'])
            chapters.append(dict(id=c['id'], title=c['title'], dlc=c.get('dlc') or era.get('dlc'),
                                 games=c.get('games') or [], dlcs=c.get('dlcs') or [], summary=summary, key_figures=c['key_figures'],
                                 citations=c['citations'][:2]))
            row['dlc'] = chapters[-1]['dlc']
            row['dlcs'] = chapters[-1]['dlcs']
        eras.append(dict(id=era['id'], title=era['title'], dlc=era.get('dlc'), chapters=chapters))
    for m in story['mysteries_resolved']:
        add('Mystery', m, route(k,'mysteries',m['id']), m.get('evidence','Interpretation'),
            m.get('answer_short') or m.get('question') or m.get('summary'),
            re.findall(r'[\u3040-\u30ff\u3400-\u9fff]{2,}', ' '.join(str(m.get(v,'')) for v in ['answer','content','synthesis']))[:100],
            title=re.sub(r'^\d+\.\s*','',m['title']))
    for e in endings:
        add('Ending', e, route(k,'endings',e['id']),e.get('type') or e.get('classification') or 'Ending or epilogue',
            e.get('summary'), [e.get('age_ushered')])
    for field, tab, label in [('outer_gods_and_divine_forces', 'forces' if k=='ds' else 'gods', 'Cosmology'),
                              ('factions_and_orders','factions','Factions'), ('regions','regions','Places')]:
        for obj in world[field]:
            href = f"#world/{tab}/{obj['id']}" if k=='er' else f"#world?tab={tab}&id={obj['id']}"
            add('World', obj, href, label, obj.get('overview') or obj.get('domain') or obj.get('philosophy') or obj.get('history'))
    for it in items['items']:
        aliases = [it.get('variant_label')]
        if it['name']=='Dark Moon Greatsword':
            aliases.append('Moonlight Greatsword')
        label = ' · '.join(filter(None, [it.get('variant_label'), it.get('category'), it.get('game')]))
        add('Relic',it,route(k,'items',it['id']),label,it.get('caption') or it.get('info'),aliases)
    for sp in dialogue['speakers']:
        add('Speaker',sp,route(k,'dialogue',sp['speaker_id']),sp.get('game') or 'Dialogue & notes',
            sp.get('role') or sp.get('title'),title=sp.get('speaker_name') or sp.get('name'))
    stats = dict(lines=sum(len(s['lines']) for p in dialogue['speakers'] for s in p['sections']),
                 extras=len(items.get('loading_screens', [])), nodes=len(world['lineage_graph']['nodes']))
    if len(set(r['h'] for r in entries)) != len(entries):
        raise ValueError(f'Duplicate destinations in {repo.name}')
    return entries, dict(eras=eras, people=people, stats=stats)


def build(root):
    records, books = [], {}
    for k, name in BOOKS.items():
        rows, books[k] = compile_book(k, root/name)
        records.extend(rows)
    result = dict(records=records, books=books)
    return 'window.PORTAL_DATA = ' + json.dumps(result,ensure_ascii=False,separators=(',',':')) + ';\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path, default=HOME.parent)
    parser.add_argument('--check',action='store_true',help='Verify the index and the shared reader copies without writing')
    parser.add_argument('--sync-reader',action='store_true',help='Copy reader.js and reader.css to the three sibling codices')
    args = parser.parse_args()
    text = build(args.root)
    dest = HOME/'assets'/'portal_index.js'
    if args.check:
        if text != dest.read_text(encoding='utf8'):
            raise SystemExit('Rebuild the search index')
    else:
        dest.write_bytes(text.encode('utf8'))
    if args.sync_reader or args.check:
        for name in BOOKS.values():
            for asset in ('reader.js','reader.css'):
                source = (HOME/'assets'/asset).read_text(encoding='utf8')
                target = args.root/name/'assets'/asset
                if args.check:
                    if target.read_text(encoding='utf8') != source:
                        raise SystemExit(f'Reader mismatch in {target}')
                else:
                    target.write_bytes(source.encode('utf8'))
    print('Verified index' if args.check else 'Built index',len(text.encode('utf8')),'bytes')


if __name__ == '__main__':
    main()
