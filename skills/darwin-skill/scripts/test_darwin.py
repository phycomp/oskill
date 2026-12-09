#!/usr/bin/env python3
"""darwin.py 的自我測試（只用標準庫）。

直接執行：
    python3 scripts/test_darwin.py

或由 darwin.py 呼叫：
    python3 scripts/darwin.py --selftest

覆蓋 00 號分析文件的邊界案例：全平、平局更短、部分檢查項、NaN、
margin 非法、s0-re 路徑、o=0、重複投票、單側缺檔、transcript 變體、
dim8 分母換算。
"""

import argparse
import contextlib
import io
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import darwin  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    # ---- tally 輔助 ----
    def run_tally(self, key, votes, old=None, new=None, tests=None):
        keyp = self.root / "key.json"
        keyp.write_text(json.dumps(key), encoding="utf-8")
        vdir = self.root / "votes"
        vdir.mkdir(exist_ok=True)
        for jname, ballot in votes.items():
            (vdir / f"{jname}.json").write_text(json.dumps(ballot), encoding="utf-8")
        oldp = newp = None
        if old is not None:
            oldp = self.root / "old.md"
            oldp.write_text(old, encoding="utf-8")
        if new is not None:
            newp = self.root / "new.md"
            newp.write_text(new, encoding="utf-8")
        args = argparse.Namespace(
            key=str(keyp),
            votes=str(vdir),
            old_skill=str(oldp) if oldp else None,
            new_skill=str(newp) if newp else None,
            tests=str(tests) if tests else None,
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            darwin.cmd_tally(args)
        return out.getvalue()

    def tally_exit(self, key, votes, **kw):
        with self.assertRaises(SystemExit) as cm:
            self.run_tally(key, votes, **kw)
        return cm.exception.code

    # ---- pair 輔助 ----
    def run_pair(self, a, b, out, key, tests=None, judges=1, seed=0, redact=None):
        args = argparse.Namespace(
            a=str(a),
            b=str(b),
            out=str(out),
            key=str(key),
            judges=judges,
            tests=tests,
            redact=redact or [],
            seed=seed,
        )
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            darwin.cmd_pair(args)
        return buf.getvalue()

    def make_side(self, root, tests):
        root.mkdir(parents=True, exist_ok=True)
        for t, files in tests.items():
            d = root / t
            d.mkdir(parents=True, exist_ok=True)
            for name, text in files.items():
                (d / name).write_text(text, encoding="utf-8")


class TallyVerdicts(Base):
    KEY1 = {"j1": {"t1": {"A": "a", "B": "b"}}}

    def vote(self, prefer, margin="clear", a=None, b=None, test="t1"):
        v = {"test": test, "prefer": prefer, "margin": margin}
        if a is not None:
            v["A_checks_passed"] = a
        if b is not None:
            v["B_checks_passed"] = b
        return [v]

    def test_all_tie_reverts_even_if_shorter(self):
        """A4：全平（win=lose=0）且更短，仍須 revert。"""
        out = self.run_tally(
            self.KEY1, {"j1": self.vote("tie")}, old="x" * 100, new="y" * 50
        )
        self.assertIn("裁决：revert", out)

    def test_split_tie_shorter_keeps(self):
        """A4：win==lose>0 且更短，才套「平局歸短」。"""
        key = {"j1": {"t1": {"A": "b", "B": "a"}, "t2": {"A": "a", "B": "b"}}}
        votes = {
            "j1": [
                {"test": "t1", "prefer": "A", "margin": "clear"},
                {"test": "t2", "prefer": "A", "margin": "clear"},
            ]
        }
        out = self.run_tally(key, votes, old="x" * 100, new="y" * 50)
        self.assertIn("裁决：keep", out)

    def test_one_sided_checks_disables_regression(self):
        """A1：只填 A 側檢查項時，要明確警告倒退偵測停用，而非靜默。"""
        out = self.run_tally(self.KEY1, {"j1": self.vote("A", a=2)})
        self.assertIn("倒退侦测已停用", out)
        self.assertNotIn("检查项通过 a=", out)

    def test_zero_checks_count_is_present(self):
        """A3：0 是合法通過數，不可當成未填。"""
        out = self.run_tally(
            {"j1": {"t1": {"A": "b", "B": "a"}}},
            {"j1": self.vote("A", a=0, b=1)},
        )
        self.assertIn("b=0", out)
        self.assertNotIn("不是成对", out)

    def test_nan_checks_rejected(self):
        """A3：NaN 必須記為 problems 並中止裁決。"""
        code = self.tally_exit(self.KEY1, {"j1": self.vote("A", a=float("nan"), b=1)})
        self.assertEqual(code, 2)

    def test_negative_checks_rejected(self):
        """A3：負數通過數必須被拒。"""
        self.assertEqual(
            self.tally_exit(self.KEY1, {"j1": self.vote("A", a=-1, b=1)}), 2
        )

    def test_bool_checks_rejected(self):
        """A3：bool 不可當成整數通過數。"""
        self.assertEqual(
            self.tally_exit(self.KEY1, {"j1": self.vote("A", a=True, b=1)}), 2
        )

    def test_invalid_margin_rejected(self):
        """A2：margin 只允許 clear / slight。"""
        self.assertEqual(
            self.tally_exit(self.KEY1, {"j1": self.vote("A", margin="maybe")}), 2
        )

    def test_duplicate_votes_rejected(self):
        """重複投票必須中止。"""
        self.assertEqual(
            self.tally_exit(self.KEY1, {"j1": self.vote("A") + self.vote("B")}), 2
        )

    def test_zero_size_old_skill_no_crash(self):
        """A5：舊版 SKILL.md 為 0 位元組時不得 ZeroDivisionError。"""
        # KEY1 的 A 對應 a（舊版）；要驗 keep 必須投 B（新版）。
        out = self.run_tally(self.KEY1, {"j1": self.vote("B")}, old="", new="abc")
        self.assertIn("0 字节", out)
        self.assertIn("裁决：keep", out)

    def test_growth_warning_over_110_percent(self):
        """A6：新版超過舊版 110% 要印明確警告。"""
        out = self.run_tally(
            self.KEY1, {"j1": self.vote("A")}, old="x" * 100, new="y" * 130
        )
        self.assertIn("超过 10%", out)

    def test_dim8_denominator_from_tests_file(self):
        """A7：--tests 要輸出檢查項分母與 dim8 候選值。"""
        tests = self.root / "test-prompts.json"
        tests.write_text(
            json.dumps(
                [{"id": "t1", "split": "dev", "checks": ["c1", "c2", "c3", "c4"]}]
            ),
            encoding="utf-8",
        )
        out = self.run_tally(
            {"j1": {"t1": {"A": "b", "B": "a"}}},
            {"j1": self.vote("A", a=2, b=1)},
            tests=tests,
        )
        self.assertIn("检查项分母：4", out)
        self.assertIn("dim8 候选：5", out)

    def test_single_flip_reminder_is_precise(self):
        """A8：只有單條翻盤真能改變裁決時才提醒（需評委真的有分歧）。"""
        key = {
            "j1": {
                "t1": {"A": "b", "B": "a"},
                "t2": {"A": "b", "B": "a"},
                "t3": {"A": "b", "B": "a"},
                "t4": {"A": "b", "B": "a"},
            },
            "j2": {
                "t1": {"A": "b", "B": "a"},
                "t2": {"A": "b", "B": "a"},
                "t3": {"A": "b", "B": "a"},
                "t4": {"A": "b", "B": "a"},
            },
        }
        votes = {
            "j1": [
                {"test": "t1", "prefer": "A", "margin": "clear"},
                {"test": "t2", "prefer": "A", "margin": "clear"},
                {"test": "t3", "prefer": "A", "margin": "clear"},
                {"test": "t4", "prefer": "B", "margin": "clear"},
            ],
            "j2": [
                {"test": "t1", "prefer": "B", "margin": "clear"},
                {"test": "t2", "prefer": "A", "margin": "clear"},
                {"test": "t3", "prefer": "A", "margin": "clear"},
                {"test": "t4", "prefer": "B", "margin": "clear"},
            ],
        }
        # t1 平（評委分歧）、t2/t3 b 勝、t4 a 勝 → win=2 lose=1，新版更長 → keep。
        # 單獨翻 t1（平→負）會變 2:2 且沒有變短 → revert，所以必須提醒 t1。
        out = self.run_tally(key, votes, old="x" * 100, new="y" * 110)
        self.assertIn("裁决：keep", out)
        self.assertIn("单独翻盘", out)
        self.assertIn("t1", out)


class Scrub(Base):
    def test_s0_re_and_holdout_redacted(self):
        """A9：runs/s0-re、runs/s1-holdout 這類組名要一起抹掉。"""
        d = self.root / "out"
        d.mkdir()
        (d / "answer.md").write_text(
            "see W/runs/s0-re/dev-1 and W/runs/s1-holdout/dev-2", encoding="utf-8"
        )
        darwin.scrub(d, [])
        text = (d / "answer.md").read_text(encoding="utf-8")
        self.assertIn("runs/<组>/dev-1", text)
        self.assertIn("runs/<组>/dev-2", text)
        self.assertNotIn("s0-re", text)
        self.assertNotIn("s1-holdout", text)


class Pair(Base):
    def test_missing_one_side_creates_empty_dir(self):
        """A11：單側缺檔要保留該測試，缺側給空目錄（計為失敗）。"""
        a, b = self.root / "a", self.root / "b"
        self.make_side(a, {"t1": {"answer.md": "A1"}, "t2": {"answer.md": "A2"}})
        self.make_side(b, {"t1": {"answer.md": "B1"}})
        out, key = self.root / "blind", self.root / "keys" / "k.json"
        msg = self.run_pair(a, b, out, key, tests="t1,t2")
        self.assertIn("缺少", msg)
        t2 = out / "j1" / "t2"
        self.assertTrue(t2.is_dir())
        labels = sorted(p.name for p in t2.iterdir() if p.is_dir())
        self.assertEqual(labels, ["A", "B"])
        empty = [n for n in labels if not any((t2 / n).iterdir())]
        self.assertEqual(len(empty), 1)

    def test_requested_unknown_test_exits(self):
        """A11：--tests 拼錯且兩側都不存在時要 exit。"""
        a, b = self.root / "a", self.root / "b"
        self.make_side(a, {"t1": {"answer.md": "A1"}})
        self.make_side(b, {"t1": {"answer.md": "B1"}})
        with self.assertRaises(SystemExit):
            self.run_pair(
                a, b, self.root / "blind", self.root / "k.json", tests="t1,typo"
            )

    def test_out_inside_input_exits(self):
        """A11：--out 不可放在 --a / --b 裡（避免遞迴複製）。"""
        a, b = self.root / "a", self.root / "b"
        self.make_side(a, {"t1": {"answer.md": "A1"}})
        self.make_side(b, {"t1": {"answer.md": "B1"}})
        with self.assertRaises(SystemExit):
            self.run_pair(a, b, a / "blind", self.root / "k.json")

    def test_transcript_variants_ignored(self):
        """A10：Transcript.md / transcript.txt 等變體也要排除。"""
        a, b = self.root / "a", self.root / "b"
        files = {
            "answer.md": "ok",
            "Transcript.md": "secret",
            "transcript.txt": "secret",
            "TRANSCRIPT.MD": "secret",
        }
        self.make_side(a, {"t1": dict(files)})
        self.make_side(b, {"t1": dict(files)})
        out, key = self.root / "blind", self.root / "k.json"
        self.run_pair(a, b, out, key)
        for label in ("A", "B"):
            got = {p.name.lower() for p in (out / "j1" / "t1" / label).iterdir()}
            self.assertNotIn("transcript.md", got)
            self.assertNotIn("transcript.txt", got)
            self.assertIn("answer.md", got)


if __name__ == "__main__":
    unittest.main(verbosity=2)
