"""Regression tests for the map / role contract. Only temporary copies are mutated."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SourceArt/Production/Anomalies"))
import validate_catalogue as validation


class DemoCatalogue(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for source in validation.ROOT.glob("*.json"):
            shutil.copyfile(source, self.folder / source.name)

    def verify(self):
        return validation.validate_catalogue(self.folder, validation.CORE, None, True)

    def change(self, name, mutate):
        path = self.folder / name
        value = validation.read_json(path)
        mutate(value)
        path.write_text(json.dumps(value), encoding="utf-8")

    def test_complete(self):
        self.assertEqual(self.verify(), (6, 0, 0))

    def test_wrong_actor(self):
        self.change("A02.json", lambda d: d["resourceBindings"][0].update(anchor="Shop.Mannequin.A"))
        with self.assertRaisesRegex(ValueError, "acteur incorrect"):
            self.verify()

    def test_wrong_asset(self):
        self.change("A01.json", lambda d: d["resourceBindings"][1].update(assetPath="/Game/Mall8/Demo/Audio/Ticket.Ticket"))
        with self.assertRaisesRegex(ValueError, "ressource incorrecte"):
            self.verify()

    def test_wrong_tag(self):
        self.change("ancrages.json", lambda d: d["anchorStates"]["Pillar.Number"]["binding"].update(actorTag="Other"))
        with self.assertRaisesRegex(ValueError, "tag absent"):
            self.verify()

    def test_unbound(self):
        self.change("A01.json", lambda d: d["resourceBindings"][0].update(state="unbound"))
        with self.assertRaisesRegex(ValueError, "ressource à relier"):
            self.verify()

    def test_unknown_version(self):
        self.change("A01.json", lambda d: d.update(version=2))
        with self.assertRaisesRegex(ValueError, "ID/version"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
