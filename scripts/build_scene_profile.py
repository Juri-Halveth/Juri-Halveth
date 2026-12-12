"""Generate compact Halveth profiles and project cards from reviewed public routes."""
from pathlib import Path
import argparse
import html
import json

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {'de': 'README.md', 'en': 'README.en.md', 'ru': 'README.ru.md'}
LANGUAGE_LINKS = '[Deutsch](README.md) · [English](README.en.md) · [Русский](README.ru.md)'
BASE = 'https://juri-halveth.github.io/'
# Relative profile paths trigger a redirect with Cache-Control: no-cache.
# Request the final URL directly so a warm reload can reuse the cached SVG.
CARD_BASE = 'https://raw.githubusercontent.com/Juri-Halveth/Juri-Halveth/main/'
CARD_WIDTH, CARD_HEIGHT = 440, 240
ICONS = {
    'korridot': '<ellipse cx="47" cy="48" rx="25" ry="10" transform="rotate(-28 47 48)"/><ellipse cx="47" cy="48" rx="11" ry="23" transform="rotate(-28 47 48)"/><circle cx="47" cy="48" r="5"/><path d="M22 30h8m-4-4v8m36 29h9m-4-4v8"/>',
    'research': '<path d="M36 22h23m-17 0v18L25 67a8 8 0 0 0 7 12h32a8 8 0 0 0 7-12L54 40V22M35 55h27"/><circle cx="43" cy="64" r="2"/><circle cx="55" cy="71" r="2"/><path d="m63 34 4 4 9-10"/>',
    'nova': '<path d="m47 20 24 13v28L47 76 23 62V34zM23 34l24 14 24-15M47 48v28M32 29l24 14"/><path d="M66 70h12m-5-5 5 5-5 5"/>',
    'learning': '<path d="M21 27c10-4 19-4 27 1 9-5 19-5 29-1v43c-10-4-20-4-29 1-8-5-18-5-27-1zM48 28v43M30 39h10m-10 10h10m16-10h12m-12 10h12"/>',
}


def card_svg(common, localized):
    esc=html.escape
    accent=common['accent']
    tech=' · '.join(common['tech'])
    lines=localized['description']
    description=' '.join(lines)+' '+tech+'. '+localized['mode']+'.'
    pills=[];x=28
    for label in common['tech']:
        width=round(len(label)*7+20)
        pills.append(f'<rect x="{x}" y="199" width="{width}" height="25" rx="7" fill="{accent}" fill-opacity=".09" stroke="{accent}" stroke-opacity=".3"/><text x="{x+10}" y="216" fill="{accent}" font-family="Segoe UI,Arial,sans-serif" font-size="12">{esc(label)}</text>')
        x+=width+8
    texts=''.join(f'<text x="28" y="{147+i*23}" class="body">{esc(line)}</text>' for i,line in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_WIDTH}" height="{CARD_HEIGHT}" viewBox="0 0 {CARD_WIDTH} {CARD_HEIGHT}" role="img" aria-labelledby="title description">
