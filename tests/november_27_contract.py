#!/usr/bin/env python3
"""Exact editorial and rollover contract for the November 27 edition."""
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
cov=json.loads((R/'editions/2026-11-27/coverage.json').read_text())
manifest=json.loads((R/'editions.json').read_text())
expected={
 'Ten trends to watch in 2027':'tom-standages-ten-trends-to-watch-in-2027',
 'The US in Brief: What America’s spies knew about Alice Huang':'jensen-huangs-fall-is-bad-news-for-silicon-valleys-accelerationists',
 'Inside Geopolitics: Has China’s rise been good for the world?':'has-chinas-rise-been-good-for-the-world',
 'The US in Brief: Fury at Jensen’s return':'jensen-huang-returns-but-nvidia-will-never-be-the-same',
 'The US in Brief: Tariffying possibilities':'are-americas-supply-chains-really-more-vulnerable-than-chinas',
 'The Insider: What to expect in 2027':'the-world-ahead-what-to-expect-in-2027',
 'Robots will have a staggering economic impact':'robots-will-have-a-staggering-economic-impact',
 'The US in Brief: A turbulent Turkey Day':'america-needs-to-slash-red-tape-and-build',
}
assert {c['title']:c['canonical'].rsplit('/',1)[-1] for c in cov['cards']}==expected
assert (cov['reviewedSources'],cov['editorialSources'],cov['nonEditorialSources'])==(10,8,2)
assert cov['duplicatePromotions']==0 and cov['status']=='completed'
assert cov['dataThrough']=='2026-11-27T13:05:55+01:00'
assert {c['title']:c['duration'] for c in cov['cards'] if c['mode']=='watch'}=={
 'Inside Geopolitics: Has China’s rise been good for the world?':'43 min watch',
 'The Insider: What to expect in 2027':'45 min watch',
}
assert len(cov['cards'])==len({c['id'] for c in cov['cards']})==8
paths=['editions/2026-11-27/']+([''] if manifest['latest']=='2026-11-27' else [])
for path in paths:
 s=BeautifulSoup((R/path/'index.html').read_text(),'html.parser')
 assert 'completed edition' in s.select_one('.week-note').get_text()
 assert 'checked 27 Nov 2026' in s.get_text()
 assert 'HTTP 403' in s.select_one('.hero-deck').get_text()
 assert 'not published by or affiliated with The Economist' in s.get_text()
 for c in cov['cards']:
  a=s.find(id=c['id']);assert a
  assert a.h3.get_text()==c['title'] and a.select_one('.preview').get_text()==c['preview']
  assert a.select_one('.duration').get_text()==c['duration']
  link=a.select_one('.open-link');assert link['href']==c['canonical']
  assert c['duration'] in link.get_text() and 'economist.com' in link.get_text()
  u=urlsplit(link['href']);assert u.scheme=='https' and u.hostname=='www.economist.com' and not u.query and not u.fragment
  if c['mode']=='watch':assert 'video' in a['class'] and a['data-mode']=='watch' and a.select_one('.play')
  else:assert c['duration']=='~5 min read (est.)'
  if c['type']=='us':assert c['cta']=='Related analysis'
 assert len(s.select('.item-card'))==8
 for a in s.select('.edition-inner a'):
  absolute=urljoin('https://example.invalid/'+path,a['href'])
  local=R/urlsplit(absolute).path.lstrip('/')/'index.html'
  assert local.exists(),local
previous=json.loads((R/'editions/2026-11-20/coverage.json').read_text())
assert (previous['reviewedSources'],previous['editorialSources'],previous['nonEditorialSources'])==(10,9,1)
assert len(previous['cards'])==9
assert 'no source or card was counted twice' in previous['recheckNote']
print('November 27 contract passed: 8 exact additions, 2 videos (43/45 min), 2 service exclusions, prior notice not double-counted, source cutoff and navigation')
