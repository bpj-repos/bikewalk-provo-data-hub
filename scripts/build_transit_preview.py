"""Build an offline, static research preview from a checksummed UTA CSV receipt."""
import argparse
import calendar
import csv
import hashlib
import html
import json
import math
from collections import defaultdict
from pathlib import Path


MONTHS = list(calendar.month_name)
COLORS = ['#116b65', '#c46636', '#5267a4']
FILES = ['provo-bus-stops-monthly.csv', 'provo-rail-monthly.csv',
         'routes-serving-provo-monthly.csv', 'provo-stop-locations.csv']


def esc(value):
    return html.escape(str(value), quote=True)


def month_key(row):
    return f"{int(row['year_']):04d}-{MONTHS.index(row['month_']):02d}"


def months_between(first, last):
    start = int(first[:4]) * 12 + int(first[5:]) - 1
    end = int(last[:4]) * 12 + int(last[5:]) - 1
    return [f'{i // 12:04d}-{i % 12 + 1:02d}' for i in range(start, end + 1)]


def load_snapshot(source):
    receipt = json.loads((source / 'sources.json').read_text())
    entries = {item['file']: item for item in receipt['files']}
    tables = {}
    for name in FILES:
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != entries[name]['sha256']:
            raise ValueError(f'Checksum mismatch: {name}')
        rows = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
        if len(rows) != entries[name]['rows']:
            raise ValueError(f'Row count mismatch: {name}')
        if name != FILES[3]:
            seen = set()
            for row in rows:
                row['month'] = month_key(row)
                if row['servicetype'] not in ('WKD', 'SAT', 'SUN'):
                    raise ValueError('Unknown service type')
                value = row['avgboardings'].strip()
                row['value'] = float(value) if value else None
                if row['value'] is not None and (not math.isfinite(row['value']) or row['value'] < 0):
                    raise ValueError('Invalid boarding value')
                identity = (row.get('stopabbr', row.get('stopname', row.get('lineabbr'))),
                            row.get('mode'), row['month'], row['servicetype'])
                if identity in seen:
                    raise ValueError(f'Duplicate observation: {identity}')
                seen.add(identity)
        tables[name] = rows
    return receipt, tables


def complete_mean(series, year, day):
    values = [series.get((f'{year}-{m:02d}', day)) for m in range(1, 13)]
    return sum(values) / 12 if all(v is not None for v in values) else None


def fmt(value):
    return '—' if value is None else f'{value:,.0f}'


def svg_line(series, months, label, height=280, year_ticks=True):
    """Missing observations break paths; all chart axes start at zero."""
    width, left, right, top, bottom = 800, 55, 16, 18, 33
    maximum = max([v for _, _, values in series for v in values.values() if v is not None] or [1])
    step = 10 ** math.floor(math.log10(maximum or 1)) / 5
    maximum = max(1, math.ceil(maximum / step) * step)
    x = lambda i: left + i * (width - left - right) / max(1, len(months) - 1)
    y = lambda v: height - bottom - v / maximum * (height - top - bottom)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">',
             f'<title>{esc(label)}</title>']
    for value in [0, maximum / 2, maximum]:
        parts.append(f'<line x1="{left}" y1="{y(value)}" x2="{width-right}" y2="{y(value)}" class="gridline"/><text x="{left-9}" y="{y(value)+4}" text-anchor="end">{fmt(value)}</text>')
    for i, month in enumerate(months):
        if (year_ticks and month.endswith('-01')) or not year_ticks:
            text = month[:4] if year_ticks else calendar.month_abbr[int(month[-2:])]
            minor = ' class="minor-tick"' if year_ticks and int(month[:4]) % 2 else ''
            parts.append(f'<text{minor} x="{x(i)}" y="{height-9}" text-anchor="middle">{text}</text>')
    for name, color, values in series:
        commands, active = [], False
        for i, month in enumerate(months):
            value = values.get(month)
            if value is None:
                active = False
                continue
            commands.append(f'{"L" if active else "M"}{x(i):.2f},{y(value):.2f}')
            active = True
        parts.append(f'<path d="{" ".join(commands)}" fill="none" stroke="{color}" stroke-width="2.6" stroke-linejoin="round"/>')
        valid = [(i, values.get(m)) for i, m in enumerate(months) if values.get(m) is not None]
        for i, value in valid:
            if (i == 0 or values.get(months[i-1]) is None) and (i == len(months)-1 or values.get(months[i+1]) is None):
                parts.append(f'<circle cx="{x(i)}" cy="{y(value)}" r="3.5" fill="{color}"/>')
        if valid:
            i, value = valid[-1]
            parts.append(f'<circle cx="{x(i)}" cy="{y(value)}" r="3.5" fill="{color}"/>')
    return ''.join(parts) + '</svg>'


