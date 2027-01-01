from pathlib import Path
import json
import shutil
import tempfile
import unittest
from contextlib import contextmanager
from check_profile import check_profile, ENTRIES, ROOT, GATEWAY_IMAGE, CARD_ROUTES, PRIMARY_ENTRIES


@contextmanager
def presentation_fixture():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        shutil.copytree(ROOT / 'assets', root / 'assets')
        shutil.copytree(ROOT / 'data', root / 'data')
        for path in ROOT.glob('*.md'):
            shutil.copyfile(path, root / path.name)
        yield root


class ProfileEntryTests(unittest.TestCase):
    def test_complete_set_and_missing_language(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / 'assets', root / 'assets')
            shutil.copytree(ROOT / 'data', root / 'data')
            for path in ROOT.glob('*.md'):
                shutil.copyfile(path, root / path.name)
            check_profile(root)
            for name in ENTRIES:
                original = (root / name).read_bytes()
                (root / name).unlink()
                with self.assertRaisesRegex(ValueError, 'Missing profile entry'):
                    check_profile(root)
                (root / name).write_bytes(original)

    def test_empty_profile_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'Missing'):
                check_profile(Path(directory))

    def test_changed_capture_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / 'assets', root / 'assets')
            shutil.copytree(ROOT / 'data', root / 'data')
            for path in ROOT.glob('*.md'):
                shutil.copyfile(path, root / path.name)
            (root / 'assets/scene-endeck.webp').write_bytes(b'SYNTHETIC_CHANGED_CAPTURE')
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                check_profile(root)

    def test_missing_duplicate_or_unknown_presentation_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / 'assets', root / 'assets')
            shutil.copytree(ROOT / 'data', root / 'data')
            for path in ROOT.glob('*.md'):
                shutil.copyfile(path, root / path.name)
            manifest = root / 'data/scene-stage.json'
            catalog = json.loads(manifest.read_text(encoding='utf-8'))
            for order in (None, [], ['scarlet'], ['scarlet', 'scarlet'], ['scarlet', 'unknown'], ['scarlet', 'endeck', 'unknown']):
                catalog['presentationOrder'] = order
                manifest.write_text(json.dumps(catalog), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'presentation order'):
                    check_profile(root)

    def test_project_alias_is_rejected_in_public_copy_but_source_identifiers_remain(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / 'assets', root / 'assets')
            shutil.copytree(ROOT / 'data', root / 'data')
            for path in ROOT.glob('*.md'):
                shutil.copyfile(path, root / path.name)
            check_profile(root)
            entry = root / 'README.md'
            with entry.open('a', encoding='utf-8') as output:
                output.write('\n## SCARLET\n')
            with self.assertRaisesRegex(ValueError, 'Functional public labels'):
                check_profile(root)

    def test_missing_scene_cannot_pass_by_lowering_all_counts(self):
        with presentation_fixture() as root:
            manifest = root / 'data/scene-stage.json'
            catalog = json.loads(manifest.read_text(encoding='utf-8'))
            catalog['scenes'].pop()
            catalog['presentationOrder'].pop()
            manifest.write_text(json.dumps(catalog), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Missing scene set'):
                check_profile(root)

    def test_unlisted_capture_is_rejected_even_if_not_referenced(self):
        with presentation_fixture() as root:
            (root / 'assets/scene-unlisted.webp').write_bytes(b'SYNTHETIC_CAPTURE')
            with self.assertRaisesRegex(ValueError, 'Unlisted scene capture'):
                check_profile(root)

    def test_retired_presentation_is_rejected_across_copy_data_and_notices(self):
        targets = ('README.md', 'README.en.md', 'README.ru.md', 'TECHNICAL-MAP.md',
                   'TECHNICAL-MAP.en.md', 'TECHNICAL-MAP.ru.md', 'ASSET-NOTICES.md',
                   'data/scene-stage.json', 'data/technical-map.json')
        for target in targets:
            for retired in ('Unreal', 'ASHBOUND', 'Morrowind', 'HALVETHRealms'):
                with self.subTest(target=target, retired=retired), presentation_fixture() as root:
                    path = root / target
                    if path.suffix == '.json':
                        data = json.loads(path.read_text(encoding='utf-8'))
                        data['synthetic_retired_reference'] = retired
                        path.write_text(json.dumps(data), encoding='utf-8')
                    else:
                        with path.open('a', encoding='utf-8') as output:
                            output.write('\n[Synthetic fixture](https://example.invalid/' + retired + ')\n')
                    with self.assertRaisesRegex(ValueError, 'Retired game presentation'):
                        check_profile(root)


    def test_personal_name_is_absent_from_profile_copy(self):
        with presentation_fixture() as root:
            path = root / 'README.md'
            path.write_text(path.read_text(encoding='utf-8') + '\nJuri\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'without a personal name'):
                check_profile(root)

    def test_selected_card_cannot_silently_disappear(self):
        for route in CARD_ROUTES:
            with self.subTest(route=route), presentation_fixture() as root:
                path = root / 'README.md'
                path.write_text(path.read_text(encoding='utf-8').replace(route, 'https://example.invalid/'), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'Four reviewed project routes'):
                    check_profile(root)

    def test_public_contact_and_fold(self):
        for name in ENTRIES:
            with self.subTest(name=name):
                page = (ROOT / name).read_text(encoding='utf-8')
                front, more = page.split('<details>')
                self.assertEqual(front.count('<img '), 5)
                self.assertEqual(more.count('<img '), 4)
                self.assertEqual(page.count('mailto:'), 1)
                self.assertIn('href="mailto:info@halveth.de">info@halveth.de</a>', front)

    def test_card_loading_contract_in_each_language(self):
        for name in ENTRIES:
            for old, new, error in (
                ('https://raw.githubusercontent.com/Juri-Halveth/Juri-Halveth/main/', '', 'Four reviewed project routes'),
                ('align="middle"', 'align="baseline"', 'Keep project links aligned'),
                ('alt=""', 'alt="Preview"', 'Linked fallback text'),
                ('alt=""', 'alt=" "', 'Linked fallback text'),
                ('alt=""', '', 'Linked fallback text'),
                ('?v=', '?v=bad', 'Stale profile image URL'),
                ('<details>', '<div>', 'Missing text navigation'),
                ('aria-label="', 'title="', 'Accessible card description'),
                ('width="392"', '', 'Reserve the SVG dimensions'),
                ('height="206"', 'height="207"', 'Reserve the SVG dimensions'),
            ):
                with self.subTest(name=name, mutation=new), presentation_fixture() as root:
                    path = root / name
                    text = path.read_text(encoding='utf-8')
                    self.assertIn(old, text)
                    path.write_text(text.replace(old, new, 1), encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, error):
                        check_profile(root)

    def test_every_illustration_has_a_text_route_and_a_matching_label(self):
        for name in ENTRIES:
            with self.subTest(name=name), presentation_fixture() as root:
                path = root / name
                original = path.read_text(encoding='utf-8')
                self.assertEqual(original.count('<img '), 9)
                target = f']({PRIMARY_ENTRIES[name]}arbeiten/#gegenprobe)'
                self.assertIn(target, original)
                path.write_text(original.replace(target, 'Missing'), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'Missing text navigation'):
                    check_profile(root)
                path.write_text(original.replace('aria-label="', 'aria-label="Unrelated '), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'Accessible card description'):
                    check_profile(root)

    def test_missing_local_attribution_document_is_rejected(self):
        with presentation_fixture() as root:
            (root / 'ASSET-NOTICES.md').unlink()
            with self.assertRaisesRegex(ValueError, 'Missing local document'):
                check_profile(root)

    def test_active_svg_content_is_rejected(self):
        with presentation_fixture() as root:
            path = root / 'assets/profile-learning.de.svg'
            path.write_text(path.read_text(encoding='utf-8').replace('</svg>', '<script>alert(1)</script></svg>'), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Active profile card content'):
                check_profile(root)

    def test_existing_gateway_provenance_is_preserved(self):
        with presentation_fixture() as root:
            (root / GATEWAY_IMAGE).write_text('<svg/>', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'gateway image'):
                check_profile(root)
