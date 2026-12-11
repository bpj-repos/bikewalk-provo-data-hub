"""Chronologically separated missing-source validation and fixed-weight contributions."""
import math
import statistics
from collections import defaultdict
from datetime import date,timedelta
from .analysis import ratio,strata,expected_days


def month_number(month):
    return int(month[:4])*12+int(month[5:])-1


def span(month,bounds):
    return bounds[0]<=month<=bounds[1]


def blocks(months,length):
    """Nonoverlapping contiguous blocks; a gap starts a new run."""
    pending=[];result=[]
    for month in sorted(months):
        if pending and month_number(month)!=month_number(pending[-1])+1:pending=[]
        pending.append(month)
        if len(pending)==length:result.append(pending);pending=[]
    return result


def correlation(pairs):
    if len(pairs)<2:return 0
    a=statistics.mean(x for x,y in pairs);b=statistics.mean(y for x,y in pairs)
    numerator=sum((x-a)*(y-b) for x,y in pairs)
    denominator=math.sqrt(sum((x-a)**2 for x,y in pairs)*sum((y-b)**2 for x,y in pairs))
    return numerator/denominator if denominator else 0


def partial_ratio(group,member,month,method):
    # Lower current-month coverage never relaxes the fixed baseline requirement.
    year=method['baselineYear'];sid=member['siteId'];metric=member['metric']
    baseline,why=ratio(group,sid,metric,year,int(month[5:]),year,method['thresholds'])
    if baseline is None:return None
    value,_=ratio(group,sid,metric,int(month[:4]),int(month[5:]),year,method['thresholds'],method['missingSources']['partialMinimumCoverage'])
    return value


def partial_validation(group,series,panel,method):
    config=method['missingSources'];models={};summaries=[];cases=[]
    for member in panel:
        sid=member['siteId'];errors={'calibration':defaultdict(list),'evaluation':defaultdict(list)}
        local_cases=[]
        for month,values in sorted(series.items()):
            split=next((s for s in errors if span(month,config[s])),None)
            if split is None or values.get(sid) is None:continue
            for scenario in ('scattered-third-of-days','trailing-half-month'):
                masked={k:[r for r in v if not (k[0]==sid and f'{k[2]}-{k[3]:02d}'==month and
                    (int(r['date'][-2:])%3==0 if scenario=='scattered-third-of-days' else int(r['date'][-2:])>15))] for k,v in group.items()}
                pred=partial_ratio(masked,member,month,method)
                if pred is None:continue
                error=pred-values[sid];errors[split][month].append(error)
                local_cases.append(dict(site_id=sid,peer='',method='partial-period-stratified-mean',outage_months=0,block_start=month,
                    period=month,outage_position=0,scenario=scenario,truth=values[sid],prediction=pred,error=error,
                    combined_error=member['weight']*error,half_width=None,covered=None,split=split))
        cal=sorted(max(abs(e) for e in es) for es in errors['calibration'].values())
        rank=math.ceil((len(cal)+1)*config['nominalCoverage']);cal_radius=cal[rank-1] if rank<=len(cal) and cal else None
        test=errors['evaluation'];flat=[e*member['weight'] for es in test.values() for e in es]
        coverage=sum(all(abs(e)<=cal_radius+1e-9 for e in es) for es in test.values())/len(test) if test and cal_radius is not None else None
        # This deliberately descriptive envelope includes evaluation errors, so it carries no nominal coverage claim.
        radius=max((abs(e) for split in errors.values() for es in split.values() for e in es),default=None)
        reasons=[]
        if len(cal)<config['minimumCalibrationBlocks']:reasons.append('insufficient-calibration-blocks')
        if len(test)<config['minimumEvaluationBlocks']:reasons.append('insufficient-evaluation-blocks')
        if radius is None or member['weight']*radius>config['maximumCombinedHalfWidth']:reasons.append('interval-too-wide')
        bias=statistics.mean(flat) if flat else None;mae=statistics.mean(abs(e) for e in flat) if flat else None
        warnings=[]
        if coverage is None or coverage<config['nominalCoverage']:warnings.append('nominal-interval-undercoverage')
        if bias is None or abs(bias)>config['maximumCombinedBias']:warnings.append('prediction-bias')
        if mae is None or mae>config['maximumCombinedMAE']:warnings.append('large-prediction-error')
        record=dict(site_id=sid,peer='',method='partial-period-stratified-mean',outage_months=0,calibration_blocks=len(cal),
            evaluation_blocks=len(test),empirical_block_coverage=coverage,nominal_coverage=config['nominalCoverage'],
            combined_bias=bias,combined_mae=mae,site_base_half_width=radius,eligible=not reasons,reasons=';'.join(reasons),
            warnings=';'.join(warnings),interval_kind='historical-error-envelope')
        models[sid]=record;summaries.append(record)
        for c in local_cases:
            c['half_width']=cal_radius;c['covered']=abs(c['error'])<=cal_radius+1e-9 if cal_radius is not None else None
        cases.extend(local_cases)
    return models,summaries,cases


