"""Check Provo district pages. Write only private receipts and changes for owner review."""
import argparse
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from scripts.neighborhood_studies import INVENTORY, digest, encode, read, require

DISTRICTS = {'North':284,'East':310,'West':326,'Northwest':363,'Central':375}
BASE = 'https://www.provo.gov'
RELEVANT = re.compile(r'traffic|study|studies|crosswalk|crossing|speed|intersection|signal|calming|minutes|slides|presentation|stop sign|school zone|agenda|meeting deck', re.I)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = {}
        self.active = None

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        attrs = dict(attrs)
        self.active = urljoin(BASE, attrs.get('href',''))
        self.label = [attrs.get('title',''), attrs.get('aria-label','')]

    def handle_data(self, data):
        if self.active:
            self.label.append(data)

    def handle_endtag(self, tag):
        if tag != 'a' or not self.active:
            return
        url = urlsplit(self.active)
        self.active = None
        match = re.match(r'/((?:DocumentCenter/View|AgendaCenter/ViewFile/Minutes|AgendaCenter/ViewFile/Agenda)/[\w-]+)', url.path,re.I)
        if url.hostname not in ('www.provo.gov','provo.gov') or not match:
            return
        path = match[1]
        key = path.split('/')[-1] if path.lower().startswith('documentcenter') else path.replace('/','-')
        title = ' '.join(' '.join(self.label).split())
        self.links.setdefault(key,dict(url=BASE+'/'+path,labels=[]))['labels'].append(title)


def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':'BikeWalk Provo study inventory/1.0'}),timeout=25) as response:
        require(urlsplit(response.url).hostname in ('provo.gov','www.provo.gov'), 'unexpected redirect')
        result=response.read(80_000_001)
        require(0<len(result)<=80_000_000, 'unexpected size')
        return result


def changes(previous,current):
    before,after=set(previous),set(current)
    return dict(added=sorted(after-before),missing=sorted(before-after),
                revised=sorted(k for k in before&after if current[k]['sha256']!=previous[k]['sha256']))


def scan(folder, download=fetch):
    folder.mkdir(exist_ok=True,parents=True,mode=0o700)
    baseline=folder/'last-success.json'
    previous=read(baseline)['documents'] if baseline.exists() else {
        r['id']:dict(sha256=r['sha256'],url=r['url']) for r in read(INVENTORY)['sources']}
    links={}
    for district,number in DISTRICTS.items():
        parser=Links()
        parser.feed(download(f'{BASE}/{number}/{district}-District').decode('utf8'))
        require(parser.links and any(RELEVANT.search(' '.join(v['labels'])) for v in parser.links.values()), 'incomplete page: '+district)
        for key,item in parser.links.items():
            if key not in previous and not RELEVANT.search(' '.join(item['labels'])):
                continue
            row=links.setdefault(key,dict(url=item['url'],districts=[],labels=[]))
            row['districts'].append(district)
            row['labels'].extend(item['labels'])
    raw=folder/'originals'
    raw.mkdir(exist_ok=True)
    for key,row in links.items():
        data=download(row['url'])
        require(data.startswith((b'%PDF-',b'PK')), 'unexpected document: '+key)
        row['sha256']=digest(data)
        path=raw/row['sha256']
        if not path.exists():
            path.write_bytes(data)
        require(digest(path.read_bytes())==row['sha256'],'stored hash mismatch')
    diff=changes(previous,links)
    receipt=dict(checkedAt=datetime.now(timezone.utc).isoformat(),documents=links)
    if any(diff.values()):
        review=dict(changes=diff,before=previous,**receipt)
        name=folder/('review-'+digest(encode(review))+'.json')
        name.write_bytes(encode(review))
        diff['review']=str(name)
    temp=folder/'last-success.tmp'
    temp.write_bytes(encode(receipt))
    temp.replace(baseline)
    return diff


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_directory',type=Path)
    print(json.dumps(scan(parser.parse_args().private_directory),indent=2))
