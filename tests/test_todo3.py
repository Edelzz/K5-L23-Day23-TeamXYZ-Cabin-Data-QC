"""Unit tests cho TODO-3 (DMS: đối chiếu sự kiện và nhãn từng frame)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def make_frames(n, clip="c1", overrides=None):
    rows = []
    for f in range(n):
        row = {
            "clip": clip,
            "frame": str(f),
            "eye": "open",
            "mouth": "closed",
            "head": "front",
            "gaze": "road",
        }
        if overrides and f in overrides:
            row.update(overrides[f])
        rows.append(row)
    return rows


def run_todo3(frames, events, clip="c1"):
    L = {"frames": {clip: frames}, "events": {clip: events}}
    with patch.object(qc, "FLAGS", []):
        qc.todo3_dms_su_kien_vs_frame(L)
        return list(qc.FLAGS)


class Todo3DmsTest(unittest.TestCase):
    def test_eyes_closed_threshold_16_frames(self):
        # 15 frames closed -> chưa đủ ngưỡng (>= 16)
        frs15 = make_frames(30, overrides={f: {"eye": "closed"} for f in range(5, 20)})
        self.assertEqual(run_todo3(frs15, []), [])

        # 16 frames closed (5..20 tính cả hai đầu) -> thiếu sự kiện
        frs16 = make_frames(30, overrides={f: {"eye": "closed"} for f in range(5, 21)})
        flags = run_todo3(frs16, [])
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "frame_thieu_su_kien")
        self.assertEqual(flags[0]["vi_tri"], "5-20")

    def test_yawn_and_phone_threshold_30_frames(self):
        # 29 frames yawn -> chưa đủ ngưỡng (>= 30)
        frs29 = make_frames(40, overrides={f: {"mouth": "yawn"} for f in range(0, 29)})
        self.assertEqual(run_todo3(frs29, []), [])

        # 30 frames yawn (0..29) -> thiếu sự kiện
        frs30 = make_frames(40, overrides={f: {"mouth": "yawn"} for f in range(0, 30)})
        flags = run_todo3(frs30, [])
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "frame_thieu_su_kien")
        self.assertEqual(flags[0]["vi_tri"], "0-29")

        # 29 frames phone -> chưa đủ; 30 frames phone -> cờ
        p29 = make_frames(40, overrides={f: {"gaze": "phone"} for f in range(10, 39)})
        self.assertEqual(run_todo3(p29, []), [])
        p30 = make_frames(40, overrides={f: {"gaze": "phone"} for f in range(10, 40)})
        flags_p = run_todo3(p30, [])
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags_p], [("frame_thieu_su_kien", "10-39")])

    def test_exact_half_coverage_both_directions(self):
        # Chiều a: sự kiện yawn 0..29 (30 frame), đúng 15 frame mouth=yawn -> hợp lệ
        frs_half = make_frames(30, overrides={f: {"mouth": "yawn"} for f in range(0, 15)})
        ev = [{"row": "2", "clip": "c1", "event": "yawn", "start": "0", "end": "29"}]
        self.assertEqual(run_todo3(frs_half, ev), [])

        # Chỉ 14/30 frame mouth=yawn -> cờ su_kien_vs_frame
        frs_less = make_frames(30, overrides={f: {"mouth": "yawn"} for f in range(0, 14)})
        flags = run_todo3(frs_less, ev)
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags], [("su_kien_vs_frame", "0-29")])

        # Chiều b: run phone 0..29 (30 frame), sự kiện phone 15..44 phủ đúng 15/30 frame -> hợp lệ
        frs_run = make_frames(50, overrides={f: {"gaze": "phone"} for f in range(0, 30)})
        ev_half = [{"row": "2", "clip": "c1", "event": "phone", "start": "15", "end": "44"}]
        self.assertEqual(run_todo3(frs_run, ev_half), [])

        # Sự kiện phone 16..45 chỉ phủ 14/30 frame của run -> cờ cả su_kien_vs_frame và frame_thieu_su_kien
        ev_less = [{"row": "2", "clip": "c1", "event": "phone", "start": "16", "end": "45"}]
        flags_less = run_todo3(frs_run, ev_less)
        self.assertEqual({f["quy_tac"] for f in flags_less}, {"su_kien_vs_frame", "frame_thieu_su_kien"})

    def test_eyes_closed_with_open_frame(self):
        frs = make_frames(30, overrides={f: {"eye": "closed"} for f in range(5, 25)})
        frs[12]["eye"] = "open"
        ev = [{"row": "2", "clip": "c1", "event": "eyes_closed", "start": "5", "end": "24"}]
        flags = run_todo3(frs, ev)
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags], [("su_kien_vs_frame", "5-24")])

    def test_invalid_frame_values_and_overlapping_events(self):
        overrides = {f: {"mouth": "yawn"} for f in range(0, 50)}
        overrides[2] = {"mouth": "yawn", "eye": ""}
        overrides[3] = {"mouth": "yawn", "eye": "blink"}
        overrides[10] = {"mouth": "yawn", "gaze": "unknown"}
        frs = make_frames(60, overrides=overrides)
        evs = [
            {"row": "2", "clip": "c1", "event": "yawn", "start": "0", "end": "30"},
            {"row": "3", "clip": "c1", "event": "yawn", "start": "30", "end": "59"},  # chạm đúng frame 30 -> chồng lấn
        ]
        flags = run_todo3(frs, evs)
        rules = {(f["quy_tac"], f["vi_tri"]) for f in flags}
        self.assertIn(("gia_tri_khong_hop_le", "2-3"), rules)
        self.assertIn(("gia_tri_khong_hop_le", "10-10"), rules)
        self.assertIn(("chong_lan", "30-30"), rules)


if __name__ == "__main__":
    unittest.main()
