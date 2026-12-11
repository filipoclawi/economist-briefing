#!/usr/bin/env python3
"""December 11 exact additions, replay reconciliation and source accounting."""
import json
from pathlib import Path
from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup, Tag

def required(parent: Tag, selector: str) -> Tag:
 result = parent.select_one(selector)
 assert result is not None, selector
 return result
R = Path(__file__).resolve().parents[1]
manifest = json.loads((R/'editions.json').read_text())
cov = json.loads((R/'editions/2026-12-11/coverage.json').read_text())
entry = next(e for e in manifest['editions'] if e['end']=='2026-12-11')
expected = {
 'The US in Brief: Chuck Schumer plans his exit': 'democrats-choose-consistency-for-now',
 'Inside Defence: Will defence startups change warfare?': 'will-americas-defence-start-ups-change-warfare',
 'The US in Brief: Four days to stop a shutdown': 'the-democrats-plans-to-help-ukraine',
 'The US in Brief: AOC forgoes a White House bid': 'democrats-choose-consistency-for-now',
 'The Insider: How Vladimir Putin’s war is wrecking Russia': 'how-vladimir-putins-war-is-wrecking-russia',
 'Vladimir Putin has gravely wounded his own country': 'how-putins-war-is-wrecking-russia',
}
assert (cov['reviewedSources'],cov['editorialSources'],cov['nonEditorialSources']) == (7,6,1)
assert cov['status'] == entry['status'] == 'completed'
assert cov['duplicatePromotions'] == 0
assert cov['dataThrough'] == '2026-12-10T20:40:34+01:00'
assert len(cov['cards']) == entry['count'] == len(expected)
assert {c['title']:c['canonical'].rsplit('/',1)[-1] for c in cov['cards']} == expected
assert {c['title']:c['duration'] for c in cov['cards'] if c['mode']=='watch'} == {
 'Inside Defence: Will defence startups change warfare?': '35 min watch',
 'The Insider: How Vladimir Putin’s war is wrecking Russia': '45 min watch',
}
assert len({c['id'] for c in cov['cards']}) == 6
assert [c['receivedAt'] for c in cov['cards']] == sorted((c['receivedAt'] for c in cov['cards']),reverse=True)
for location in [entry['href']] + ([''] if manifest['latest']=='2026-12-11' else []):
 s = BeautifulSoup((R/location/'index.html').read_text(),'html.parser')
 assert '7 source emails reviewed' in required(s,'.section-head').get_text()
 assert 'HTTP 403' in required(s,'.hero-deck').get_text()
 assert 'checked 11 Dec 2026' in required(s,'.week-note').get_text()
 assert len(s.select('.item-card')) == 6
 for c in cov['cards']:
  a = s.find(id=c['id']); assert a
  assert required(a,'h3').get_text() == c['title']
  assert required(a,'.preview').get_text() == c['preview']
  assert required(a,'.duration').get_text() == c['duration']
  assert (a['data-mode'],a['data-type']) == (c['mode'],c['type'])
  link = required(a,'.open-link')
  assert link['href'] == c['canonical']
  assert c['duration'] in link.get_text() and 'economist.com' in link.get_text()
  u = urlsplit(str(link['href']))
  assert (u.scheme,u.netloc,u.query,u.fragment) == ('https','www.economist.com','','')
  if c['mode']=='watch':
   assert 'video' in a['class'] and a.select_one('.play')
   assert c['cta']=='Watch briefing'
  else: assert c['duration']=='~5 min read (est.)'
  if c['type']=='us': assert c['cta']=='Related analysis'
 for a in s.select('.edition-inner a'):
  p = urlsplit(urljoin('https://example.invalid/'+location,str(a['href']))).path.lstrip('/')
  assert (R/p/'index.html').is_file()
old = json.loads((R/'editions/2026-12-04/coverage.json').read_text())
assert old['reviewedSources']==12 and len(old['cards'])==9
assert 'without incrementing source counts' in old['recheckNote']
gates = [c for c in old['cards'] if c['canonical'].endswith('/an-interview-with-bill-gates')]
assert len(gates)==1 and gates[0]['duration']=='68 min watch'
assert not any(c['canonical']==gates[0]['canonical'] for c in cov['cards'])
print('December 11 contract passed: 6 exact additions, 2 videos (35/45 min), 1 notice excluded, Gates runtime corrected to 68 min with no duplicate')
