#!/usr/bin/env python3
"""December 4 source accounting, edition mirror, canonical links and rollover."""
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, Tag


def require_tag(node: Tag, selector: str) -> Tag:
    result = node.select_one(selector)
    assert result is not None, selector
    return result

ROOT = Path(__file__).resolve().parents[1]
EDITION = '2026-12-04'
FOLDER = ROOT / 'editions' / EDITION
manifest = json.loads((ROOT / 'editions.json').read_text())
coverage = json.loads((FOLDER / 'coverage.json').read_text())
entry = next(e for e in manifest['editions'] if e['end'] == EDITION)
assert entry['status'] == coverage['status'] == 'completed'
assert entry['start'] == '2026-11-28'
assert entry['dataThrough'] == coverage['dataThrough'] == '2026-12-04T13:05:21+01:00'
assert (coverage['reviewedSources'], coverage['editorialSources'], coverage['nonEditorialSources']) == (12, 9, 3)
assert (coverage['duplicatePromotions'], coverage['attentionSources']) == (1, 2)
assert all(entry[k] == coverage[k] for k in ('reviewedSources', 'editorialSources', 'nonEditorialSources', 'checkedAt'))
expected = {
    'The US in Brief: Jensen Huang fails to charm senators': 'jensen-huangs-testimony-raises-tricky-new-questions-for-nvidia',
    'When China makes everything': 'when-china-makes-everything',
    'The US in Brief: The Nvidia saga continues': 'not-all-americas-new-chip-curbs-on-china-are-well-advised',
    'The Insider: An interview with Bill Gates': 'an-interview-with-bill-gates',
    'The US in Brief: Not-quite-total recall': 'jensen-huang-returns-but-nvidia-will-never-be-the-same',
    'The US in Brief: Fort Hood shooter gets a reprieve': 'the-war-room-newsletter-the-curious-case-of-firing-squads',
    'Inside Tech: Nick Clegg on big tech’s Trump problem': 'an-interview-with-nick-clegg',
    'The US in Brief: The bambino of silicon?': 'republican-lawmakers-are-in-revolt-over-jensen-huangs-return',
    'The sexual recession is getting worse': 'the-rich-worlds-sexual-recession-is-getting-worse',
}
cards = coverage['cards']
assert entry['count'] == len(cards) == len({c['id'] for c in cards}) == len(expected)
assert {c['title']: c['canonical'].rsplit('/', 1)[-1] for c in cards} == expected
assert [c['receivedAt'] for c in cards] == sorted((c['receivedAt'] for c in cards), reverse=True)
assert {c['title']: c['duration'] for c in cards if c['mode'] == 'watch'} == {
    'Inside Tech: Nick Clegg on big tech’s Trump problem': '37 min watch',
    'The Insider: An interview with Bill Gates': '68 min watch',  # Recording confirmed by the December 7 newsletter.
}
for location in [entry['href']] + ([''] if manifest['latest'] == EDITION else []):
    soup = BeautifulSoup((ROOT / location / 'index.html').read_text(), 'html.parser')
    assert '12 source emails reviewed' in require_tag(soup, '.section-head').get_text()
    assert 'not independently reviewed' in require_tag(soup, '.hero-deck').get_text()
    assert [a['id'] for a in soup.select('.item-card')] == [c['id'] for c in cards]
    for c in cards:
        a = require_tag(soup, '#' + c['id'])
        assert a['data-mode'] == c['mode'] and a['data-type'] == c['type']
        assert require_tag(a, 'h3').get_text() == c['title']
        assert require_tag(a, '.preview').get_text() == c['preview']
        assert require_tag(a, '.duration').get_text() == c['duration']
        link = require_tag(a, '.open-link')
        assert link['href'] == c['canonical'] and c['cta'] in link.get_text()
        u = urlsplit(str(link['href']))
        assert (u.scheme, u.netloc, u.query, u.fragment) == ('https', 'www.economist.com', '', '')
        if c['mode'] == 'watch':
            assert 'video' in a['class'] and a.select_one('.play') and c['cta'] == 'Watch briefing'
        else:
            assert c['duration'] == 'Read time not supplied'
        if c['type'] == 'us':
            assert c['cta'] == 'Related analysis'
    assert len(soup.select('.edition-inner > *')) == len(manifest['editions'])
    for a in soup.select('.edition-inner a'):
        path = urlsplit(urljoin('https://example.invalid/' + location, str(a['href']))).path.lstrip('/')
        assert (ROOT / path / 'index.html').is_file(), path

previous = json.loads((ROOT / 'editions/2026-11-27/coverage.json').read_text())
assert (previous['reviewedSources'], len(previous['cards'])) == (10, 8)
print('December 4 contract passed: 12 source dispositions, 9 exact cards, 2 sourced video times, links and archive navigation')
