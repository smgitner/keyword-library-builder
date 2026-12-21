"""Prepare traceable review artifacts from an explicitly mapped category CSV."""
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

# Resolve bundled modules from this package, never from an application checkout.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from keyword_review import source_review as review
from keyword_review.delivery import delivery_plan


def write_csv(path, fields, records):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows({field: row.get(field, '') for field in fields} for row in records)


def slug(value):
    return re.sub(r'[^a-z0-9]+', '-', value.casefold()).strip('-') or 'list'


def prepare(source, plan, destination):
    if type(plan.get('approved', False)) is not bool:
        raise ValueError('approved must be a JSON boolean, true or false')
    raw = source.read_bytes()
    if plan.get('layout') == 'flat':
        buffer = io.StringIO(newline='')
        writer = csv.writer(buffer, lineterminator='\n')
        writer.writerow(['Keyword'])
        writer.writerows([line] for line in raw.decode(plan.get('encoding', 'utf-8-sig')).splitlines())
        mappings = [dict(source='Keyword', list=plan.get('list', 'Ungrouped'), group=plan.get('group', 'Ungrouped'))]
        header_row = 0
        ledger = review.source_rows(buffer.getvalue(), ['Keyword'], 1, mappings={'Keyword': mappings[0]})
        for row in ledger:
            row['source_record'] -= 1
            row['key'] = f"{row['source_record']}:1"
    else:
        rows = list(csv.reader(io.StringIO(raw.decode(plan.get('encoding', 'utf-8-sig')), newline=''),
                               delimiter=plan.get('delimiter', ','), strict=True))
        header_row = plan['header_row']
        if type(header_row) is not int or not 1 <= header_row <= len(rows):
            raise ValueError('Choose an existing one-based header row')
        headings = [cell.strip() for cell in rows[header_row - 1]]
        mappings = plan['columns']
        if len(set(headings)) != len(headings) or len({c['source'] for c in mappings}) != len(mappings):
            raise ValueError('Headings and source mappings must be unique')
        if set(headings) != {column['source'] for column in mappings}:
            raise ValueError('Explicitly account for every source column')
        ledger = review.source_rows(raw.decode(plan.get('encoding', 'utf-8-sig')), headings, header_row,
                                    plan.get('delimiter', ','), {c['source']: c for c in mappings})
    if not ledger:
        raise ValueError('No keywords found in this source')
    for row in ledger:
        decision = plan.get('decisions', {}).get(row['key'], {})
        if type(decision.get('reviewed', False)) is not bool:
            raise ValueError('reviewed must be a JSON boolean, true or false')
        if decision.get('decision', 'keep') not in {'keep', 'omit'}:
            raise ValueError('decision must be keep or omit')
        for field in ('keyword', 'list', 'parent', 'aliases', 'decision', 'reviewed'):
            if field in decision:
                row[field] = decision[field]
    unresolved = review.assess(ledger)
    master = None
    if plan.get('approved'):
        master = review.master_csv(ledger, approved=True)
    for row in ledger:
        row['hold'] = '; '.join(row['errors'] + ([] if row.get('reviewed') is True else row['warnings']))
    candidate = list(csv.DictReader(io.StringIO(master))) if master else []
    delivery = delivery_plan(ledger, plan)
    destination.mkdir(parents=True, exist_ok=False)
    fields = ['source_record', 'source_column', 'source_heading', 'original', 'keyword',
              'group', 'list', 'parent', 'aliases', 'decision', 'reviewed', 'status', 'hold']
    write_csv(destination / 'source-ledger.csv', fields, ledger)
    write_csv(destination / 'issues.csv', fields, [r for r in ledger if r['needs_review']])
    if master:
        (destination / 'master-import-proposed.csv').write_text(master, encoding='utf-8')
    (destination / 'source-review.json').write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (destination / 'delivery-plan.json').write_text(json.dumps(delivery, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    counts = []
    (destination / 'lists').mkdir()
    for name in dict.fromkeys(c['list'] for c in mappings):
        # Overrides can introduce extra lists; append those below.
        counts.append(name)
    names = list(dict.fromkeys(counts + [r['list'] for r in ledger]))
    for index, name in enumerate(names, 1):
        subset = [r for r in ledger if r['list'] == name]
        write_csv(destination / 'lists' / f'{index:02d}-{slug(name)}.csv', fields, subset)
    (destination / 'units').mkdir()
    units = sorted({r['parent'] for r in ledger if r['parent']})
    for index, parent in enumerate(units, 1):
        write_csv(destination / 'units' / f'{index:02d}-{slug(parent)}.csv', fields,
                  [r for r in ledger if r['parent'] == parent])
    summary = dict(source_file=source.name, source_sha256=hashlib.sha256(raw).hexdigest(),
                   encoding=plan.get('encoding', 'utf-8-sig'), header_record=header_row,
                   source_entries=len(ledger), held_entries=unresolved, master_generated=bool(master),
                   candidate_memberships=len(candidate),
                   candidate_concepts=len({r['Keyword'].casefold() for r in candidate}),
                   review_groups=sorted({r['group'] for r in ledger}),
                   starter_lists=len(names), unit_sheets=len(units), status='manager review required')
    (destination / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    report = ['# Manager review: proposed keyword library', '',
              '**Draft preparation only. No CMS import, approval, publication or Injector delivery occurred.**', '',
              f"Source: `{source.name}`; encoding {plan.get('encoding', 'utf-8-sig')}; heading record {header_row}.",
              f"Accounted for {len(ledger)} nonblank data cells; {summary['held_entries']} held entries.",
              'No master list is generated while source decisions are unresolved or approval is missing.', '',
              'Groups propose photographer clusters. Review recipes and parent settings in delivery-plan.json.', '',
              '| Review group | List | Source entries | Held |', '| --- | --- | ---: | ---: |']
    for name in names:
        subset = [r for r in ledger if r['list'] == name]
        group = next((r['group'] for r in subset), next((c['group'] for c in mappings if c['list'] == name), ''))
        report.append(f"| {group} | {name} | {len(subset)} | {sum(bool(r['hold']) for r in subset)} |")
    report += ['', '## Decisions before import', '']
    report.extend('- ' + item for item in plan.get('review_notes', []))
    report += ['', '## Held source entries', '']
    for record in ledger:
        if record['hold']:
            report.append(f"- Record {record['source_record']}, column {record['source_column']}: "
                          f"{record['keyword']} — {record['hold']}")
    report += ['', '## Files and next steps', '',
               '`source-ledger.csv` preserves every nonblank source data cell, including repeats and notes.',
               '`lists/` and `units/` contain starter sheets including held terms and provenance.',
               '`source-review.json` records issues and explicit manager decisions without creating a master.',
               'Only a plan with all issues resolved and approved=true generates master-import-proposed.csv.', '',
               'After approval: preview with the CMS Keyword vocabulary profile in the intended workspace,',
               'import into its draft and review lists, parents and optional memberships. Then use the existing',
               'whole-vocabulary JSON export or explicitly publish to the managed feed for enrolled Injectors.',
               'The preparation CSV is not an Injector taxonomy export. Test actual Injector loading separately.', '']
    (destination / 'manager-review.md').write_text('\n'.join(report), encoding='utf-8')
    return summary


if __name__ == '__main__':
    source, plan_path, destination = map(Path, sys.argv[1:])
    print(json.dumps(prepare(source, json.loads(plan_path.read_text(encoding='utf-8')), destination), indent=2))
