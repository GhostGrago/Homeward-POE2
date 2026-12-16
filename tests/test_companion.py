import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from app import INDEX, MAPS, Companion, Image, area, tk
from builds import CLASSES, extract, match_step, read_pack, validate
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
        ui.close()
        print("EN -> ZH / import / zone / map / class switch: OK")


if __name__ == "__main__":
    if "--ui" in sys.argv:
        smoke()
    else:
        unittest.main()
