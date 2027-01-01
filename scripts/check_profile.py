"""Check all localized public profile entries and their actual capture bytes."""
from pathlib import Path
import hashlib
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = ('README.md', 'README.en.md', 'README.ru.md')
SCENE_IMAGES = {'scarlet': 'assets/scene-state-space.webp', 'endeck': 'assets/scene-endeck.webp'}
GATEWAY_IMAGE = 'assets/starship-gateway.svg'
GATEWAY_SHA256 = '16b71c47e054f3776dfdc8509f867b1f1a1ac686170e47f14c193206b86b038c'
PRIMARY_ENTRIES = {
    'README.md': 'https://juri-halveth.github.io/',
    'README.en.md': 'https://juri-halveth.github.io/en/',
    'README.ru.md': 'https://juri-halveth.github.io/ru/',
}
CARD_BASE = 'https://raw.githubusercontent.com/Juri-Halveth/Juri-Halveth/main/'
CARD_IDS = ('korridot', 'research', 'nova', 'learning')
CARD_ROUTES = (
    'https://juri-halveth.github.io/console-only/',
    'https://juri-halveth.github.io/halveth-forschungslabor/index.html#experiment',
    'https://github.com/Juri-Halveth/lucinet-seedspace#in-einer-minute-anfangen',
    'https://gratis-lernen.de/#home',
)
EXPERIMENT_ROUTES = (
    'https://juri-halveth.github.io/halveth-field-difference-lab/',
    'https://juri-halveth.github.io/halveth-scarlet/',
    'https://juri-halveth.github.io/netzlabor/',
)
RETIRED_PRESENTATION = re.compile(
    r'\b(?:unreal|ashbound|astralis|morrowind|realms|halvethrealms|games?|spiel\w*|игр\w*)\b',
    re.I,
)

def reject_retired_presentation(text, source):
    if RETIRED_PRESENTATION.search(text):
        raise ValueError(f'Retired game presentation in {source}')

def validate_scene_catalog(catalog):
    reject_retired_presentation(json.dumps(catalog, ensure_ascii=False), 'scene catalog')
    if catalog.get('schema') != 'halveth.scene-stage.v2' or catalog.get('person') != 'Juri' or catalog.get('project') != 'HALVETH':
        raise ValueError('Invalid scene catalog identity or version')
    scenes = catalog.get('scenes')
    if type(scenes) is not list or [s.get('id') for s in scenes] != list(SCENE_IMAGES):
        raise ValueError('Missing scene set')
    order = catalog.get('presentationOrder')
    if type(order) is not list or len(order) != len(SCENE_IMAGES) or any(type(item) is not str for item in order) or set(order) != set(SCENE_IMAGES):
        raise ValueError('Complete unique presentation order required')
    return scenes

