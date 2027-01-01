"""Generate compact Halveth profiles and project cards from reviewed public routes."""

from pathlib import Path
import argparse
import hashlib
import html
import json

from profile_art import BANNER, CARD, STRIP, banner_svg, card_svg, strip_svg

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {'de': 'README.md', 'en': 'README.en.md', 'ru': 'README.ru.md'}
LANGUAGE_LINKS = (
    '<p align="center"><a href="README.md">Deutsch</a> · '
    '<a href="README.en.md">English</a> · <a href="README.ru.md">Русский</a></p>'
)
BASE = 'https://juri-halveth.github.io/'
# Relative profile paths trigger a redirect with Cache-Control: no-cache.
# Request the final URL directly so a warm reload can reuse the cached SVG.
CARD_BASE = 'https://raw.githubusercontent.com/Juri-Halveth/Juri-Halveth/main/'


def image_link(url, label, file, size, content):
    # A content key updates changed art while preserving a direct, cacheable
    # URL for reloads. Dimensions reserve space even before the first byte.
    digest = hashlib.sha256(content.encode('utf-8')).hexdigest()[:12]
    width, height = size
    return (
        f'<a href="{html.escape(url)}" aria-label="{html.escape(label)}">'
        f'<img src="{CARD_BASE}{file}?v={digest}" alt="" align="middle" '
        f'width="{width}" height="{height}" /></a>'
    )


def render(data, lang, outputs):
    copy = data['languages'][lang]
    local = {item['id']: item for item in copy['cards']}
    hero = f'assets/halveth-mark.{lang}.svg'
    outputs[hero] = banner_svg(copy['tagline'])
    banner = image_link(BASE + copy['prefix'], 'Halveth · ' + copy['tagline'], hero, BANNER, outputs[hero])
    cards = []
    sources = []
    for card in data['cards']:
        text = local[card['id']]
        label = f'{text["title"]} — {text["caption"]}. {text["mode"]}.'
        image = f'assets/profile-{card["id"]}.{lang}.svg'
        outputs[image] = card_svg(card, text)
        cards.append(image_link(card['url'], label, image, CARD, outputs[image]))
        check = copy['check'] if card['id'] == 'learning' else copy['test']
        sources.append(
            f'[{text["title"]}]({card["url"]}) · [{copy["code"]}]({card["code"]}) · [{check}]({card["check"]})'
        )

    # A space between adjacent links gives narrow screens a natural line break.
    # No CSS or script is required in the GitHub Markdown renderer.
    lines = [
        LANGUAGE_LINKS,
        '',
        f'<h1 align="center">{banner}</h1>',
        '',
        '<p align="center">',
        f'{html.escape(copy["intro"])}',
        '</p>',
        '',
        '<p align="center">',
        ' '.join(cards[:2]) + '<br />',
        ' '.join(cards[2:]),
        '</p>',
        '',
    ]
    strips = []
    extra = {item['id']: item for item in copy['experiments']}
    for experiment in data['experiments']:
        row = extra[experiment['id']]
        image = f'assets/link-{experiment["id"]}.{lang}.svg'
        outputs[image] = strip_svg(experiment['id'], row['name'], row['purpose'])
        label = f'{row["name"]} — {row["purpose"]}'
        strips.append(image_link(experiment['url'], label, image, STRIP, outputs[image]))
        sources.append(
            f'[{row["name"]}]({experiment["url"]}) · [{copy["code"]}]({experiment["code"]}) · [{row["label"]}]({experiment["check"]})'
        )
    work_url = f'{BASE}{copy["prefix"]}arbeiten/#gegenprobe'
    image = f'assets/link-review.{lang}.svg'
    title, purpose = copy["reviewTitle"], copy["reviewCaption"]
    outputs[image] = strip_svg('review', title, purpose)
    strips.append(image_link(work_url, title + ' — ' + purpose, image, STRIP, outputs[image]))
    sources.append(f'[{title}]({work_url}) · [{copy["code"]}](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/main/gegenprobe.js)')
    lines.extend(
        [
            '<div align="center">',
            '<p><a href="mailto:info@halveth.de">info@halveth.de</a></p>',
            '',
            '<details>',
            f'<summary>{copy["more"]}</summary>',
            '',
            '<p align="center">',
            ' '.join(strips[:2]) + '<br />',
            ' '.join(strips[2:]),
            '</p>',
            '',
            '<div align="left">',
            '',
            '\n'.join('- ' + item for item in sources),
            '',
            '</div>',
            '</details>',
            '',
            f'[{copy["site"]}]({BASE + copy["prefix"]}) · [{copy["legal"]}](https://halveth.de/impressum.html) · [{copy["sources"]}](ASSET-NOTICES.md)',
            '',
            '</div>',
            '',
        ]
    )
    return '\n'.join(lines)


def build(root=ROOT, check=False):
    data = json.loads((root / 'data/profile-copy.json').read_text(encoding='utf-8'))
    if data.get('schema') != 'halveth.profile-projects.v3' or set(data['languages']) != set(LANGUAGES):
        raise ValueError('Invalid localized profile copy')
    outputs = {}
    for lang, name in LANGUAGES.items():
        outputs[name] = render(data, lang, outputs)
    for name, content in outputs.items():
        payload = content.encode('utf-8')
        target = root / name
        if check:
            if not target.is_file() or target.read_bytes() != payload:
                raise ValueError('Stale profile output: ' + name)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    build(check=args.check)
    print(
        'Three Halveth profiles with three banners and 24 project links checked.'
        if args.check
        else 'Three Halveth profiles with three banners and 24 project links generated.'
    )