def evaluate(series,panel,config):
    """Baseline values are fixed reference inputs, never held-out target answers."""
    models={};summaries=[];cases=[]
    for member in panel:
        sid=member['siteId'];peers=[p for p in panel if p['siteId']!=sid]
        if len(peers)!=1:continue
        peer=peers[0]['siteId'];weight=member['weight']
        common=sorted(m for m in series if series[m].get(sid) is not None and series[m].get(peer) is not None)
        training=[m for m in common if span(m,config['selectionTrain'])]
        selection=[m for m in common if span(m,config['selectionTest'])]
        pairs=[(series[m][peer],series[m][sid]) for m in training]
        scale=statistics.median(y/x for x,y in pairs if x>0) if any(x>0 for x,y in pairs) else None
        corr=correlation(pairs)
        seasonal_mae=statistics.mean(abs(100-series[m][sid]) for m in selection) if selection else None
        peer_mae=statistics.mean(abs(scale*series[m][peer]-series[m][sid]) for m in selection) if selection and scale is not None else None
        selected='seasonal-baseline'
        if corr>=config['minimumPeerCorrelation'] and peer_mae is not None and peer_mae<seasonal_mae*(1-config['minimumPeerImprovement']):selected='peer-relative-change'
        fitted=[m for m in common if config['selectionTrain'][0]<=m<=config['selectionTest'][1] and series[m][peer]>0]
        scale=statistics.median(series[m][sid]/series[m][peer] for m in fitted) if fitted else None
        model=dict(site_id=sid,peer=peer,method=selected,scale=scale,selection_correlation=corr,
            seasonal_selection_mae=seasonal_mae,peer_selection_mae=peer_mae,training_months=len(training),selection_months=len(selection),horizons={})
        def prediction(month):return 100.0 if selected=='seasonal-baseline' else scale*series[month][peer]
        calibration=[m for m in common if span(m,config['calibration'])]
        evaluation=[m for m in common if span(m,config['evaluation'])]
        previous_radius=0
        for horizon in config['outageMonths']:
            cal_blocks=blocks(calibration,horizon);test_blocks=blocks(evaluation,horizon)
            scores=sorted(max(abs(prediction(m)-series[m][sid])/math.sqrt(i+1) for i,m in enumerate(block)) for block in cal_blocks)
            rank=math.ceil((len(scores)+1)*config['nominalCoverage'])
            radius=scores[rank-1] if scores and rank<=len(scores) else None
            if radius is not None:
                radius=max(radius,previous_radius);previous_radius=radius
            errors=[];covered=[]
            for block in test_blocks:
                covered_block=[]
                for i,month in enumerate(block):
                    pred=prediction(month);truth=series[month][sid];error=pred-truth
                    width=radius*math.sqrt(i+1) if radius is not None else None
                    inside=abs(error)<=width+1e-9 if width is not None else False
                    errors.append(weight*error);covered_block.append(inside)
                    cases.append(dict(site_id=sid,peer=peer,method=selected,outage_months=horizon,block_start=block[0],
                        period=month,outage_position=i+1,scenario='whole-source-month',truth=truth,prediction=pred,
                        error=error,combined_error=weight*error,half_width=width,covered=inside,split='evaluation'))
                covered.append(all(covered_block))
            coverage=sum(covered)/len(covered) if covered else None
            bias=statistics.mean(errors) if errors else None;mae=statistics.mean(abs(e) for e in errors) if errors else None
            reasons=[]
            if min(len(training),len(selection))<config['minimumSelectionMonths']:reasons.append('insufficient-model-selection-history')
            if len(cal_blocks)<config['minimumCalibrationBlocks'] or radius is None:reasons.append('insufficient-calibration-blocks')
            if len(test_blocks)<config['minimumEvaluationBlocks']:reasons.append('insufficient-evaluation-blocks')
            if coverage is None or coverage<config['nominalCoverage']:reasons.append('interval-undercoverage')
            if bias is None or abs(bias)>config['maximumCombinedBias']:reasons.append('systematic-prediction-bias')
            if mae is None or mae>config['maximumCombinedMAE']:reasons.append('prediction-error-too-large')
            if radius is None or weight*radius*math.sqrt(horizon)>config['maximumCombinedHalfWidth']:reasons.append('interval-too-wide')
            record=dict(site_id=sid,peer=peer,method=selected,outage_months=horizon,calibration_blocks=len(cal_blocks),
                evaluation_blocks=len(test_blocks),empirical_block_coverage=coverage,nominal_coverage=config['nominalCoverage'],
                combined_bias=bias,combined_mae=mae,site_base_half_width=radius,eligible=not reasons,reasons=';'.join(reasons))
            summaries.append(record);model['horizons'][str(horizon)]=record
        models[sid]=model
    return models,summaries,cases


