"""Coverage-controlled diagnostic ratios and readiness, separated from validation truth."""
import calendar
import statistics
from collections import defaultdict
from datetime import date


def expected_days(year,month,weekend):
    return sum((date(year,month,d).weekday()>=5)==weekend for d in range(1,calendar.monthrange(year,month)[1]+1))


def strata(rows):
    result=defaultdict(list)
    for r in rows:
        if r['grain'] not in ('daily','daily-bucket') or r['status'] not in ('observed','estimated') or r['value'] is None:continue
        d=date.fromisoformat(r['date'])
        result[(r['site_id'],r['metric'],d.year,d.month,d.weekday()>=5,r['bucket'])].append(r)
    return result


def ratio(group,sid,metric,year,month,baseline,threshold,coverage=None):
    """Standardize to baseline weekday/weekend counts within each native bucket."""
    coverage=threshold['minimumStratumCoverage'] if coverage is None else coverage
    buckets=sorted({key[-1] for key in group if key[:2]==(sid,metric)})
    values=[];reasons=[];base_total=0;current_total=0
    for weekend in (False,True):
        for bucket in buckets:
            base=group.get((sid,metric,baseline,month,weekend,bucket),[])
            now=group.get((sid,metric,year,month,weekend,bucket),[])
            expected_base=expected_days(baseline,month,weekend);expected_now=expected_days(year,month,weekend)
            if len(base)<threshold['minimumBaselineDays'] or len(base)/expected_base<coverage or len(now)/expected_now<coverage:
                reasons.append('insufficient-matched-strata');continue
            mean=statistics.mean(r['value'] for r in base)
            if mean<threshold['minimumBaselineMean']:
                reasons.append('zero-or-small-baseline');continue
            base_total+=mean*expected_base
            current_total+=statistics.mean(r['value'] for r in now)*expected_base
    if not buckets:reasons.append('no-observations')
    if reasons or base_total<max(1,threshold.get('minimumBaselineTotal',1)):return None,';'.join(sorted(set(reasons or ['zero-or-small-baseline'])))
    return round(100*current_total/base_total,6),''


def index_outputs(rows,sites,method):
    group=strata(rows);diagnostics=[];index=[]
    site_info={s['site_id']:s for s in sites}
    configuration_changes={s['site_id'] for s in sites if '-retained-' in s['epoch'] or 'configuration or location changed' in s['notes']}
    identities=sorted({(k[0],k[1],k[2],k[3]) for k in group})
    for sid,metric,year,month in identities:
        if f'{year}-{month:02d}'<method.get('indexStart','0000-01'):continue
        for baseline in method['baselineCandidates']:
            for coverage in (.8,.9,1.0):
                value,reason=ratio(group,sid,metric,year,month,baseline,method['thresholds'],coverage)
                diagnostics.append(dict(site_id=sid,metric=metric,period=f'{year}-{month:02d}',baseline=baseline,
                    coverage_threshold=coverage,value=value,status='diagnostic-only',reason=reason or 'configuration-and-representativeness-unverified'))
    # Readiness is defined before any weights or baseline can be selected from results.
    months=sorted({f'{k[2]}-{k[3]:02d}' for k in group})
    for month in months:
        if month<method.get('indexStart','0000-01'):continue
        for setting in method['componentSettings']+['combined']:
            reasons=[]
            panel=[p for p in method['panel'] if setting=='combined' or p['setting']==setting]
            if method['baselineYear'] is None:reasons.append('baseline-not-approved')
            if not panel:reasons.append('fixed-panel-and-weights-not-approved')
            values=[];weights=[];physical=set()
            for member in panel:
                sid=member['siteId'];s=site_info.get(sid)
                if sid in configuration_changes:reasons.append('configuration-change-needs-review')
                if s is None or not s['inside_provo'] or (not s['continuity_verified'] and not method.get('allowUnverifiedContinuity')):
                    reasons.append('site-membership-or-configuration-unverified');continue
                if s['physical_site'] in physical:reasons.append('duplicate-physical-site-in-panel')
                physical.add(s['physical_site'])
                weight=member['weight']
                if not isinstance(weight,(int,float)) or weight<=0:raise ValueError('Invalid fixed panel weight')
                if method['baselineYear'] is not None:
                    v,why=ratio(group,sid,member['metric'],int(month[:4]),int(month[5:]),method['baselineYear'],method['thresholds'])
                    if why:reasons.append(why)
                    else:values.append(v);weights.append(weight)
            if setting=='combined' and panel and abs(sum(p['weight'] for p in panel)-1)>1e-9:reasons.append('weights-do-not-sum-to-one')
            central=None if reasons or not values else sum(v*w for v,w in zip(values,weights))/sum(weights)
            variants=list(values)
            if central is not None:
                for threshold in (.8,.9,1.0):
                    for member in panel:
                        v,why=ratio(group,member['siteId'],member['metric'],int(month[:4]),int(month[5:]),method['baselineYear'],method['thresholds'],threshold)
                        if v is not None:variants.append(v)
            # With two locations, endpoint weights already bound every convex weight alternative.
            pm=max(abs(v-central) for v in variants) if central is not None and len(physical)>1 else None
            index.append(dict(period=month,component=setting,value=round(central,6) if central is not None else None,
                plus_minus=round(pm,6) if pm is not None else None,
                lower=round(central-pm,6) if pm is not None else None,upper=round(central+pm,6) if pm is not None else None,
                status='withheld' if central is None else 'experimental-monitored-sites',baseline=method['baselineYear'],
                reasons=';'.join(sorted(set(reasons))),uncertainty_kind='panel-and-coverage-sensitivity-not-confidence',
                limitations='configuration-history-unverified;nonrepresentative-panel;no-independent-calibration',method_version=method['methodVersion']))
    return index,diagnostics


