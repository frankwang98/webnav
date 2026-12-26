import markdown
import json,pathlib,html,collections,urllib.parse
p=pathlib.Path(__file__).resolve().parents[1];links=json.loads((p/'data/links.json').read_text());health={x['id']:x for x in json.loads((p/'data/health.json').read_text())}
assert len({x['id'] for x in links})==len(links)
for x in links:
 assert x['url'].startswith(('https://','http://'))
 h=health.get(x['id'],{});x['status']=h.get('status',x['status']);x['health']=h
# HTML carries all cards; script enhances filtering, so no JS still leaves links usable.
e=lambda s:html.escape(str(s),quote=True)
labels={'reachable':'HTTP 可达','review':'待确认','internal':'仅内网','unchecked':'未探测'}
cards=[]
for x in links:
 badge=labels[x['status']];note=x.get('note','');detail=x['health'].get('detail','')
 cards.append(f'''<article class="card" data-id="{e(x['id'])}" data-category="{e(x['category'])}" data-kind="{e(x['kind'])}" data-status="{e(x['status'])}" data-featured="{str(x['featured']).lower()}" data-search="{e((x['name']+' '+x['description']+' '+x['category']+' '+x['url']).lower())}"><div class="card-top"><span class="monogram">{e(x['name'][0].upper())}</span><span class="badge {e(x['status'])}" title="{e(detail)}">{badge}</span><button class="save" type="button" aria-label="收藏 {e(x['name'])}" aria-pressed="false">☆</button></div><a class="destination" title="{e(x['name'])}" href="{e(x['url'])}" target="_blank" rel="noopener noreferrer"><h3>{e(x['name'])} <span class="card-arrow" aria-hidden="true">↗</span></h3></a><p>{e(x['description'])}</p>{f'<p class="note">{e(note)}</p>' if note else ''}{f'<details><summary>检查说明</summary><p>{e(detail)}</p><small>{e(x["health"].get("checked_at",""))}</small></details>' if x['status']=='review' else ''}<div class="card-bottom"><span>{e(x['category'])} · {e(x['kind'])}</span><span>{'原有条目' if x['source']=='legacy' else '个人项目' if x['source']=='personal' else '本次精选'}</span></div></article>''')
categories=list(dict.fromkeys(x['category'] for x in links))
nav=''.join(f'<button type="button" data-category="{e(c)}">{e(c)} <span>{sum(x["category"]==c for x in links)}</span></button>' for c in categories)
# Stable launcher defaults use real site favicons; saved directory links replace them in the browser.
quick_defaults=[
 ('Google','https://www.google.com/'),('ChatGPT','https://chatgpt.com/'),
 ('Claude','https://claude.ai/'),('Gemini','https://gemini.google.com/'),
 ('GitHub','https://github.com/'),('YouTube','https://www.youtube.com/'),
 ('X','https://x.com/'),('DeepSeek','https://chat.deepseek.com/')
]
def favicon(url): return 'https://www.google.com/s2/favicons?domain_url='+urllib.parse.quote(url,safe='')+'&sz=128'
quicks='\n'.join(f'<a class="quick-link" href="{e(url)}" target="_blank" rel="noopener noreferrer" title="{e(name)}"><span class="quick-icon"><img src="{e(favicon(url))}" alt="" width="28" height="28" loading="lazy" referrerpolicy="no-referrer"><span class="icon-fallback">{e(name[0].upper())}</span></span><span class="quick-name">{e(name)}</span></a>' for name,url in quick_defaults)
discovery=json.loads((p/'data/discovery.json').read_text())
assert all(x['url'].startswith('https://') for x in discovery)
assert not {x['url'] for x in discovery}&{x['url'] for x in links}
discovery_json=json.dumps(discovery,ensure_ascii=False).replace('<','\\u003c')
english=json.loads((p/'data/en.json').read_text())
for item in links+discovery:
 for key in ('name','description','note','category'):
  value=item.get(key,'')
  if any('一'<=char<='龥' for char in value) and value not in english:
   raise ValueError(f'Missing English translation in data/en.json: {value}')
template=(p/'index.template.html').read_text();template=template.replace('{{DISCOVERY}}',discovery_json).replace('{{CARDS}}','\n'.join(cards)).replace('{{QUICKS}}',quicks).replace('{{CATEGORIES}}',nav).replace('{{COUNT}}',str(len(links))).replace('{{REVIEW}}',str(sum(x['status']=='review' for x in links)))
# Render the same Markdown that GitHub displays; no client-side fetch is needed.
toolkit_markdown=(p/'toolkit/README.md').read_text()
toolkit_html=markdown.markdown(toolkit_markdown,extensions=['extra','sane_lists'],output_format='html5')
english_html=markdown.markdown((p/'toolkit/README.en.md').read_text(),extensions=['extra','sane_lists'],output_format='html5')
template=template.replace('{{TOOLKIT_RECORDS}}',toolkit_html).replace('{{TOOLKIT_EN}}',english_html)
template=template.replace('{{EN_JSON}}',json.dumps(english,ensure_ascii=False).replace('<',r'\u003c'))
assert not any(token in template for token in ['{{CARDS}}', '{{QUICKS}}', '{{CATEGORIES}}', '{{DISCOVERY}}', '{{TOOLKIT_RECORDS}}']), 'Unresolved template placeholder'
(p/'index.html').write_text(template)
(p/'data/catalog.json').write_text(json.dumps(links,ensure_ascii=False,indent=2)+'\n')
print(f'Built {len(links)} cards, legacy entries retained according to owner decisions; {sum(x["status"]=="review" for x in links)} need review.')
