#!/usr/bin/env python3
"""December 18 coverage, clean links, and archive rollover."""
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, Tag


def required(parent: Tag, selector: str) -> Tag:
    result = parent.select_one(selector)
    assert result is not None, selector
    return result

ROOT = Path(__file__).resolve().parents[1]
END = '2026-12-18'
ARCHIVE = f'editions/{END}/'
BASE = 'https://example.invalid/economist-briefing/'
manifest = json.loads((ROOT / 'editions.json').read_text())
entry = next(e for e in manifest['editions'] if e['end'] == END)
coverage = json.loads((ROOT / entry['coverage']).read_text())
assert entry['start'] == '2026-12-12' and entry['href'] == ARCHIVE
assert entry['status'] == coverage['status'] == 'completed'
assert entry['dataThrough'] == coverage['dataThrough'] == '2026-12-18T22:02:49+01:00'
for key in ('reviewedSources', 'editorialSources', 'nonEditorialSources', 'checkedAt'):
    assert entry[key] == coverage[key]
assert (coverage['reviewedSources'], coverage['editorialSources'], coverage['nonEditorialSources']) == (12, 7, 5)
assert coverage['attentionSources'] == 1
assert coverage['duplicatePromotions'] == 1

expected = {
    'The World in Brief: Congress overrides Epstein veto': '/united-states/2026/12/18/donald-trumps-epstein-problem-isnt-going-away',
    'A round-up of our latest analysis': '/united-states/2026/12/10/why-does-congress-need-to-protect-college-sports',
    'If AI takes all the jobs, what will people do all day?': '/interactive/christmas-specials/2026/12/17/if-ai-takes-all-the-jobs-what-will-people-do-all-day',
    'The World in Brief: Trump says no to Epstein files release': '/the-world-in-brief/2026/12/17/0aa90e6a-abf5-476f-a613-27e6a13c27d7',
    'The Insider: How we pick our country of the year': '/insider/the-insider/how-does-the-economist-pick-its-country-of-the-year',
    'The World in Brief: Trump calls for Zelensky to step down': '/the-world-in-brief/2026/12/16/e6807b51-64a4-4074-a846-53418921ad4a',
    'New long-haul flights will connect unlikely cities in 2027': '/the-world-ahead/2026/11/18/new-long-haul-flights-will-connect-unlikely-cities-in-2027',
}
cards = coverage['cards']
assert len(cards) == entry['count'] == len(expected) == len({c['id'] for c in cards})
assert {c['title']: urlsplit(c['canonical']).path for c in cards} == expected
assert [(c['title'], c['duration']) for c in cards if c['mode'] == 'watch'] == [
    ('The Insider: How we pick our country of the year', '45 min watch')
]
assert all(c['duration'] == 'Read time not supplied' for c in cards if c['mode'] == 'read')
assert [c['receivedAt'] for c in cards] == sorted((c['receivedAt'] for c in cards), reverse=True)
assert len([c for c in cards if c['type'] == 'world']) == 3

for location in [ARCHIVE] + ([''] if manifest['latest'] == END else []):
    page = BeautifulSoup((ROOT / location / 'index.html').read_text(), 'html.parser')
    assert 'completed edition' in required(page, '.week-note').get_text()
    assert '12 source emails reviewed' in required(page, '.section-head').get_text()
    assert 'newsletter emails' in required(page, '.hero-deck').get_text()
    assert required(page, '.filters [data-filter="world"]').get_text() == 'World in Brief'
    assert [required(a, 'h3').get_text() for a in page.select('.item-card')] == [c['title'] for c in cards]
    for c in cards:
        node = page.find(id=c['id'])
        assert isinstance(node, Tag), c['id']
        link = required(node, '.open-link')
        assert (node['data-mode'], node['data-type']) == (c['mode'], c['type'])
        assert required(node, '.preview').get_text() == c['preview']
        assert required(node, '.duration').get_text() == c['duration']
        assert link['href'] == c['canonical']
        assert all(x in link.get_text() for x in (c['cta'], 'economist.com', c['duration']))
        url = urlsplit(str(link['href']))
        assert (url.scheme, url.netloc, url.query, url.fragment) == ('https', 'www.economist.com', '', '')
        assert bool(node.select_one('.play')) == (c['mode'] == 'watch')
    tabs = {urljoin(BASE + location, str(a['href'])) for a in page.select('.edition-inner a')}
    assert tabs == {BASE + item['href'] for item in manifest['editions'] if item['end'] != END}

print('December 18 contract passed: 12 sources, 7 exact cards, 1 sourced video, clean links and complete navigation')
