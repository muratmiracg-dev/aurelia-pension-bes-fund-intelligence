"""Committed report artifacts must match a fresh build of the current code."""
import re
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from aurelia_pension.pipeline import build

REPO = Path(__file__).resolve().parent.parent

# Floating-point sums can differ in the last binary digit between NumPy builds
# (for example -0.047 vs -0.04699999999999999). Compare numbers at 10 significant
# digits so the check is portable across the CI matrix but still catches stale content.
_FLOAT = re.compile(r"-?\d+\.\d+(?:[eE][-+]?\d+)?")


def normalized(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return _FLOAT.sub(lambda m: format(float(m.group()), ".10g"), text)


# The SQLite file is rebuilt with the same rows but is not byte-identical between
# runs, so it is compared by schema and content in test_sqlite_matches_fresh_build.
TEXT_ARTIFACTS = (
    "Aurelia_Pension_BES_Dashboard.html",
    "dashboard_data.json",
    "data_quality.csv",
    "fund_metrics.csv",
    "manifest.json",
    "portfolio_metrics.csv",
)


class CommittedArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        # The build reads its HTML/JS template and SQL views from the project root.
        for folder in ("web", "sql"):
            shutil.copytree(REPO / folder, cls.root / folder)
        build(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_demo_inputs_match_committed_inputs(self):
        for path in sorted((REPO / "data/demo").glob("*.csv")):
            with self.subTest(path=path.name):
                self.assertEqual(
                    (self.root / "data/demo" / path.name).read_bytes(),
                    path.read_bytes(),
                    f"data/demo/{path.name} is stale; run `python -m aurelia_pension build`",
                )

    def test_text_artifacts_match_fresh_build(self):
        for name in TEXT_ARTIFACTS:
            with self.subTest(artifact=name):
                self.assertEqual(
                    normalized(self.root / "artifacts" / name),
                    normalized(REPO / "artifacts" / name),
                    f"artifacts/{name} is stale; run `python -m aurelia_pension build` "
                    "and commit the regenerated artifacts",
                )

    def test_sqlite_matches_fresh_build(self):
        fresh = _sqlite_snapshot(self.root / "artifacts/aurelia_pension.sqlite")
        committed = _sqlite_snapshot(REPO / "artifacts/aurelia_pension.sqlite")
        self.assertEqual(
            sorted(committed), sorted(fresh),
            "artifacts/aurelia_pension.sqlite has different tables, views or indexes; "
            "run `python -m aurelia_pension build`",
        )
        for name in sorted(fresh):
            with self.subTest(object=name):
                self.assertEqual(
                    committed[name], fresh[name],
                    f"{name} in artifacts/aurelia_pension.sqlite is stale; "
                    "run `python -m aurelia_pension build` and commit the database",
                )


def _cell(value):
    return format(value, ".10g") if isinstance(value, float) else value


def _sqlite_snapshot(path: Path) -> dict:
    """Schema SQL plus every row of every table and view, floats at 10 significant digits."""
    uri = f"file:{path}?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        objects = conn.execute(
            "SELECT type, name, sql FROM sqlite_master "
            "WHERE name NOT LIKE 'sqlite_%' ORDER BY type, name"
        ).fetchall()
        snapshot = {}
        for kind, name, sql in objects:
            rows = None
            if kind in ("table", "view"):
                cursor = conn.execute(f'SELECT * FROM "{name}"')
                columns = [d[0] for d in cursor.description]
                rows = (columns, sorted(
                    (tuple(_cell(v) for v in row) for row in cursor),
                    key=repr,
                ))
            snapshot[f"{kind}:{name}"] = (sql, rows)
    return snapshot


if __name__ == "__main__":
    unittest.main()
