import pathlib
import tempfile
import unittest

from check import check_images, same_folder

D = "sha256:" + "a" * 64
P = "ghcr.io/x/ideas-container"


def ui(stage, digest=D):
    return {"ui": f"{P}-{stage}/ui@{digest}"}


class ImagesTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(check_images("test", ui("dev"), P, None), [])
        self.assertEqual(check_images("prod", ui("prod"), P, lambda e, d: e == "uat"), [])

    def test_tag_instead_of_digest(self):
        self.assertTrue(check_images("test", {"ui": f"{P}-dev/ui:latest"}, P, None))

    def test_wrong_stage_team_or_name(self):
        self.assertTrue(check_images("test", ui("prod"), P, None))
        self.assertTrue(check_images("test", ui("dev"), "ghcr.io/x/other-container", None))
        self.assertTrue(check_images("test", {"api": ui("dev")["ui"]}, P, None))

    def test_skipped_environment(self):
        self.assertTrue(check_images("prod", ui("prod"), P, lambda e, d: False))


class ChartTest(unittest.TestCase):
    def test_changed_standard_is_noticed(self):
        with tempfile.TemporaryDirectory() as t:
            a, b = pathlib.Path(t, "a"), pathlib.Path(t, "b")
            for f in (a, b):
                (f / "templates").mkdir(parents=True)
                (f / "templates/x.yaml").write_text("one")
            self.assertTrue(same_folder(a, b))
            (b / "templates/x.yaml").write_text("two")
            self.assertFalse(same_folder(a, b))


if __name__ == "__main__":
    unittest.main()
