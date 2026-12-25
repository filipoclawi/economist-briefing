#!/usr/bin/env python3
"""December 25 editorial coverage and cross-edition rollover contract."""
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup, Tag


def required(parent: Tag, selector: str) -> Tag:
    node = parent.select_one(selector)
    assert node is not None, selector
    return node

R = Path(__file__).resolve().parents[1]
END = '2026-12-25'
manifest = json.loads((R / 'editions.json').read_text())
entry = next(e for e in manifest['editions'] if e['end'] == END)
cov = json.loads((R / entry['coverage']).read_text())
expected = {
    'The world’s most liveable cities': 'the-worlds-most-and-least-liveable-cities-in-2026',
    'The World in Brief: America and China extend trade truce': 'how-china-continues-to-evade-americas-tech-export-rules',
    'The Insider: The stories that defined 2026': 'the-year-in-review-the-stories-that-defined-2026',
    'The World in Brief: Israel to resume Syria negotiations': 'gadi-eisenkot-has-a-bulging-intray',
    'The World in Brief: Congress passes AI chip curbs': 'how-china-continues-to-evade-americas-tech-export-rules',
    'Asia Bulletin: A secret book club for Afghan women': 'reading-kafka-in-kabul',
    'The World in Brief: Israel’s new government “will not surrender”': 'gadi-eisenkot-has-a-bulging-intray',
    'Well Informed: Do digestifs help digestion?': 'do-digestifs-help-digestion',
    'Our word of the year': 'and-the-economists-word-of-the-year-for-2026-is',
    'Our country of the year': 'the-economists-country-of-the-year-for-2026',
    'The World in Brief: Luigi Mangione sentenced in federal trial': 'luigi-mangiones-manifesto-reveals-his-hatred-of-insurance-companies',
}
assert entry['start'] == '2026-12-19'
assert entry['status'] == cov['status'] == 'completed'
assert (cov['reviewedSources'], cov['editorialSources'], cov['nonEditorialSources']) == (14, 11, 3)
assert cov['duplicatePromotions'] == cov['attentionSources'] == 0
assert cov['duplicateEpisodeMentions'] == cov['upcomingEpisodeTeasers'] == 1
assert cov['dataThrough'] == entry['dataThrough'] == '2026-12-24T12:59:59+01:00'
for key in ('reviewedSources', 'editorialSources', 'nonEditorialSources', 'checkedAt'):
    assert entry[key] == cov[key]
cards = cov['cards']
assert len(cards) == entry['count'] == len(expected) == len({c['id'] for c in cards})
assert {c['title']: c['canonical'].rsplit('/', 1)[-1] for c in cards} == expected
assert [c['receivedAt'] for c in cards] == sorted((c['receivedAt'] for c in cards), reverse=True)
assert [(c['title'], c['duration']) for c in cards if c['mode'] == 'watch'] == [
    ('The Insider: The stories that defined 2026', '45 min watch')
]
assert sum(c['type'] == 'world' for c in cards) == 5
assert sum(c['type'] == 'weekly' for c in cards) == 5
for c in cards:
    u = urlsplit(c['canonical'])
    assert (u.scheme, u.hostname, u.query, u.fragment) == ('https', 'www.economist.com', '', '')
    if c['mode'] == 'read':
        assert re.fullmatch(r'~\d+ min read \(est\.\)', c['duration'])
        assert 'not a measured article runtime' in c['durationBasis']
    if c['type'] == 'world':
        assert c['cta'].startswith('Related analysis')
for loc in [entry['href']] + ([''] if manifest['latest'] == END else []):
    s = BeautifulSoup((R / loc / 'index.html').read_text(), 'html.parser')
    assert 'HTTP 403' in required(s, '.hero-deck').get_text()
    assert 'newsletter emails' in required(s, '.hero-deck').get_text()
    assert '14 source emails reviewed' in required(s, '.section-head').get_text()
    assert 'not measured runtimes' in required(s, '.section-head').get_text()
    assert 'completed edition' in required(s, '.week-note').get_text()
    assert 'checked 25 Dec 2026' in required(s, '.week-note').get_text()
    assert [required(a, 'h3').get_text() for a in s.select('.item-card')] == [c['title'] for c in cards]
    for c in cards:
        a = required(s, '#' + c['id'])
        assert required(a, '.preview').get_text() == c['preview']
        assert required(a, '.duration').get_text() == c['duration']
        assert (a['data-mode'], a['data-type']) == (c['mode'], c['type'])
        link = required(a, '.open-link')
        assert link['href'] == c['canonical']
        assert all(t in link.get_text() for t in (c['cta'], 'economist.com', c['duration']))
        assert bool(a.select_one('.play')) == ('video' in a['class']) == (c['mode'] == 'watch')
    assert 'not published by or affiliated with The Economist' in s.get_text()

# Every archive retains reachable tabs and correctly rebased, versioned assets.
for e in manifest['editions']:
    s = BeautifulSoup((R / e['href'] / 'index.html').read_text(), 'html.parser')
    tabs = {urljoin('https://example.invalid/' + e['href'], str(a['href'])) for a in s.select('.edition-inner a')}
    assert tabs == {'https://example.invalid/' + x['href'] for x in manifest['editions'] if x['end'] != e['end']}
    for node, attr in [(required(s, 'link[rel="stylesheet"]'), 'href'), (required(s, 'script[src]'), 'src')]:
        url = urlsplit(urljoin('https://example.invalid/' + e['href'], str(node[attr])))
        assert (R / url.path.lstrip('/')).exists()
        assert url.query == 'v=20261225'
    assert f"{e['start']} – {e['end']}" in required(s, '.utility .hide-mobile').get_text()
prior = json.loads((R / 'editions/2026-12-18/coverage.json').read_text())
replay = [c for c in prior['cards'] if c['canonical'].endswith('/how-does-the-economist-pick-its-country-of-the-year')]
assert len(replay) == 1 and replay[0]['duration'] == '45 min watch'
assert not any(c['canonical'] == replay[0]['canonical'] for c in cards)
print('December 25 contract passed: 14 reviewed sources, 11 exact cards, 1 video (45 min), 3 service exclusions, replay dedupe, labelled estimates and all archive tabs/assets')
