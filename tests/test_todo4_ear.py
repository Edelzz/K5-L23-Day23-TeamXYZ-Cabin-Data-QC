"""Bo thu cho quy tac nho AI viet (TODO-4: EAR doi chieu nhan eye, nguong theo tung clip).

Chay:  python -m pytest -q tests/test_todo4_ear.py
  hoac python tests/test_todo4_ear.py   (in so co cua tung ca)

Du lieu tu tao, khong doc anh/video, khong co du lieu nguoi that.
- 5 ca SAI co y  -> moi ca phai ra dung 1 co ear_vs_nhan (tong 5)
- 5 ca DUNG      -> phai ra 0 co
"""
import sys
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc

N = 60  # so frame moi clip


def diem_mat(cx, ear, w=40.0, y=200.0):
    """8 diem cua mot mat co EAR = ear (cap dung cao h = ear*w)."""
    h = ear * w
    x0 = cx - w / 2
    p = {0: (x0, y), 4: (x0 + w, y)}                      # khoe
    p[1] = (x0 + w * 0.25, y - h / 2); p[7] = (x0 + w * 0.25, y + h / 2)
    p[2] = (x0 + w * 0.50, y - h / 2); p[6] = (x0 + w * 0.50, y + h / 2)
    p[3] = (x0 + w * 0.75, y - h / 2); p[5] = (x0 + w * 0.75, y + h / 2)
    return p


def tao_clip(clip, ear_trai, ear_phai, nhan):
    """ear_trai/ear_phai/nhan: list do dai N. Tra ve (frames, diem)."""
    frames, diem = [], {}
    for f in range(N):
        frames.append({"clip": clip, "frame": str(f), "eye": nhan[f],
                       "mouth": "closed", "head": "front", "gaze": "road"})
        rows = []
        for sk, base, cx, e in (("mattrai", 14, 300.0, ear_trai[f]),
                                ("matphai", 22, 400.0, ear_phai[f])):
            for k, (x, y) in diem_mat(cx, e).items():
                rows.append({"clip": clip, "frame": str(f), "group": "F1", "skeleton": sk,
                             "point_id": str(base + k), "x": f"{x:.2f}", "y": f"{y:.2f}",
                             "occluded": "0", "outside": "0"})
        diem[(clip, f)] = rows
    return frames, diem


def doan(gia_tri_nen, tu, den, gia_tri):
    v = [gia_tri_nen] * N
    for f in range(tu, den + 1):
        v[f] = gia_tri
    return v


MO = ["open"] * N

# (ten ca, ear_trai, ear_phai, nhan)
CA_SAI = [
    ("S1 nham 5 frame (dung nguong 5)", doan(0.30, 20, 24, 0.05), [0.30] * N, MO),
    ("S2 nham dai 18 frame",            doan(0.30, 10, 27, 0.04), [0.30] * N, MO),
    ("S3 deo kinh: mo 0,20, nham 0,06", doan(0.20, 30, 37, 0.06), [0.20] * N, MO),
    ("S4 EAR 0,12 < 45% x 0,30",        doan(0.30, 40, 49, 0.12), [0.30] * N, MO),
    ("S5 chi mat phai thap",            [0.30] * N, doan(0.31, 5, 12, 0.05), MO),
]
CA_DUNG = [
    ("D1 deo kinh, EAR mo on dinh 0,20", [0.20] * N, [0.21] * N, MO),
    ("D2 nham chi 4 frame (< 5)",        doan(0.30, 20, 23, 0.05), [0.30] * N, MO),
    ("D3 nham that va nhan eye=closed",  doan(0.30, 20, 35, 0.05), doan(0.30, 20, 35, 0.05),
     doan("open", 20, 35, "closed")),
    ("D4 EAR 0,15 = 50% muc mo (tren nguong)", doan(0.30, 20, 35, 0.15), [0.30] * N, MO),
    ("D5 mat ti hi nhung nhan eye=half", doan(0.30, 20, 35, 0.08), [0.30] * N,
     doan("open", 20, 35, "half")),
]


def so_co(ear_trai, ear_phai, nhan, clip="t1"):
    frames, diem = tao_clip(clip, ear_trai, ear_phai, nhan)
    L = {"frames": {clip: frames}, "diem": defaultdict(list, diem)}
    qc.FLAGS.clear()
    qc.todo4_dms_ear(L)
    co = [f for f in qc.FLAGS if f["quy_tac"] == "ear_vs_nhan"]
    qc.FLAGS.clear()
    return co


class TestTodo4Ear(unittest.TestCase):
    def test_5_ca_sai_ra_5_co(self):
        for ten, a, b, n in CA_SAI:
            with self.subTest(ten):
                self.assertEqual(len(so_co(a, b, n)), 1, ten)

    def test_5_ca_dung_ra_0_co(self):
        for ten, a, b, n in CA_DUNG:
            with self.subTest(ten):
                self.assertEqual(len(so_co(a, b, n)), 0, ten)


if __name__ == "__main__":
    tong_sai = tong_dung = 0
    for ten, a, b, n in CA_SAI:
        co = so_co(a, b, n); tong_sai += len(co)
        print(f"SAI  {ten:40s} -> {len(co)} co  {[c['vi_tri'] for c in co]}")
    for ten, a, b, n in CA_DUNG:
        co = so_co(a, b, n); tong_dung += len(co)
        print(f"DUNG {ten:40s} -> {len(co)} co")
    print(f"Tong: 5 ca sai -> {tong_sai} co (can 5); 5 ca dung -> {tong_dung} co (can 0)")
