"""Source-quality review shared by the library skill and staff import screen.

This module has no database or Django initialization side effects. Source values
are immutable evidence; edits and dispositions are separate review fields.
"""
import csv
import io
import re
from collections import defaultdict

from .validation import label_problems


def name_key(value):
    return ' '.join(value.casefold().split())


def source_rows(source, headings, header_row, delimiter=',', mappings=None):
    mappings = mappings or {heading: {'list': heading, 'group': ''} for heading in headings}
    records = []
    reader = csv.reader(io.StringIO(source, newline=''), delimiter=delimiter, strict=True)
    for number, cells in enumerate(reader, 1):
        if number <= header_row:
            continue
        if any(cell.strip() for cell in cells[len(headings):]):
            raise ValueError(f'Record {number} has data beyond the column headings.')
        for index, heading in enumerate(headings):
            original = cells[index] if index < len(cells) else ''
            label = original.strip()
            if not label:
                continue
            settings = mappings[heading]
            settings = {**settings, **settings.get('overrides', {}).get(label, {})}
            parent = ''
            if settings.get('parent_source'):
                parent_index = headings.index(settings['parent_source'])
                parent = cells[parent_index].strip() if parent_index < len(cells) else ''
            records.append(dict(key=f'{number}:{index + 1}', source_record=number,
                                source_column=index + 1, source_heading=heading, original=original,
                                keyword=label, list=settings['list'], group=settings.get('group', ''),
                                parent=parent, original_parent=parent, aliases='',
                                source_note=settings.get('hold', ''), decision='keep', reviewed=False))
    return records


def _unit_key(label):
    label = re.sub(r'\([^)]*\)', '', name_key(label))
    return re.sub(r'^college of\s+', '', label).strip()


def assess(records, existing=None):
    """Recompute issues after every edit; acknowledgments never override hard errors."""
    active = [r for r in records if r.get('decision', 'keep') != 'omit']
    identities = defaultdict(list)
    for row in active:
        identities[name_key(row['keyword'])].append(row)
    # Similar institution labels remain separate until the manager resolves them.
    unit_rows = [r for r in active if re.search(r'unit|organization', r['source_heading'], re.I)
                 and not re.search(r'student', r['source_heading'], re.I)]
    variants = set()
    distinct = {r['keyword'] for r in unit_rows}
    for label in distinct:
        for other in distinct:
            a, b = _unit_key(label), _unit_key(other)
            if label != other and (a == b or (min(len(a.split()), len(b.split())) >= 3
                                             and (a in b or b in a))):
                variants.update((name_key(label), name_key(other)))
    existing = existing or {}
    for index, row in enumerate(records):
        row['errors'], row['warnings'] = [], []
        row['index'] = index
        if row.get('decision') == 'omit':
            row['status'] = 'Excluded by manager'
            row['needs_review'] = False
            continue
        row['keyword'] = row['keyword'].strip()
        row['list'] = row['list'].strip()
        row['parent'] = row.get('parent', '').strip()
        row['errors'].extend(label_problems(row['keyword']))
        for alias in row.get('aliases', '').split('|'):
            if alias.strip():
                row['errors'].extend(f'Alias: {problem}' for problem in label_problems(alias.strip()))
        if not row['list'] or len(row['list']) > 120:
            row['errors'].append('Enter a list name of 1–120 characters.')
        if row['parent'] and name_key(row['parent']) not in identities:
            row['errors'].append('Parent is missing or excluded. Correct it or leave it blank.')
        related = identities[name_key(row['keyword'])]
        if len({name_key(r.get('parent', '')) for r in related}) > 1:
            row['errors'].append('Matching names have different parent contexts. Qualify the names or give the shared keyword one explicit parent everywhere.')
        if len({(name_key(r['source_heading']), name_key(r['list'])) for r in related}) > 1:
            row['warnings'].append('Same name in different lists: confirm it means the same thing, or qualify each meaning.')
        if name_key(row['keyword']) in variants:
            row['warnings'].append('Possible organization name variant. Choose the approved name or confirm these are distinct.')
        if row.get('source_note'):
            row['warnings'].append(row['source_note'])
        if re.search(r'this field|the style is|needs more|abstract\s*-', row['keyword'], re.I):
            row['warnings'].append('Possible instruction, unfinished label or explanatory note. Edit it or exclude it.')
        if re.search(r'\bacitivites\b', row['keyword'], re.I):
            row['warnings'].append('Possible spelling error: Activities. Review before keeping.')
        if row.get('original_parent') and not row['parent']:
            row['warnings'].append('Source-paired parent removed. Confirm that this term should stand alone.')
        stored = existing.get(name_key(row['keyword']))
        if stored is not None:
            if name_key(stored.get('parent', '')) != name_key(row['parent']):
                row['errors'].append('Existing CMS keyword has a different parent. Review it in Keywords first; this import cannot change that parent.')
            row['warnings'].append('Matches an existing CMS keyword. Confirm the same meaning before reuse.')
        row['warnings'] = list(dict.fromkeys(row['warnings']))
        row['needs_review'] = bool(row['errors'] or (row['warnings'] and row.get('reviewed') is not True))
        row['status'] = ('Needs correction' if row['errors'] else 'Needs a decision' if row['needs_review']
                         else 'Reviewed by manager' if row.get('reviewed') else 'No automatic issue found')
    parent_map = {name_key(r['keyword']): name_key(r['parent']) for r in active if r['parent']}
    for row in active:
        seen, node = set(), name_key(row['keyword'])
        while node in parent_map:
            if node in seen:
                row['errors'].append('Parent relationship contains a cycle.')
                row['needs_review'] = True
                row['status'] = 'Needs correction'
                break
            seen.add(node)
            node = parent_map[node]
    return sum(r['needs_review'] for r in records)


def master_csv(records, approved=False, existing=None):
    if assess(records, existing) or approved is not True:
        raise ValueError('Resolve source issues and approve the review before generating a master list.')
    active = [r for r in records if r.get('decision') != 'omit']
    if not active:
        raise ValueError('Keep at least one keyword before generating a master list.')
    output = io.StringIO(newline='')
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['Keyword', 'Keyword list', 'Parent', 'Aliases'])
    seen = set()
    aliases = defaultdict(dict)
    for row in active:
        for alias in row.get('aliases', '').split('|'):
            if alias.strip():
                aliases[name_key(row['keyword'])].setdefault(name_key(alias), alias.strip())
    for row in active:
        membership = (name_key(row['keyword']), name_key(row['list']))
        if membership in seen:
            continue
        seen.add(membership)
        writer.writerow([row['keyword'], row['list'], row['parent'],
                         ' | '.join(aliases[name_key(row['keyword'])].values())])
    return output.getvalue()