def complete_index(index,rows,sites,method):
    config=method['missingSources'];panel=method['panel'];group=strata(rows)
    if len(panel)!=2 or len({p['siteId'] for p in panel})!=2:raise ValueError('Missing-source method requires the two-location fixed panel')
    windows=[config[k] for k in ('selectionTrain','selectionTest','calibration','evaluation')]
    if any(a[0]>a[1] for a in windows) or any(a[1]>=b[0] for a,b in zip(windows,windows[1:])) or windows[-1][1]>=config['deployFrom']:
        raise ValueError('Model selection, calibration, evaluation and deployment must be separate chronological periods')
    if any(int(a[0][:4])<=method['baselineYear']<=int(a[1][:4]) for a in windows):raise ValueError('Baseline year cannot serve as held-out reconstruction evidence')
    site_lookup={s['site_id']:s for s in sites}
    changed={s['site_id'] for s in sites if '-retained-' in s['epoch'] or 'configuration or location changed' in s['notes']}
    periods=sorted({r['period'] for r in index});series={};reasons={}
    for month in periods:
        series[month]={}
        for p in panel:
            sid=p['siteId'];site=site_lookup.get(sid)
            value,reason=ratio(group,sid,p['metric'],int(month[:4]),int(month[5:]),method['baselineYear'],method['thresholds'])
            if sid in changed or not site or not site['inside_provo']:
                value=None;reason='configuration-or-membership-needs-review'
            # An explicit malfunction exclusion cannot become a new healthy observation.
            series[month][sid]=value;reasons[(month,sid)]=reason
    models,validation,cases=evaluate(series,panel,config)
    partial_models,partial_checks,partial_cases=partial_validation(group,series,panel,method)
    for check in validation:check.update(warnings='',interval_kind='calibrated-prediction-envelope')
    validation.extend(partial_checks);cases.extend(partial_cases)
    for sid,model in models.items():model['partial_period']=partial_models[sid]
    # Exercise actual day removal without counting correlated mask variants as extra validation blocks.
    for c in list(cases):
        if c['outage_months']!=1:continue
        for scenario in ('scattered-third-of-days','trailing-half-month'):
            masked={k:[r for r in v if not (k[0]==c['site_id'] and f'{k[2]}-{k[3]:02d}'==c['period'] and
                (int(r['date'][-2:])%3==0 if scenario=='scattered-third-of-days' else int(r['date'][-2:])>15))] for k,v in group.items()}
            p=next(p for p in panel if p['siteId']==c['site_id'])
            value,_=ratio(masked,c['site_id'],p['metric'],int(c['period'][:4]),int(c['period'][5:]),method['baselineYear'],method['thresholds'])
            if value is not None:raise ValueError('Holdout mask did not remove enough data to test missing-source path')
            cases.append(dict(c,scenario=scenario))
    contributions=[];by_month=defaultdict(list);outage={p['siteId']:0 for p in panel};last_month=None
    for month in periods:
        observed_weight=sum(p['weight'] for p in panel if series[month][p['siteId']] is not None)
        missing_weight=sum(p['weight'] for p in panel)-observed_weight
        if last_month and month_number(month)!=month_number(last_month)+1:
            for sid in outage:outage[sid]+=month_number(month)-month_number(last_month)-1
        for p in panel:
            sid=p['siteId'];observed=series[month][sid];estimated=None;radius=None;why=reasons[(month,sid)];name='none'
            warnings='';interval_kind='none'
            outage[sid]=0 if observed is not None else outage[sid]+1
            if observed is None:
                model=models.get(sid);gate=model['horizons'].get(str(outage[sid])) if model else None
                if why!='insufficient-matched-strata':why=why or 'unsupported-missingness'
                elif month<config['deployFrom']:why='before-independent-evaluation-complete'
                else:
                    partial=partial_ratio(group,p,month,method);partial_gate=partial_models[sid]
                    if partial is not None and partial_gate['eligible']:
                        estimated=partial;name='partial-period-stratified-mean';radius=partial_gate['site_base_half_width']
                        why='';warnings=partial_gate['warnings'];interval_kind=partial_gate['interval_kind']
                    elif missing_weight>config['maximumMissingWeight'] or observed_weight<=0:why='too-much-panel-missing'
                    elif not gate or not gate['eligible']:why=gate['reasons'] if gate else 'outage-exceeds-tested-support'
                    elif series[month].get(model['peer']) is None:why='comparison-source-unavailable'
                    else:
                        name=model['method'];estimated=100.0 if name=='seasonal-baseline' else model['scale']*series[month][model['peer']]
                        radius=gate['site_base_half_width']*math.sqrt(outage[sid]);why='';interval_kind='calibrated-prediction-envelope'
            c=dict(period=month,site_id=sid,setting=p['setting'],weight=p['weight'],observed_index=observed,estimated_index=estimated,
                weighted_observed=p['weight']*observed if observed is not None else None,
                weighted_estimated=p['weight']*estimated if estimated is not None else None,
                prediction_half_width=radius,outage_months=outage[sid],estimation_method=name,
                status='observed' if observed is not None else 'estimated' if estimated is not None else 'unavailable',reason=why,
                quality_warnings=warnings,interval_kind=interval_kind)
            buckets={key[-1] for key in group if key[:2]==(sid,p['metric'])}
            c['minimum_native_stratum_coverage']=min((len(group.get((sid,p['metric'],int(month[:4]),int(month[5:]),weekend,bucket),[]))/expected_days(int(month[:4]),int(month[5:]),weekend)
                for weekend in (False,True) for bucket in buckets),default=0)
            contributions.append(c);by_month[month].append(c)
        last_month=month
    for r in index:
        selected=[c for c in by_month[r['period']] if r['component']=='combined' or c['setting']==r['component']]
        total=sum(c['weight'] for c in selected)
        obs=sum(c['weight'] for c in selected if c['status']=='observed')
        est=sum(c['weight'] for c in selected if c['status']=='estimated')
        r.update(sensitivity_plus_minus=r['plus_minus'],prediction_plus_minus=None,prediction_lower=None,prediction_upper=None,
            observed_weight=obs/total if total else 0,estimated_weight=est/total if total else 0,
            missing_sources=';'.join(c['site_id'] for c in selected if c['status']!='observed'),
            estimation_methods=';'.join(sorted({c['estimation_method'] for c in selected if c['status']=='estimated'})),
            quality_warnings=';'.join(sorted({c['quality_warnings'] for c in selected if c['quality_warnings']})),
            prediction_interval_kind=';'.join(sorted({c['interval_kind'] for c in selected if c['interval_kind']!='none'})),
            availability='observed' if r['value'] is not None else 'unavailable')
        if r['value'] is not None:continue
        # Preserve fixed-panel structural gates from the observed-only calculation.
        if set(filter(None,r['reasons'].split(';')))-{'insufficient-matched-strata'}:continue
        if not selected or any(c['status']=='unavailable' for c in selected):
            r['reasons']=';'.join(sorted({c['reason'] for c in selected if c['status']=='unavailable'})) or r['reasons'];continue
        values=[c['observed_index'] if c['status']=='observed' else c['estimated_index'] for c in selected]
        center=sum(c['weight']*v for c,v in zip(selected,values))/total
        prediction=sum(c['weight']*(c['prediction_half_width'] or 0) for c in selected)/total
        sensitivity=max(abs(v-center) for v in values) if len(selected)>1 else 0
        radius=prediction+sensitivity
        r.update(value=round(center,6),plus_minus=round(radius,6),lower=round(max(0,center-radius),6),upper=round(center+radius,6),
            prediction_plus_minus=round(prediction,6),prediction_lower=round(max(0,center-prediction),6),prediction_upper=round(center+prediction,6),
            sensitivity_plus_minus=round(sensitivity,6),status='experimental-monitored-sites',availability='partly-estimated',reasons='',
            uncertainty_kind='missing-source-error-plus-separate-panel-sensitivity')
    return index,contributions,validation,cases,models