def section(number, title, description, body, note=''):
    return f'<section id="view-{number}"><div class="section-heading"><span class="number">0{number}</span><div><h2>{title}</h2><p>{description}</p></div></div>{body}<p class="note">{note}</p></section>'


def prepare(tables):
    bus, rail, routes = [tables[name] for name in FILES[:3]]
    stops, names = defaultdict(dict), {}
    for row in sorted(bus, key=lambda r: r['month']):
        code = row['stopabbr']
        names[code] = row['stopname']
        stops[code][(row['month'], row['servicetype'])] = row['value']
    bus_totals, reporting = defaultdict(float), defaultdict(int)
    invalid_months = set()
    for row in bus:
        if row['servicetype'] == 'WKD':
            if row['value'] is None:
                invalid_months.add(row['month'])
            else:
                bus_totals[row['month']] += row['value']
                reporting[row['month']] += 1
    for month in invalid_months:
        bus_totals[month] = None
    rail_totals = {r['month']: r['value'] for r in rail if r['servicetype'] == 'WKD'}
    route_series = defaultdict(dict)
    for row in routes:
        if row['servicetype'] == 'WKD':
            route_series[(row['lineabbr'], row['mode'])][row['month']] = row['value']
    return stops, names, dict(bus_totals), rail_totals, reporting, route_series


