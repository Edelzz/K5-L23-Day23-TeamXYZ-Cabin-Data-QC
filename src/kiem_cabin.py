"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    muc_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for dong in L["manifest"]:
        if dong["source"] != "real":
            continue
        ten_file = dong["file"]
        ma_phieu = dong["consent_id"].strip()
        phieu = L["phieu"].get(ma_phieu)
        if not ma_phieu:
            flag("hoso", ten_file, "consent_id", "thieu_phieu", "cao", "Ô 2", "Thiếu mã phiếu")
            continue
        if phieu is None:
            flag("hoso", ten_file, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"Không tìm thấy phiếu {ma_phieu}")
            continue
        if phieu["person_id"] != dong["person_id"]:
            flag("hoso", ten_file, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"Phiếu {ma_phieu} thuộc {phieu['person_id']}, cần {dong['person_id']}")

        ly_do = [f"chưa tick {muc}" for muc in muc_tick if phieu[muc] != "1"]
        if phieu["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append("người tick không phải người tham gia")
        if phieu["trang_thai"] != "hieu_luc":
            ly_do.append(f"trạng thái {phieu['trang_thai']}")
        if ly_do:
            flag("hoso", ten_file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"Phiếu {ma_phieu}: {', '.join(ly_do)}")

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_theo_nguoi = defaultdict(set)
    so_clip_theo_o = Counter()
    for dong in L["manifest"]:
        ten_file, ma_nguoi = dong["file"], dong["person_id"]
        split = L["chia_tap"].get(ten_file)
        if dong["source"] in {"synth", "synthetic"} and split == "test":
            flag("hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 3",
                 "Dữ liệu synthetic xuất hiện trong test")
        if ma_nguoi and split in {"train", "test"}:
            tap_theo_nguoi[ma_nguoi].add(split)
        nguoi = L["nguoi"].get(ma_nguoi)
        if dong["source"] == "real" and nguoi is not None:
            so_clip_theo_o[nguoi["phu_kien"], dong["light"]] += 1

    for ma_nguoi, cac_tap in tap_theo_nguoi.items():
        if cac_tap == {"train", "test"}:
            flag("hoso", ma_nguoi, "split", "ro_ri_nguoi", "cao", "Ô 1",
                 "Người xuất hiện ở cả train và test")

    muc_tieu = L["muc_tieu"]
    nguong = muc_tieu["muc_tieu_moi_o"]
    for phu_kien in muc_tieu["hang"]:
        for light in muc_tieu["cot"]:
            so_clip = so_clip_theo_o[phu_kien, light]
            if so_clip < nguong:
                flag("hoso", "ma_tran", f"{phu_kien}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{so_clip} clip thật, mục tiêu {nguong}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    anh_xa = {
        "eyes_closed": ("eye", "closed"),
        "yawn": ("mouth", "yawn"),
        "phone": ("gaze", "phone"),
    }
    tat_ca_clip = sorted(set(L["frames"]) | set(L["events"]))
    for clip in tat_ca_clip:
        frs = L["frames"].get(clip, [])
        evs = L["events"].get(clip, [])
        frame_map = {int(r["frame"]): r for r in frs}

        # 1. Nhãn từng frame ngoài GIA_TRI
        for cot, hop_le in GIA_TRI.items():
            tap = set(hop_le)
            sai_frames = [int(r["frame"]) for r in frs if r.get(cot, "") not in tap]
            for s, t in gop_frame(sai_frames):
                gia_tri_sai = sorted({
                    frame_map[f].get(cot, "")
                    for f in range(s, t + 1)
                    if f in frame_map and frame_map[f].get(cot, "") not in tap
                })
                mo_ta = ", ".join(repr(v) for v in gia_tri_sai[:3])
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot} ngoài GIA_TRI: {mo_ta}")

        # 2. Sự kiện cùng loại chồng lấn & kiểm tra tên sự kiện ngoài SU_KIEN
        theo_loai = defaultdict(list)
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in SU_KIEN:
                lo, hi = min(s, t), max(s, t)
                flag("dms", clip, f"{lo}-{hi}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {e['row']}: sự kiện {ten!r} ngoài SU_KIEN")
                continue
            if t < s:
                continue
            theo_loai[ten].append((s, t, e["row"]))

        for ten, ds in theo_loai.items():
            ds.sort(key=lambda x: (x[0], x[1]))
            prev_s, prev_t, prev_row = ds[0]
            for s, t, row in ds[1:]:
                if s <= prev_t:
                    ov_end = min(prev_t, t)
                    flag("dms", clip, f"{s}-{ov_end}", "chong_lan", "cao", "DMS",
                         f"{ten} chồng lấn: dòng {prev_row} ({prev_s}-{prev_t}) và dòng {row} ({s}-{t})")
                if t > prev_t:
                    prev_s, prev_t, prev_row = s, t, row

        # 3. Chiều a: events -> frames
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or ten not in anh_xa or t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue
            frs_ev = [frame_map[f] for f in range(s, t + 1) if f in frame_map]
            if not frs_ev:
                continue
            if ten == "eyes_closed":
                mo = [int(r["frame"]) for r in frs_ev if r.get("eye") == "open"]
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed ({s}-{t}) có {len(mo)}/{len(frs_ev)} frame eye=open ({mo[0]}-{mo[-1]})")
            else:
                cot, gt = anh_xa[ten]
                khop = sum(1 for r in frs_ev if r.get(cot) == gt)
                if khop * 2 < len(frs_ev):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} ({s}-{t}) chỉ có {khop}/{len(frs_ev)} frame {cot}={gt} (< 50%)")

        # 4. Chiều b: frames -> events
        if not frs:
            continue
        ev_theo_loai_chuan = defaultdict(list)
        for e in evs:
            if e["event"] in anh_xa:
                s, t = int(e["start"]), int(e["end"])
                ev_theo_loai_chuan[e["event"]].append((min(s, t), max(s, t)))

        for ten, (cot, gt) in anh_xa.items():
            nguong = SO_FRAME_TOI_THIEU[ten]
            for i_s, i_e in runs([r.get(cot) == gt for r in frs]):
                so_frame = i_e - i_s + 1
                if so_frame < nguong:
                    continue
                rs = int(frs[i_s]["frame"])
                re_ = int(frs[i_e]["frame"])
                duoc_phu = any(
                    max(0, min(re_, et) - max(rs, es) + 1) * 2 >= so_frame
                    for es, et in ev_theo_loai_chuan[ten]
                )
                if not duoc_phu:
                    flag("dms", clip, f"{rs}-{re_}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {so_frame} frame ({rs}-{re_}) thiếu sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS x Bai 3). EAR doi chieu nhan eye, nguong theo tung clip va tung mat."""
    for clip, rows in L["frames"].items():
        ear = {}                                   # frame -> {mat: EAR}
        for r in rows:
            f = int(r["frame"])
            d = diem_dung_duoc(L, clip, f)
            ear[f] = {m: ear_mat(d, m) for m in ("mattrai", "matphai")}
        for mat in ("mattrai", "matphai"):
            mo = [ear[int(r["frame"])][mat] for r in rows
                  if r["eye"] == "open" and ear[int(r["frame"])][mat] is not None]
            if len(mo) < 10:
                continue
            muc_mo = statistics.median(mo)
            thap = [r["eye"] == "open" and ear[int(r["frame"])][mat] is not None
                    and ear[int(r["frame"])][mat] < 0.45 * muc_mo for r in rows]
            for s, t in runs(thap):
                if t - s + 1 >= 5:
                    fs, ft = int(rows[s]["frame"]), int(rows[t]["frame"])
                    flag("dms", clip, f"{fs}-{ft}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                         f"{mat}: eye=open nhung EAR < 45% muc mo {muc_mo:.3f} ({t-s+1} frame)")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bai 3, Facial Landmark 50): trung ID, thieu skeleton, occ+out, dao trai/phai theo anh."""
    loi = defaultdict(list)                        # (clip, quy_tac) -> [frame]
    for (clip, f), ds in L["diem"].items():
        dem = Counter((p["group"], p["point_id"]) for p in ds)
        if any(n > 1 for n in dem.values()):
            loi[clip, "trung_point_id"].append(f)
        co_skel = {p["skeleton"] for p in ds}
        if any(sk not in co_skel for sk in SKELETON):
            loi[clip, "thieu_skeleton"].append(f)
        if any(p["occluded"] == "1" and p["outside"] == "1" for p in ds):
            loi[clip, "occ_va_out"].append(f)
        d = diem_dung_duoc(L, clip, f)
        def tb_x(ids):
            xs = [d[i][0] for i in ids if i in d]
            return sum(xs) / len(xs) if xs else None
        dao = False
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            a, b = tb_x(SKELETON[trai]), tb_x(SKELETON[phai])
            if a is not None and b is not None and a >= b:
                dao = True
        if dao:
            loi[clip, "dao_trai_phai"].append(f)
    for (clip, qt), frs in sorted(loi.items()):
        for s, t in gop_frame(frs):
            flag("dms", clip, f"{s}-{t}", qt, "cao", "Bài 3", f"{qt}: frame {s}-{t}")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    img_size = {im["id"]: (int(im["width"]), int(im["height"])) for im in L["coco"]["images"]}
    ten = L["ten_lop"]

    def ve_mask(ann, w, h):
        im = Image.new("1", (w, h), 0)
        dr = ImageDraw.Draw(im)
        for poly in ann.get("segmentation") or []:
            if len(poly) >= 6:
                dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1, outline=1)
        return np.asarray(im, dtype=bool)

    for img_id, anns in L["anh"].items():
        w, h = img_size.get(img_id, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]

        diag_seats = {
            b.get("attributes", {}).get("seat")
            for b in belts
            if b.get("attributes", {}).get("part") == "diagonal" and b.get("attributes", {}).get("seat")
        }
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") == "fastened" and at.get("seat") and at.get("seat") not in diag_seats:
                flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {at['seat']} belt=fastened nhưng thiếu mặt nạ diagonal")

        belt_masks = [(b, ve_mask(b, w, h)) for b in belts]

        for b, mask in belt_masks:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            for p in persons:
                pts = L["pose"].get(p["id"], {})
                hit = []
                for wp in (10, 11):
                    r = pts.get(wp)
                    if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                        continue
                    wx, wy = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= wx < w and 0 <= wy < h and mask[wy, wx]:
                        hit.append(wp)
                if hit:
                    flag("oms", img_id, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ diagonal phủ cổ tay Visible {hit}")

        for i in range(len(belt_masks)):
            bi, mi = belt_masks[i]
            ai = int(mi.sum())
            if ai == 0:
                continue
            for j in range(i + 1, len(belt_masks)):
                bj, mj = belt_masks[j]
                aj = int(mj.sum())
                if aj == 0:
                    continue
                inter = int((mi & mj).sum())
                ratio = inter / min(ai, aj)
                if ratio > 0.30:
                    flag("oms", img_id, f"ann={bi['id']};{bj['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ trùng {ratio:.1%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pts = L["pose"].get(pid, {})
            if not pts:
                flag("oms", img_id, f"ann={pid}", "thieu_pose", "cao", "Bài 4",
                     "person không có pose skeleton")
                continue

            occ_out = [p for p, r in sorted(pts.items()) if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img_id, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm vừa occluded vừa outside: {occ_out}")

            vis = {p for p, r in pts.items()
                   if r["x"] != "" and r["y"] != "" and r["occluded"] == "0" and r["outside"] == "0"}
            scopes = {r.get("scope", "").strip() for r in pts.values() if r.get("scope", "").strip()}
            if len(vis) < NGUONG_POSE_VISIBLE and any(p in vis for p in MOC_DAU) and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img_id, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(vis)}/{NGUONG_POSE_VISIBLE} điểm Visible (còn mốc đầu) nhưng thiếu UNCERTAIN_SCOPE")

            loi_lr = []
            for r_id, l_id, bo_phan in ((6, 7, "vai"), (12, 13, "hông")):
                if (r_id in pts and l_id in pts
                        and pts[r_id]["x"] != "" and pts[l_id]["x"] != ""
                        and pts[r_id]["outside"] == "0" and pts[l_id]["outside"] == "0"):
                    if float(pts[l_id]["x"]) >= float(pts[r_id]["x"]):
                        loi_lr.append(f"{bo_phan}: x({l_id})={pts[l_id]['x']} >= x({r_id})={pts[r_id]['x']}")
            if loi_lr:
                flag("oms", img_id, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4", "; ".join(loi_lr))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
