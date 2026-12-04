"""Publish a registered exact pin and automatically stage/apply its consumer handoff.

Run explicitly after the Hub release commit reaches main. Consumer publication
still uses the normal checked PR workflow; no schedule or remote writer is added.
"""
import argparse
import fcntl
import json
from pathlib import Path
import sys
import tempfile

from scripts.build_catalog import build, checked_package
from scripts.publish_route_update import cmd, git, stage_url, unchanged_head, SCOPE
from scripts.traffic_warrants import DATASET, ROOT, read
from danger_zones.warrant_data import sha


def publish(version, pin, consumer, source_repo):
    entry={'dataset':DATASET,'version':version,'sha256':pin}
    ledger=read(ROOT/'releases/release-ledger.json')
    if entry not in ledger['approved'] or any((e['dataset'],e['version'])==(DATASET,version) for e in ledger['withdrawn']):
        raise ValueError('Exact approved, unwithdrawn ledger entry required')
    package=ROOT/'releases/datasets'/DATASET/version
    checked_package(package,entry)
    if read(package/'validation.json')['failures'] or read(package/'independent-validation.json')['failedChecks']:
        raise ValueError('Validation failed')
    consumer=consumer.resolve()
    if not (consumer/'scripts/traffic-warrants-update.mjs').is_file(): raise ValueError('Consumer adopter missing')
    if git(ROOT,'status','--porcelain','--','releases','scripts','pipelines','data-definitions'):
        raise ValueError('Commit and push producer changes before publication')
    unchanged_head(ROOT)
    folder=ROOT/'private/warrant-publication'/pin;folder.mkdir(parents=True,exist_ok=True)
    def save(state):
        pending=folder/'publication.pending';pending.write_text(json.dumps(state,indent=2)+'\n');pending.replace(folder/'publication.json')
    with (folder.parent/'publish.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        state=read(folder/'publication.json') if (folder/'publication.json').exists() else {}
        ledger_pin=sha(ROOT/'releases/release-ledger.json')
        if state and state['ledgerSha256']!=ledger_pin: raise ValueError('Catalog changed: inspect retained publication before restarting')
        state.update(ledgerSha256=ledger_pin,entry=entry);save(state)
        stage=folder/'catalog'
        if not stage.exists():
            with tempfile.TemporaryDirectory(dir=folder) as temp:
                build(source_repo,Path(temp)/'catalog');(Path(temp)/'catalog').rename(stage)
        if not state.get('url'):
            cmd(['vercel','link','--yes','--project','bikewalk-provo-data-hub',SCOPE],stage)
            state['url']=stage_url(stage,'bikewalk-provo-data');save(state)
        verify=[sys.executable,ROOT/'scripts/verify_public_catalog.py',stage/'public']
        cmd([*verify,'--stage',state['url']],stage)
        if not state.get('promoted'):
            unchanged_head(ROOT);cmd(['vercel','promote',state['url'],'--yes',SCOPE],stage);state['promoted']=True;save(state)
        cmd(verify,stage);state['liveVerified']=True;save(state)
        # Import happens only after complete live files, ZIP and headers verify.
        result=json.loads(cmd(['node','scripts/traffic-warrants-update.mjs','stage',version,pin],consumer,output=True))
        state['consumerReview']=result;save(state)
        cmd(['node','scripts/traffic-warrants-update.mjs','apply',result['sha256']],consumer)
        state['consumerApplied']=True;save(state)
        return state


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('version');p.add_argument('sha256');p.add_argument('--consumer',type=Path,required=True)
    p.add_argument('--source-repo',type=Path,default=Path.home()/'Documents/ChatGPT/bikewalk-provo')
    a=p.parse_args();print(json.dumps(publish(a.version,a.sha256,a.consumer,a.source_repo),indent=2))