def build(source, output):
    receipt, tables = load_snapshot(source)
    stops, names, bus, rail, reporting, routes = prepare(tables)
    all_months = months_between(min(min(bus), min(rail)), max(max(bus), max(rail)))
    full_years = [y for y in range(int(all_months[0][:4]), int(all_months[-1][:4])+1)
                  if all(bus.get(f'{y}-{m:02d}') is not None and rail.get(f'{y}-{m:02d}') is not None
                         for m in range(1, 13))]
    if not full_years:
        raise ValueError('No full common calendar year available')
    year = max(full_years)
    ranking = sorted([(complete_mean(s, year, 'WKD'), code) for code, s in stops.items()
                      if complete_mean(s, year, 'WKD') is not None], reverse=True)
    cards = ''
    for label, color, values in [('Bus stops in Provo', COLORS[0], bus), ('Provo Central · FrontRunner', COLORS[1], rail)]:
        last = max(values)
        cards += f'<article class="chart-card"><div class="card-top"><h3>{label}</h3><span style="color:{color}">{fmt(values[last])}<small>avg. weekday boardings · {last}</small></span></div>{svg_line([(label,color,values)],all_months,label)}<p class="range">{min(values)} to {last} · average weekday boardings</p></article>'
    overview = section(1, 'How much is transit used in Provo?',
        'Monthly boarding activity at local stops, with bus and rail kept separate.', cards,
        f'Independent vertical scales. Bus totals sum reporting stops, not a fixed panel: {min(reporting.values())}–{max(reporting.values())} stops per month. Changes can reflect reporting or service changes. Lines stop where source data stops.')
    route_cards = ''
    for (code, mode), values in sorted(routes.items()):
        short = mode.replace('Fixed Route Bus - ', '')
        title = f'{code}' + (' · UVX' if code == '830X' else '')
        route_cards += f'<article class="route-card"><div class="route-title"><h3>{esc(title)}</h3><span>{esc(short)}</span></div>{svg_line([(title,COLORS[0],values)],all_months,title,175)}<p class="range">{min(values)}–{max(values)} · latest {fmt(values[max(values)])}/weekday</p></article>'
    route_view = section(2, 'Which routes carry riders?',
        'Every route in the Provo-serving extract, shown on the same timeline.',
        '<div class="route-grid">'+route_cards+'</div>',
        'Route-wide averages include travel outside Provo. Each panel has its own zero-based scale. Route and provider mode are kept separate: the two 805 classifications are not summed. Blank periods mean no record, not zero or confirmed discontinued service.')
    bus_months = months_between(min(bus), max(bus))
    # Fixed, absolute buckets allow comparisons between every stop and month.
    thresholds = [0, 10, 50, 200, 500]
    def shade(value):
        if value is None:
            return 'missing'
        if value == 0:
            return 'heat0'
        return 'heat'+str(next((i for i, t in enumerate(thresholds[1:],1) if value <= t),5))
    year_groups = [(y, sum(m.startswith(y) for m in bus_months)) for y in sorted({m[:4] for m in bus_months})]
    heat_header = '<tr class="repeat-header"><th>Stop / UTA code</th>'+''.join(f'<th colspan="{n}">{y}</th>' for y,n in year_groups)+'</tr><tr class="repeat-header"><th></th>'+''.join(f'<th class="month">{calendar.month_abbr[int(m[5:])][0]}</th>' for m in bus_months)+'</tr>'
    heat_rows = ''
    ordered = sorted(stops, key=lambda code: (names[code].lower(), code))
    for index, code in enumerate(ordered):
        if index and index % 20 == 0:
            heat_rows += heat_header
        cells = ''.join(f'<td class="{shade(stops[code].get((m,"WKD")))}"><span class="sr-only">{esc(m)}: {fmt(stops[code].get((m,"WKD")))}</span></td>' for m in bus_months)
        heat_rows += f'<tr><th scope="row">{esc(names[code])}<small>{esc(code)}</small></th>{cells}</tr>'
    legend = '<div class="heat-legend">' + ''.join(f'<span><i class="heat{i}"></i>{text}</span>' for i,text in enumerate(['0','>0–10','>10–50','>50–200','>200–500','>500'])) + '<span><i class="missing"></i>No record</span></div>'
    heat_table = '<div class="heat-scroll" role="region" aria-label="All Provo bus stops by month" tabindex="0"><table class="heatmap"><caption>Average weekday boardings · all '+str(len(stops))+' historical bus stop codes</caption><thead>'+heat_header+'</thead><tbody>'+heat_rows+'</tbody></table></div>'
    heat_view = section(3, 'How has each stop changed?',
        'Read across a row to follow one stop. Read down a month to compare stops. All stops are visible, in alphabetical order.',legend+heat_table,
        'A gray hatched cell means no record: unavailable data and no service cannot be distinguished here. White means a reported zero. Names use the latest historical observation; separate directional stop codes remain separate. No present-day map filter removes old stops.')
    top = ranking[:12]
    bar_max = max([complete_mean(stops[c],year,d) or 0 for _,c in top for d in ['WKD','SAT','SUN']] or [1])
    bars = '<div class="day-header"><span>Bus stop</span><span>Weekday</span><span>Saturday</span><span>Sunday</span></div>'
    for _,code in top:
        bars += f'<div class="day-row"><div>{esc(names[code])}<small>{esc(code)}</small></div>'
        for i,day in enumerate(['WKD','SAT','SUN']):
            value = complete_mean(stops[code],year,day)
            count = sum(stops[code].get((f'{year}-{m:02d}',day)) is not None for m in range(1,13))
            bars += f'<div class="bar-cell"><strong>{fmt(value)}</strong>'+(f'<div class="bar" style="width:{100*value/bar_max:.2f}%;background:{COLORS[i]}"></div>' if value is not None else f'<small>{count}/12 months</small>')+'</div>'
        bars += '</div>'
    weekend_view = section(4, 'Which stops stay busy on weekends?',
        f'The 12 busiest bus stops with all 12 weekday months in {year}. Same scale across every bar.',
        '<div class="day-table">'+bars+'</div>',
        f'{year} is the latest full calendar year shared by bus and rail in this snapshot. Values are equally weighted means of 12 monthly daily averages, not annual totals. A dash withholds a day type missing any month. Selection is by weekday usage, so weekend-heavy stops may fall outside this shortlist; all stops appear above.')
    seasonal = ''
    years = full_years[-3:]
    for label,values in [('Bus stops in Provo',bus),('Provo Central · FrontRunner',rail)]:
        lines = [(str(y),COLORS[i],{f'2000-{m:02d}':values.get(f'{y}-{m:02d}') for m in range(1,13)}) for i,y in enumerate(years)]
        legend2 = '<div class="line-legend">'+''.join(f'<span style="color:{color}">━ {y}</span>' for y,color,_ in lines)+'</div>'
        seasonal += f'<article class="chart-card"><h3>{label}</h3>{legend2}{svg_line(lines,months_between("2000-01","2000-12"),label+" seasonal patterns",year_ticks=False)}</article>'
    season_view = section(5, 'When during the year is transit busiest?',
        'The latest three full common years, aligned from January to December. Every year is visible.',seasonal,
        'Average weekday boardings. Bus reporting membership can change; these are reported patterns, not a fixed-stop demand index. The sharp November 2025 bus dip is present in the retained source and remains unexplained. No school-calendar or fare-policy effect is inferred.')
    source_links = ''.join(f'<li><a href="{esc(s["source"])}">{esc(s["file"])}</a> · {s["rows"]:,} source rows</li>' for s in receipt['files'])
    audit = {'sourceDate':receipt['downloadedLocalDate'],'sources':receipt['files'],
             'busRange':[min(bus),max(bus)],'railRange':[min(rail),max(rail)],
             'stopCount':len(stops),'routePanels':len(routes),'comparisonYear':year,
             'reportingStopRange':[min(reporting.values()),max(reporting.values())],
             'busMonths':len(bus),'railMonths':len(rail),'topStopCodes':[c for _,c in top]}
    methodology = f'<footer id="sources"><h2>What these numbers mean</h2><div class="method-grid"><div><h3>Boardings, not people</h3><p>One boarding is one entry onto a vehicle. Transfers can count more than once. Values are UTA sample-based daily averages, not monthly trip totals or counts of Provo residents.</p></div><div><h3>A retained research snapshot</h3><p>Downloaded {esc(receipt["downloadedLocalDate"])}. UTA currently warns that recent ridership is undergoing validation. These retained values have verified file checksums, not an independent accuracy certification.</p></div><div><h3>Months and day types</h3><p>These sources do not supply hourly stop counts. Missing rows remain missing; a source gap does not establish no service. Seasonal and reporting changes can affect comparisons.</p></div></div><h3>Sources and reproducibility</h3><ul>{source_links}</ul><p><a href="chart-data.json">Chart values</a> · <a href="audit.json">Coverage and source checksums</a> · <a href="https://rideuta.com/Rider-Tools/dashboard-definitions">UTA counting methods</a></p><p>Local research preview · prepared December 10, 2026 · no live data requests, filters or selectors. Refreshing the checked source snapshot and rebuilding updates all five views together.</p></footer>'
    template = Path(__file__).with_name('templates').joinpath('transit-preview.html').read_text()
    page = template.replace('<!--CONTENT-->',overview+route_view+heat_view+weekend_view+season_view+methodology)
    page = page.replace('{{BUS_THROUGH}}',max(bus)).replace('{{RAIL_THROUGH}}',max(rail))
    output.mkdir(parents=True, exist_ok=False)
    (output/'index.html').write_text(page)
    (output/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    chart_data = {'busWeekday':bus,'railWeekday':rail,'reportingStops':dict(reporting),
                  'routes':[{'code':code,'mode':mode,'weekday':values} for (code,mode),values in sorted(routes.items())],
                  'stops':[{'code':code,'name':names[code],'observations':[
                      {'month':month,'dayType':day,'boardings':value}
                      for (month,day),value in sorted(stops[code].items())]} for code in ordered]}
    (output/'chart-data.json').write_text(json.dumps(chart_data, separators=(',',':'))+'\n')
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.snapshot,args.output),indent=2))


if __name__ == '__main__':
    main()