def validation(rows,period_rows,sites,method):
    annual=defaultdict(list);mag=[];crosschecks=[];query_checks=[]
    for r in rows:
        if r['source']=='counter-observations':annual[(r['physical_site'],r['site_id'],r['date'][:4])].append(r)
        if r['source']=='mag-counter-sites' and 'dependent-provider-summary' in r['flags']:mag.append(r)
    for r in mag:
        pid=method['magMatches'][r['site_id'].split(':')[1]];matched=annual.get((r['physical_site'],'udot-counter:'+pid,r['date']),[])
        value=sum(v['value'] for v in matched if v['value'] is not None)
        crosschecks.append(dict(test='dependent-annual-provider-comparison',site_id=r['site_id'],period=r['date'],
            reference_value=r['value'],comparison_value=value if matched else None,
            difference=value-r['value'] if matched and r['value'] is not None else None,
            status='compared-not-independent' if matched and r['value'] is not None else 'unavailable',
            reason='Native UDOT bucket sum includes disputed values for transparent comparison; MAG method/completeness unknown.'))
    primary={(r['site_id'],r['date']):r for r in rows if r['metric']=='pedat-estimated-crossings' and r['grain']=='daily'}
    for r in rows:
        if r['grain']=='daily-query-variant':
            p=primary.get((r['site_id'],r['date']))
            query_checks.append(dict(test='dependent-pedat-query-window-comparison',site_id=r['site_id'],period=r['date'],
                reference_value=p['value'] if p else None,comparison_value=r['value'],difference=r['value']-p['value'] if p else None,
                status='query-dependent-estimate' if p and abs(p['value']-r['value'])>1e-8 else 'agreement',
                reason='Primary is the longest retained request in this receipt; query variants are never summed.'))
    return crosschecks+query_checks+[dict(test='independent-manual-validation',site_id='',period='',reference_value=None,comparison_value=None,difference=None,
        status='not-established',reason='Pinned manual session dates/modes/windows must match native sensor windows; AM/PM bucket boundaries and phase crossing lines are not verified.')]


def coverage_audit(rows):
    groups=defaultdict(list)
    for r in rows:groups[(r['source'],r['site_id'],r['metric'],r['grain'])].append(r)
    out=[]
    for (source,sid,metric,grain),group in sorted(groups.items()):
        dates=sorted(set(r['date'] for r in group));missing=None
        if grain in ('daily','daily-bucket'):
            missing=(date.fromisoformat(dates[-1])-date.fromisoformat(dates[0])).days+1-len(dates)
        out.append(dict(source=source,site_id=sid,metric=metric,grain=grain,first=dates[0],through=dates[-1],
            rows=len(group),distinct_dates=len(dates),intervening_missing_days=missing,
            observed_zeros=sum(r['value']==0 for r in group),excluded=sum(r['status']=='excluded' for r in group),
            unavailable=sum(r['value'] is None for r in group)))
    return out
