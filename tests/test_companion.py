import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from app import INDEX, MAPS, Companion, Image, area, read_log, tk
from builds import CLASSES, extract, match_step, migrate, read_pack, validate
from wegame import fetch_hero, wegame_share_code


class TestApp(unittest.TestCase):
    def test_classes(self):
        for job in CLASSES:
            d = read_pack(ROOT / "examples/monk.json")
            d["class"] = job
            validate(d)
            self.assertEqual(
                [match_step(d, *args) for args in [(1,), (2, "g1_2"), (10,)]], [0, 1, 2]
            )

    def test_roster(self):
        # 1.0 ships ten classes; Templar and Marauder are not playable yet.
        self.assertEqual(len(CLASSES), 11)
        self.assertNotIn("Templar", CLASSES)
        self.assertIn("Custom", CLASSES)

    def test_migrate(self):
        with tempfile.TemporaryDirectory() as d:
            old, new = Path(d) / "GuituCommunity", Path(d) / "HomewardPOE2"
            old.mkdir()
            (old / "prefs.json").write_text("{}")
            migrate(new, old)
            self.assertTrue((new / "prefs.json").exists())
            self.assertFalse(old.exists())
            old.mkdir()
            migrate(new, old)  # never overwrite an existing folder
            self.assertTrue(old.exists())

    def test_reject(self):
        d = read_pack(ROOT / "examples/witch.json")
        for bad in [
            {"source": "file:///example"},
            {"steps": []},
            {"class": "../"},
            {"cmd": "x"},
            {"steps": d["steps"][::-1]},
        ]:
            with self.assertRaises(ValueError):
                validate(d | bad)

    def test_maps(self):
        for obj in INDEX.values():
            for name in obj["layouts"]:
                self.assertEqual(Path(name).name, name)
                with Image.open(MAPS / name) as im:
                    im.verify()

    def test_files(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "Client.txt"
            p.write_text(
                'Generating level 1 area "g1_1"\nGenerating level 2 area "g1_2"'
            )
            self.assertEqual(area(p), "g1_2")
            self.assertIn("g1_1", extract(p))

    def test_cn_log(self):
        # Format of the CN 1.0 client (《流放之路：降临》, 2026-12-12).
        lines = [
            '2026/12/12 16:38:53 1 a [INFO Client 1] : 女人很嚣张（女巫）目前等级： 5',
            '2026/12/12 17:34:20 1 a [DEBUG Client 1] Generating level 15 area "G1_5" with seed 1',
            "2026/12/12 17:34:20 1 a [INFO Client 1] [SCENE] Set Source [(null)]",
            "2026/12/12 17:34:20 1 a [INFO Client 1] [SCENE] Set Source [红谷]",
            '2026/12/12 17:40:00 1 a [INFO Client 1] : 队友（武僧）目前等级： 30',
            '2026/12/12 17:41:00 1 a [INFO Client 1] : 女人很嚣张（女巫）目前等级： 7',
        ]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "Client.txt"
            p.write_text("\n".join(lines), "utf8")
            zone, names, levels = read_log(p)
        self.assertEqual(zone, "g1_5")
        self.assertIn(zone, INDEX)
        self.assertEqual(names, {"g1_5": "红谷"})
        self.assertEqual(levels[0], ("女人很嚣张", 5))
        self.assertEqual(levels[-1], ("女人很嚣张", 7))

    def test_reference(self):
        from shape_match import rank, reference, winner

        files = ["g1_2 1.jpg", "g1_2 2.jpg"]
        self.assertEqual(winner(rank(reference(files[0]), files)), files[0])

    def test_pdf(self):
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "sample.pdf"
            pdf = PdfWriter()
            page = pdf.add_blank_page(300, 300)

            font = DictionaryObject(
                {
                    NameObject(k): NameObject(v)
                    for k, v in {
                        "/Type": "/Font",
                        "/Subtype": "/Type1",
                        "/BaseFont": "/Helvetica",
                    }.items()
                }
            )
            page[NameObject("/Resources")] = DictionaryObject(
                {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
            )
            stream = DecodedStreamObject()
            stream.set_data(b"BT /F1 12 Tf 20 250 Td (Level 10) Tj ET")
            page[NameObject("/Contents")] = pdf._add_object(stream)
            pdf.write(p)
            self.assertIn("Level 10", extract(p))

    def test_share(self):
        url = "https://www.wegame.com.cn/helper/poe2/#/share/" + "x" * 24
        for bad in [
            url.replace(".cn/", ".cn.invalid/"),
            url.replace("https", "http"),
            url + "/other",
        ]:
            with self.assertRaises(ValueError):
                wegame_share_code(bad)

        def fake(op, payload):
            return {
                "GetRoleInfo": {
                    "role": {"name": "Demo", "role_id": "123", "level": 12}
                },
                "GetEquipments": {"equipments": [{"name": "Ring"}]},
                "GetSkills": {"skills": [{"name": "Attack"}]},
            }[op]

        h = fetch_hero(url, fake)
        self.assertEqual(h["skills"], ["Attack"])
        self.assertNotIn("x" * 24, str(h))


def smoke():
    with tempfile.TemporaryDirectory() as d:
        root = tk.Tk()
        ui = Companion(root, Path(d))
        assert not ui.cn
        ui.language()
        with (
            patch(
                "app.filedialog.askopenfilename",
                return_value=ROOT / "examples/monk.json",
            ),
            patch("app.messagebox.askyesno", return_value=True),
        ):
            ui.import_pack()
        ui.level.set("2")
        ui.move("g1_2")
        root.update()
        assert ui.i == 1 and ui.photo.width() > 0
        ui.map(1)
        ui.select("Witch")
        assert not ui.pack
        ui.select("Monk")
        assert ui.i == 1
        ui.learn({"g1_2": "克里费尔"})
        ui.follow([("Me", 3), ("Friend", 40), ("Me", 4)])
        assert ui.lv() == 4 and ui.zname("g1_2") == "克里费尔"
        ui.close()
        print("EN -> ZH / import / zone / map / class switch: OK")


if __name__ == "__main__":
    if "--ui" in sys.argv:
        smoke()
    else:
        unittest.main()
