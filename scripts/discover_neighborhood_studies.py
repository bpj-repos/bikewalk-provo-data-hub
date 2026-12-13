"""Check Provo district pages. Write only private receipts and changes for owner review."""
import argparse
import json
import re
import subprocess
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
        match = re.match(r'/((?:DocumentCenter/View|AgendaCenter/ViewFile/(?:Archived)?(?:Minutes|Agenda))/[\w-]+)', url.path,re.I)
        if url.hostname not in ('www.provo.gov','provo.gov') or not match:
            return
        path = match[1]
        key = path.split('/')[-1] if path.lower().startswith('documentcenter') else path.replace('/','-')
        title = ' '.join(' '.join(filter(None, self.label)).split())
        if re.search(r'/((?:Archived)?Minutes/|[^/]*minutes)', url.path, re.I):
            title = 'Minutes ' + title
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


def meeting_pages(path):
    result = subprocess.run(['pdftotext', '-layout', str(path), '-'], check=True,
                            capture_output=True, timeout=60)
    return result.stdout.decode('utf8').rstrip('\f').split('\f')


def streets(text):
    """Approximate street tokens for private review only. Never infer a link."""
    text = re.sub(r'\b(\d+)(?:st|nd|rd|th)\s+(north|south|east|west)\b',
                  r'\g<1>00 \2', text.lower())
    numbered = {n+d for n,d in re.findall(r'\b(\d+)\s*([nsew])(?:orth|outh|ast|est)?\b', text)}
    named = re.findall(r'\b([a-z]+)\s+(?:avenue|ave|street|st|drive|dr|road|rd|lane|ln|way|boulevard|blvd)\b', text)
    return numbered | set(named)


def review_minutes(documents, raw, studies, extract=meeting_pages):
    locations = {s['studyId']: streets(s['location']) for s in studies}
    result = {}
    for key,row in documents.items():
        if not re.search(r'minutes|slides|meeting[- ]deck|presentation', ' '.join(row['labels']), re.I):
            continue
        item = result[key] = dict(sha256=row['sha256'], url=row['url'], pages=[], unreadable=[])
        try:
            pages = extract(raw / row['sha256'])
        except (OSError, subprocess.SubprocessError, UnicodeError):
            item['extractionFailed'] = True
            continue
        if not pages:
            item['extractionFailed'] = True
        for i,page in enumerate(pages,1):
            if len(page.strip()) < 20:
                item['unreadable'].append(i)
            tokens = streets(page)
            matches = sorted(k for k,v in locations.items() if v & tokens)
            if matches or RELEVANT.search(page) or re.search(r'installed|work order|completed|approved', page, re.I):
                item['pages'].append(dict(page=i, possibleStudies=matches))
    return result


def scan(folder, download=fetch, studies=()):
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
    minutes = review_minutes(links, raw, studies)
    queue = folder / ('minutes-' + digest(encode(minutes)) + '.json')
    if not queue.exists():
        queue.write_bytes(encode(minutes))
    require(queue.read_bytes() == encode(minutes), 'stored minutes queue mismatch')
    receipt=dict(minutesQueue=queue.name, checkedAt=datetime.now(timezone.utc).isoformat(),documents=links)
    missing = [district for district in DISTRICTS if not any(
        district in links[key]['districts'] and 'minutes' in ' '.join(links[key]['labels']).lower()
        for key in minutes)]
    if missing:
        (folder/('partial-'+digest(encode(receipt))+'.json')).write_bytes(encode(receipt))
        raise ValueError('Missing minutes for '+', '.join(missing)+'; inspect '+str(queue))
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
    parser.add_argument('--studies', type=Path, help='Private studies.json for possible street matches')
    args = parser.parse_args()
    result = scan(args.private_directory, studies=read(args.studies) if args.studies else [])
    receipt = read(args.private_directory/'last-success.json')
    queue = read(args.private_directory/receipt['minutesQueue'])
    print(json.dumps(dict(changes=result, minutesQueue=receipt['minutesQueue'],
                          manualReview=[k for k,v in queue.items() if v.get('extractionFailed') or v['unreadable']]), indent=2))
