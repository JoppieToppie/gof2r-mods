import copy
import json
import os
import tempfile
import unittest
from unittest.mock import patch

import catalog


class PackTests(unittest.TestCase):
    def setUp(self):
        self.cat = {"mods": [{"id": "hulls", "owner": "Author", "version": "1.2"}]}
        self.pack = {
            "owner": "Author", "name": {"en": "Frontier patrol"},
            "description": "A tested patrol configuration", "designGoal": "Small frontier battles",
            "gameVersions": "26.12", "minGameVersion": "26.12.02", "maxGameVersion": "26.12.31",
            "loadOrder": "Hulls first", "tested": "Full campaign and paired co-op tested on 26.12.02",
            "members": [{"id": "hulls", "minVersion": "1.0", "maxVersion": "1.9", "reason": "Patrol hulls"}],
        }

    def test_ordered_pack_keeps_metadata_without_mutation(self):
        original = copy.deepcopy(self.pack)
        result = catalog.parse_pack("patrol", self.pack, self.cat)
        self.assertEqual("patrol", result["id"])
        self.assertEqual(original, self.pack)
        self.assertEqual(original["members"], result["members"])

    def test_invalid_pack_cases_are_rejected(self):
        cases = [
            ("owner", "SomeoneElse"), ("members", []), ("tested", ""), ("designGoal", ""),
            ("gameVersions", {"en": "1.0"}),
            ("minGameVersion", "99.0"), ("members", [self.pack["members"][0]] * 2),
            ("members", [{"id": "unknown", "minVersion": "1.0", "reason": "Missing"}]),
            ("members", [{"id": "hulls", "minVersion": "2.0", "reason": "Too new"}]),
            ("members", [{"id": "hulls", "minVersion": "1.0", "maxVersion": "1.1", "reason": "Too old"}]),
            ("members", [{"id": "hulls", "minVersion": "1.0", "reason": ""}]),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(self.pack)
                data[field] = value
                with self.assertRaises(catalog.ModError):
                    catalog.parse_pack("patrol", data, self.cat)

    def test_owner_cannot_change_someone_elses_pack(self):
        with tempfile.TemporaryDirectory() as root:
            os.mkdir(os.path.join(root, "packs"))
            with open(os.path.join(root, "packs/patrol.json"), "w") as stream:
                json.dump(self.pack, stream)
            with patch.object(catalog, "ROOT", root), patch.object(catalog, "git_show", return_value=json.dumps(self.pack)):
                with self.assertRaises(catalog.ModError):
                    catalog.check_pack_change("packs/patrol.json", "Other", "main", self.cat)
                result = catalog.check_pack_change("packs/patrol.json", "Author", "main", self.cat)
                self.assertEqual("Author", result["owner"])

    def test_ownership_cannot_be_taken_when_removing_pack(self):
        with tempfile.TemporaryDirectory() as root:
            with patch.object(catalog, "ROOT", root), patch.object(catalog, "git_show", return_value=json.dumps(self.pack)):
                with self.assertRaises(catalog.ModError):
                    catalog.check_pack_change("packs/patrol.json", "Other", "main", self.cat)
                self.assertIsNone(catalog.check_pack_change("packs/patrol.json", "Author", "main", self.cat))

    def test_missing_member_hides_pack_without_losing_individual_mods(self):
        with tempfile.TemporaryDirectory() as root:
            with open(os.path.join(root, "patrol.json"), "w") as stream:
                json.dump(self.pack, stream)
            with patch.object(catalog, "PACKS", root):
                packs, errors = catalog.collect_packs({"mods": []})
            self.assertEqual([], packs)
            self.assertEqual(1, len(errors))
            self.assertEqual(1, len(self.cat["mods"]))

    def test_legacy_catalog_without_packs_is_supported(self):
        with tempfile.TemporaryDirectory() as root:
            with patch.object(catalog, "PACKS", root):
                self.assertEqual(([], []), catalog.collect_packs(self.cat))
