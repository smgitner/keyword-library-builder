"""Prepare application settings; this module never imports or publishes a library."""
from .source_review import assess, name_key


def delivery_plan(records, plan):
    include_parents = plan.get('include_approved_parents', False)
    if type(include_parents) is not bool:
        raise ValueError('include_approved_parents must be a JSON boolean')
    active = [r for r in records if r.get('decision') != 'omit']
    by_name = {name_key(r['keyword']): r for r in active}
    approvals = plan.get('approved_relationships', [])
    if not isinstance(approvals, list):
        raise ValueError('approved_relationships must be a list')
    approved = set()
    for edge in approvals:
        if not isinstance(edge, dict) or not all(isinstance(edge.get(k), str) for k in ('child', 'parent')):
            raise ValueError('Every approved relationship needs child and parent text')
        child, parent = name_key(edge['child']), name_key(edge['parent'])
        if child not in by_name or parent not in by_name or name_key(by_name[child]['parent']) != parent:
            raise ValueError('An approved relationship must match a retained source parent relationship')
        approved.add((child, parent))
    ready = plan.get('approved') is True and assess(records) == 0
    relationships = []
    for key, row in by_name.items():
        if row['parent']:
            relationships.append({'child': row['keyword'], 'parent': row['parent'],
                                  'approved': (key, name_key(row['parent'])) in approved})
    export_rules, pending_rules = [], []
    if ready:
        for key, row in by_name.items():
            ancestors, seen, current = [], set(), key
            while by_name[current]['parent']:
                parent = name_key(by_name[current]['parent'])
                if current in seen or parent not in by_name:
                    raise ValueError('Invalid parent chain')
                seen.add(current)
                if (current, parent) not in approved:
                    if include_parents:
                        pending_rules.append({'keyword': row['keyword'],
                            'reason': 'The complete ancestor chain needs approval before enabling parent export.'})
                    ancestors = []
                    break
                ancestors.append(by_name[parent]['keyword'])
                current = parent
            export_rules.append({'keyword': row['keyword'], 'parent': row['parent'],
                'export': 'leaf+ancestors' if include_parents and ancestors else 'leaf'})
    lists = {r['list'] for r in records} | {c['list'] for c in plan.get('columns', [])}
    if 'clusters' in plan:
        clusters = plan['clusters']
    else:
        proposals = {}
        for record in [*plan.get('columns', []), *records]:
            group = record.get('group', '')
            if group and group != 'Ungrouped':
                proposals.setdefault(group, [])
                if record['list'] not in proposals[group]:
                    proposals[group].append(record['list'])
        clusters = [{'name': name, 'lists': members, 'approved': False}
                    for name, members in proposals.items()]
    if not isinstance(clusters, list):
        raise ValueError('clusters must be a list')
    checked_clusters, names = [], set()
    for cluster in clusters:
        if not isinstance(cluster, dict) or not isinstance(cluster.get('name'), str) or not cluster['name'].strip():
            raise ValueError('Every cluster needs a name')
        members = cluster.get('lists')
        if not isinstance(members, list) or not members or any(not isinstance(n, str) or n not in lists for n in members):
            raise ValueError('Cluster lists must refer to lists in this review')
        if type(cluster.get('approved', False)) is not bool:
            raise ValueError('Cluster approved must be a JSON boolean')
        if name_key(cluster['name']) in names:
            raise ValueError('Cluster names must be unique')
        names.add(name_key(cluster['name']))
        checked_clusters.append({'name': cluster['name'], 'lists': list(dict.fromkeys(members)),
                                 'approved': cluster.get('approved', False), 'required_keywords': []})
    return {'schema': 'keyword-library-delivery-plan', 'schemaVersion': 1,
            'source_approved': ready, 'include_approved_parents': include_parents,
            'relationships': relationships, 'clusters': checked_clusters,
            'keyword_export_rules': export_rules, 'pending_parent_rules': pending_rules,
            'next_step': 'Review these settings in the CMS. This plan is not an Injector feed.'}


def selected_keywords(delivery, selected):
    """Preview a selection under the prepared rules, without touching photos."""
    if delivery.get('source_approved') is not True:
        raise ValueError('Source approval is required before previewing selection')
    keywords = {name_key(r['keyword']): r for r in delivery['keyword_export_rules']}
    output = {}
    for label in selected:
        key = name_key(label)
        if key not in keywords:
            raise ValueError(f'Unknown selected keyword: {label}')
        row = keywords[key]
        output.setdefault(key, row['keyword'])
        if row['export'] == 'leaf+ancestors':
            seen = {key}
            while row['parent']:
                key = name_key(row['parent'])
                if key in seen or key not in keywords:
                    raise ValueError('Invalid parent chain')
                seen.add(key)
                row = keywords[key]
                output.setdefault(key, row['keyword'])
    return list(output.values())
