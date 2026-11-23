#!/usr/bin/env python3
"""Verify the completed November 20 recovery and stable archive links."""
import json
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

ROOT = Path(__file__).resolve().parents[1]
END = '2026-11-20'
START = '2026-11-14'
ARCHIVE = f'editions/{END}/'
BASE = 'https://example.invalid/economist-briefing/'
manifest = json.loads((ROOT / 'editions.json').read_text())
coverage = json.loads((ROOT / ARCHIVE / 'coverage.json').read_text())
entry = next(e for e in manifest['editions'] if e['end'] == END)
assert (entry['start'], entry['href'], entry['status'], entry['count']) == (START, ARCHIVE, 'completed', 9)
assert (coverage['reviewedSources'], coverage['editorialSources'], coverage['nonEditorialSources'], coverage['attentionSources']) == (10, 9, 1, 1)
assert coverage['dataThrough'] == entry['dataThrough'] == '2026-11-20T13:05:02+01:00'
expected = {
    'The US in Brief: Semiconductor espionage': 'america-must-get-serious-about-chinese-chip-spying',
    'The four colluding powers that threaten the West': 'deeper-collusion-between-hostile-powers-threatens-the-west',
    'The US in Brief: Hakeem Jeffries wins House speaker nomination': 'the-democrats-have-won-the-biggest-congressional-landslide-in-50-years',
    'The Insider: The growing threat of the axis of malice': 'the-growing-threat-of-the-axis-of-malice',
    'The US in Brief: A reel big win in Alaska': 'forget-michigan-a-disaster-in-alaska-could-cost-democrats-the-senate',
    'The US in Brief: Mamdani disbands NYPD protest unit': 'ices-impunity-is-a-formula-for-more-violence',
    'Inside Tech: The technologies to watch in 2027': 'the-technologies-to-watch-in-2027',
    'The US in Brief: A warning for Warren': 'how-the-democrats-will-wield-their-power',
    'How to stop procrastinating': 'how-to-stop-procrastinating',
}
cards = coverage['cards']
assert len(cards) == len({c['id'] for c in cards}) == len(expected)
assert {c['title']: c['canonical'].rsplit('/', 1)[-1] for c in cards} == expected
assert {c['title']: c['duration'] for c in cards if c['mode'] == 'watch'} == {
    'Inside Tech: The technologies to watch in 2027': '43 min watch',
    'The Insider: The growing threat of the axis of malice': '45 min watch',
}
assert all(c['duration'] == 'Read time not supplied' for c in cards if c['mode'] == 'read')
assert all(c['cta'] == 'Related analysis' for c in cards if c['type'] == 'us')


def required(parent: Tag, selector: str) -> Tag:
    node = parent.select_one(selector)
    assert node is not None, selector
    return node


paths = [ARCHIVE, ''] if manifest['latest'] == END else [ARCHIVE]
for path in paths:
    html = (ROOT / path / 'index.html').read_text()
    soup = BeautifulSoup(html, 'html.parser')
    assert f'{START} – {END}' in required(soup, '.edition-inner [aria-current="page"]').get_text()
    assert 'completed edition' in required(soup, '.week-note').get_text().lower()
    assert 'newsletter emails' in required(soup, '.hero-deck').get_text()
    assert 'HTTP 403' in required(soup, '.hero-deck').get_text()
    for card in cards:
        node = required(soup, '#'+card['id'])
        assert required(node, 'h3').get_text() == card['title']
        assert required(node, '.preview').get_text() == card['preview']
        assert required(node, '.duration').get_text() == card['duration']
        assert required(node, '.open-link')['href'] == card['canonical']
        if card['mode'] == 'watch':
            assert 'video' in node['class'] and node.select_one('.play')
    assert len(soup.select('.item-card')) == len(cards)
    assert len(soup.select('.edition-inner a')) == len(manifest['editions']) - 1
    assert 'editions/2026-11-27/' not in html or manifest['latest'] > END
    hrefs = {urljoin(BASE+path, str(a['href'])) for a in soup.select('.edition-inner a')}
    assert BASE+'editions/2026-11-13/' in hrefs
print('November 20 contract passed: 10 sources, nine previews, two sourced video durations, one account exclusion and previous archive navigation')