def check_profile(root=ROOT):
    root = Path(root)
    manifest = root / 'data/scene-stage.json'
    if not manifest.is_file():
        raise ValueError('Missing scene provenance')
    catalog = json.loads(manifest.read_text(encoding='utf-8'))
    scenes = validate_scene_catalog(catalog)
    gateway = root / GATEWAY_IMAGE
    if not gateway.is_file() or hashlib.sha256(gateway.read_bytes()).hexdigest() != GATEWAY_SHA256:
        raise ValueError('Missing or changed Starship gateway image')
    for scene in scenes:
        name = scene['image'].lstrip('/')
        expected_image = SCENE_IMAGES[scene['id']]
        if name != expected_image:
            raise ValueError('Invalid scene image')
        image = root / name
        if not image.resolve().is_relative_to(root.resolve()) or not image.is_file():
            raise ValueError('Missing scene image')
        payload = image.read_bytes()
        if len(payload) != scene['bytes'] or hashlib.sha256(payload).hexdigest() != scene['sha256']:
            raise ValueError('Scene image digest mismatch')
    actual_captures = {p.relative_to(root).as_posix() for p in (root / 'assets').glob('scene-*.webp')}
    if actual_captures != set(SCENE_IMAGES.values()):
        raise ValueError('Unlisted scene capture in current presentation')
    for path in sorted({*root.glob('*.md'), *root.glob('data/*.json'), *root.glob('assets/*.svg')}):
        reject_retired_presentation(path.read_text(encoding='utf-8'), path.name)
    for name in ENTRIES:
        if not (root / name).is_file():
            raise ValueError(f'Missing profile entry: {name}')
    for name in ENTRIES:
        path = root / name
        if not path.is_file():
            raise ValueError(f'Missing profile entry: {name}')
        text = path.read_text(encoding='utf-8')
        visible_text = re.sub(r'\]\([^)]*\)', ']', text)
        visible_text = re.sub(r' (?:href|src)="[^"]*"', '', visible_text)
        if re.search(r'\b(?:SCARLET|ENDECK|FORTUNA|TRIAD)\b', visible_text, re.I):
            raise ValueError(f'Functional public labels required in {name}')
        if re.search(r'CLAIMED|CISSP|ISTQB|OSCE|open-research-branches|xai-40m', text, re.I):
            raise ValueError(f'Unsupported public claim in {name}')
        if (text.count('<h1 ') != 1 or '<h1 align="center"><a ' not in text
                or re.search(r'\b(?:Juri|Юри|HALVETH)\b', visible_text)):
            raise ValueError(f'One Halveth heading without a personal name required in {name}')
        lang = {'README.md': 'de', 'README.en.md': 'en', 'README.ru.md': 'ru'}[name]
        images = [f'assets/halveth-mark.{lang}.svg']
        images.extend(f'assets/profile-{card}.{lang}.svg' for card in CARD_IDS)
        images.extend(f'assets/link-{key}.{lang}.svg' for key in ('field', 'state', 'station', 'review'))
        urls = [PRIMARY_ENTRIES[name], *CARD_ROUTES, *EXPERIMENT_ROUTES, PRIMARY_ENTRIES[name] + 'arbeiten/#gegenprobe']
        anchors = [ET.fromstring(a) for a in re.findall(r'<a [^>]*><img [^>]*/></a>', text)]
        if (text.count('<img ') != len(images) or [a.get('href') for a in anchors] != urls
                or any(a[0].get('src', '').partition('?')[0] != CARD_BASE + file
                       for a, file in zip(anchors, images))):
            raise ValueError(f'Four reviewed project routes and complete illustrated links required in {name}')
        if not anchors[0].get('aria-label', '').startswith('Halveth · '):
            raise ValueError(f'Accessible card description required in {name}')
        details = re.search(r'<details>\s*<summary>[^<]+</summary>(.*?)</details>', text, re.S)
        if not details or not all(f']({url})' in details[1] for url in urls[1:]):
            raise ValueError(f'Missing text navigation in {name}')
        for link, image in zip(anchors, images):
            img = link[0]
            if img.get('align') != 'middle':
                raise ValueError(f'Keep project links aligned in {name}')
            if img.get('alt') != '':
                raise ValueError(f'Linked fallback text may flash in {name}')
            label = link.get('aria-label', '').strip()
            if not label:
                raise ValueError(f'Accessible card description required in {name}')
            image_path = root / image
            if not image_path.is_file():
                raise ValueError(f'Missing profile card in {name}')
            payload = image_path.read_bytes()
            svg = ET.fromstring(payload)
            sizes = [img.get(key, '') for key in ('width', 'height')]
            if sizes != [svg.get('width'), svg.get('height')] or not all(s.isdigit() and int(s) > 0 for s in sizes):
                raise ValueError(f'Reserve the SVG dimensions in {name}')
            for element in svg.iter():
                if element.tag.rsplit('}', 1)[-1] in ('script', 'foreignObject'):
                    raise ValueError(f'Active profile card content in {name}')
                if any(key.lower().startswith('on') or key.rsplit('}', 1)[-1] in ('href', 'src') for key in element.attrib):
                    raise ValueError(f'External or active profile card reference in {name}')
            if not svg.findtext('{*}title') or not label.startswith(svg.findtext('{*}title')):
                raise ValueError(f'Accessible card description required in {name}')
            if img.get('src') != CARD_BASE + image + '?v=' + hashlib.sha256(payload).hexdigest()[:12]:
                raise ValueError(f'Stale profile image URL in {name}')
        for required in (*EXPERIMENT_ROUTES, 'https://halveth.de/impressum.html', 'ASSET-NOTICES.md'):
            if required not in text:
                raise ValueError(f'Missing {required} in {name}')
        # Preserve navigable local language and attribution documents.
        targets = re.findall(r'\]\(([^)]+)\)', text) + re.findall(r' href="([^"]+)"', text)
        for target in targets:
            if '://' in target or target.startswith(('mailto:', '#')):
                continue
            relative = target.split('#', 1)[0]
            destination = (root / relative).resolve()
            if not destination.is_relative_to(root.resolve()) or not destination.is_file():
                raise ValueError(f'Missing local document in {name}: {relative}')
    for name in ('portfolio', 'history', 'downloads', 'data/claims.json'):
        path = root / name
        if path.is_file() or (path.is_dir() and any(path.rglob('*'))):
            raise ValueError(f'Retired public material: {name}')

if __name__ == '__main__':
    check_profile()
    print('Three profile entries checked; nine illustrated links each, text navigation, name scope and original asset provenance verified.')