<title id="title">{esc(localized['title'])}</title><desc id="description">{esc(description)}</desc>
<defs><linearGradient id="shade" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#171E2A"/><stop offset="1" stop-color="#10151E"/></linearGradient></defs>
<style>.body{{font:16px 'Segoe UI',Arial,sans-serif;fill:#C1CBD8}}.small{{font:12px 'Segoe UI',Arial,sans-serif;fill:#AAB8C9}}</style>
<rect x="1" y="1" width="438" height="238" rx="18" fill="url(#shade)" stroke="#354053" stroke-width="2"/>
<path d="M22 1h396" stroke="{accent}" stroke-width="2" opacity=".8"/>
<g fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{ICONS[common['id']]}</g>
<text x="412" y="37" class="small" text-anchor="end">{esc(localized['mode'])}</text>
<text x="97" y="67" class="small">{esc(localized['logic'])}</text>
<text x="28" y="116" fill="#F0F5FC" font-family="Segoe UI,Arial,sans-serif" font-size="31" font-weight="650">{esc(localized['title'])}</text>
{texts}
<path d="M28 188h384" stroke="#293446"/>
{''.join(pills)}
<path d="M392 204h12v12m-12 0 12-12" fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round"/>
</svg>
'''


def render(data,lang):
    copy=data['languages'][lang]
    local={c['id']:c for c in copy['cards']}
    entries=[]
    for card in data['cards']:
        text=local[card['id']]
        label=text['title']+' — '+' '.join(text['description'])+' '+', '.join(card['tech'])
        image=f"{CARD_BASE}assets/profile-{card['id']}.{lang}.svg"
        check_label=copy['check'] if card['id']=='learning' else copy['test']
        # Firefox can paint linked alt text while the SVG is still in flight.
        # Name the link instead and reserve the SVG ratio before the first paint.
        # One space avoids Chromium's 440px minimum width for a failed alt=""
        # image in a table. GitHub preserves this space and the link label.
        entries.append(
            f'<a href="{html.escape(card["url"])}" aria-label="{html.escape(label)}">'
            f'<img src="{image}" alt=" " width="{CARD_WIDTH}" height="{CARD_HEIGHT}" /></a>'
            f'<br /><a href="{html.escape(card["code"])}">{html.escape(copy["code"])}</a> · '
            f'<a href="{html.escape(card["check"])}">{html.escape(check_label)}</a>'
        )
    # Keep both link rows on their baselines even if one SVG fails to decode.
    rows = []
    for section, cell, pair in [('thead', 'th', entries[:2]), ('tbody', 'td', entries[2:])]:
        rows.append(f'<{section}><tr>')
        rows.extend(f'<{cell} valign="bottom">{entry}</{cell}>' for entry in pair)
        rows.append(f'</tr></{section}>')
    lines=[LANGUAGE_LINKS,'','# Halveth','',copy['tagline'],'',f"## {copy['heading']}",'',
        '<table>', *rows, '</table>', '',
        f"## {copy['more']}",'',f"| | {copy['purpose']} | {copy['links']} |",'| --- | --- | --- |']
    localized={e['id']:e for e in copy['experiments']}
    for experiment in data['experiments']:
        row=localized[experiment['id']]
        lines.append(f"| {experiment['symbol']} [{row['name']}]({experiment['url']}) | {row['purpose']} | [{copy['code']}]({experiment['code']}) · [{row['label']}]({experiment['check']}) |")
    work_url = f"{BASE}{copy['prefix']}arbeiten/#verachel"
    lines.extend(['', f"{copy['verachel']} [VERACHEL](https://verachel.de/) · [{copy['verachelWork']}]({work_url})", '',
                  f"[{copy['site']}]({BASE+copy['prefix']}) · [{copy['legal']}](https://halveth.de/impressum.html) · [{copy['sources']}](ASSET-NOTICES.md)", ''])
    return '\n'.join(lines)


def build(root=ROOT,check=False):
    data=json.loads((root/'data/profile-copy.json').read_text(encoding='utf-8'))
    if data.get('schema')!='halveth.profile-projects.v2' or set(data['languages'])!=set(LANGUAGES):
        raise ValueError('Invalid localized profile copy')
    outputs={}
    for lang,name in LANGUAGES.items():
        localized={c['id']:c for c in data['languages'][lang]['cards']}
        outputs[name]=render(data,lang)
        for card in data['cards']:
            outputs[f"assets/profile-{card['id']}.{lang}.svg"]=card_svg(card,localized[card['id']])
    for name,content in outputs.items():
        payload=content.encode('utf-8');target=root/name
        if check:
            if not target.is_file() or target.read_bytes()!=payload:raise ValueError('Stale profile output: '+name)
        else:
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    build(check=args.check)
    print('Three Halveth profiles and twelve project cards checked.' if args.check else 'Three Halveth profiles and twelve project cards generated.')
