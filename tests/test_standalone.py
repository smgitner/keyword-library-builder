"""Portable behavior tests: no Django, CMS checkout, pytest or network required."""
import copy
import csv
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from keyword_review import source_review
from keyword_review.delivery import delivery_plan, selected_keywords


class StandaloneTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.plan = json.loads((ROOT / 'examples/library/plan.json').read_text())
        self.source = ROOT / 'examples/library/source.csv'

    def run_helper(self, plan=None, source=None, package_root=ROOT):
        config = self.directory / 'plan.json'
        config.write_text(json.dumps(self.plan if plan is None else plan))
        destination = self.directory / ('output-' + str(len(list(self.directory.iterdir()))))
        result = subprocess.run([sys.executable, '-S', str(package_root / 'scripts/prepare_library.py'),
            str(source or self.source), str(config), str(destination)], cwd=self.directory,
            env={'PATH': os.defpath, 'PYTHONNOUSERSITE': '1'}, capture_output=True, text=True)
        return result, destination

    def records(self):
        headings = ['Places', 'Buildings']
        return source_review.source_rows(self.source.read_text(), headings, 1,
            mappings={c['source']: c for c in self.plan['columns']})

    def test_clean_python_outside_checkout_needs_no_dependencies(self):
        result, output = self.run_helper()
        self.assertEqual(result.returncode, 0, result.stderr)
        records = json.loads((output / 'source-review.json').read_text())
        self.assertEqual([r['original'] for r in records], ['Library', 'Bird Library'])
        self.assertFalse((output / 'master-import-proposed.csv').exists())
        self.assertFalse(json.loads((output / 'delivery-plan.json').read_text())['source_approved'])

    def test_approved_library_generates_master_and_parent_setting(self):
        plan = copy.deepcopy(self.plan)
        plan['approved'] = True
        plan['clusters'][0]['approved'] = True
        result, output = self.run_helper(plan)
        self.assertEqual(result.returncode, 0, result.stderr)
        with (output / 'master-import-proposed.csv').open(newline='') as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(records[1]['Parent'], 'Library')
        delivery = json.loads((output / 'delivery-plan.json').read_text())
        self.assertEqual(selected_keywords(delivery, ['Bird Library']), ['Bird Library', 'Library'])
        self.assertEqual(selected_keywords(delivery, ['Library']), ['Library'])
        self.assertEqual(delivery['clusters'][0]['required_keywords'], [])
        self.assertNotIn('Campus Places', selected_keywords(delivery, ['Bird Library']))

    def test_parent_policy_does_not_approve_unknown_relationships(self):
        rows = self.records()
        plan = copy.deepcopy(self.plan)
        plan.update(approved=True, approved_relationships=[])
        delivery = delivery_plan(rows, plan)
        self.assertEqual(selected_keywords(delivery, ['Bird Library']), ['Bird Library'])
        self.assertEqual(len(delivery['pending_parent_rules']), 1)

    def test_parent_policy_can_be_disabled(self):
        plan = copy.deepcopy(self.plan)
        plan.update(approved=True, include_approved_parents=False)
        self.assertEqual(selected_keywords(delivery_plan(self.records(), plan), ['Bird Library']), ['Bird Library'])

    def test_parent_approval_must_match_retained_relationship(self):
        plan = copy.deepcopy(self.plan)
        plan['approved_relationships'] = [{'child': 'Bird Library', 'parent': 'Winter'}]
        result, output = self.run_helper(plan)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(output.exists())

    def test_unapproved_ancestor_never_leaks_into_selection(self):
        rows = source_review.source_rows('Terms\nPlace\nLibrary\nBird Library\n', ['Terms'], 1)
        rows[1]['parent'] = 'Place'
        rows[2]['parent'] = 'Library'
        plan = {'approved': True, 'include_approved_parents': True,
                'approved_relationships': [{'child': 'Bird Library', 'parent': 'Library'}]}
        self.assertEqual(selected_keywords(delivery_plan(rows, plan), ['Bird Library']), ['Bird Library'])
        plan['approved_relationships'].append({'child': 'Library', 'parent': 'Place'})
        self.assertEqual(selected_keywords(delivery_plan(rows, plan), ['Bird Library']), ['Bird Library', 'Library', 'Place'])

    def test_flat_list_keeps_commas_duplicates_and_line_numbers(self):
        source = self.directory / 'flat.txt'
        source.write_text('Design, Research\n\nBird Library\nBird Library\n')
        result, output = self.run_helper({'layout': 'flat', 'encoding': 'utf-8'}, source)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads((output / 'source-review.json').read_text())
        self.assertEqual([r['original'] for r in rows], ['Design, Research', 'Bird Library', 'Bird Library'])
        self.assertEqual([r['source_record'] for r in rows], [1, 3, 4])
        self.assertTrue(all(r['list'] == 'Ungrouped' for r in rows))
        self.assertFalse((output / 'master-import-proposed.csv').exists())

    def test_invalid_approval_is_not_truthy_permission(self):
        plan = copy.deepcopy(self.plan)
        plan['approved'] = 'false'
        result, output = self.run_helper(plan)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(output.exists())

    def test_cycles_and_conflicting_identities_cannot_be_waived(self):
        rows = self.records()
        rows[0].update(keyword='Bird Library', reviewed=True)
        rows[1]['reviewed'] = True
        with self.assertRaises(ValueError):
            source_review.master_csv(rows, approved=True)
        rows = self.records()
        rows[0]['parent'] = 'Bird Library'
        with self.assertRaises(ValueError):
            source_review.master_csv(rows, approved=True)

    def test_long_unicode_labels_block_but_explicit_exclusion_preserves_original(self):
        rows = self.records()
        rows[1].update(keyword='é' * 33, reviewed=True)
        with self.assertRaises(ValueError):
            source_review.master_csv(rows, approved=True)
        rows[1]['decision'] = 'omit'
        result = list(csv.DictReader(io.StringIO(source_review.master_csv(rows, approved=True))))
        self.assertEqual([r['Keyword'] for r in result], ['Library'])
        self.assertEqual(rows[1]['original'], 'Bird Library')

    def test_aliases_survive_deduplication(self):
        rows = source_review.source_rows('Terms\nLibrary\nLibrary\n', ['Terms'], 1)
        rows[0]['aliases'], rows[1]['aliases'] = 'Reading room', 'Study space'
        result = list(csv.DictReader(io.StringIO(source_review.master_csv(rows, approved=True))))
        self.assertEqual(result[0]['Aliases'], 'Reading room | Study space')

    def test_unknown_cluster_list_is_rejected(self):
        plan = copy.deepcopy(self.plan)
        plan['clusters'][0]['lists'] = ['Does not exist']
        result, output = self.run_helper(plan)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(output.exists())

    def test_source_groups_propose_clusters_without_approving_them(self):
        plan = copy.deepcopy(self.plan)
        del plan['clusters']
        result, output = self.run_helper(plan)
        self.assertEqual(result.returncode, 0, result.stderr)
        clusters = json.loads((output / 'delivery-plan.json').read_text())['clusters']
        self.assertEqual(clusters, [{'name': 'Campus Places',
            'lists': ['Locations and Objects', 'Buildings'], 'approved': False, 'required_keywords': []}])

    def test_extracted_zip_runs_without_original_repository(self):
        archive = self.directory / 'skill.zip'
        result = subprocess.run([sys.executable, '-S', str(ROOT / 'scripts/package_skill.py'), str(archive)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        extracted = self.directory / 'extract'
        with zipfile.ZipFile(archive) as bundle:
            self.assertTrue(all('.git/' not in n and '__pycache__' not in n for n in bundle.namelist()))
            bundle.extractall(extracted)
        package_root = extracted / 'keyword-library-builder'
        result, output = self.run_helper(source=package_root / 'examples/library/source.csv', package_root=package_root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((output / 'source-review.json').exists())


if __name__ == '__main__':
    unittest.main()
