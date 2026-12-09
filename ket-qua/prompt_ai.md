# Quy tắc nhờ trợ lý AI viết — TODO-4: EAR đối chiếu nhãn `eye` (ngưỡng theo từng clip)

Người phụ trách: Lê Minh Thắng (TV C) · Trợ lý AI: Claude · Hàm: `todo4_dms_ear` trong `src/kiem_cabin.py`
Bộ thử: `tests/test_todo4_ear.py`

## 1. Prompt đã dùng (mẫu 4 phần)

> **Dữ liệu vào.** `dms/frames.csv`: cột `clip, frame, eye, …` (eye ∈ open/half/closed/occluded), 30 fps.
> `dms/face_points.csv`: cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`.
> Trong `kiem_cabin.py` đã có `L["frames"][clip]` (list dòng đã sắp theo frame), `diem_dung_duoc(L, clip, frame)`
> trả `{point_id: (x, y)}` của điểm có toạ độ và không Outside, `ear_mat(diem, "mattrai"|"matphai")`, `runs(list_bool)`.
>
> **Quy tắc (chép từ guideline, không đoán).** Bài 3: mattrai 14–21 nằm bên trái ảnh, matphai 22–29; EAR dùng 6/8 điểm
> (khoé 14–18, cặp đứng 15–21 và 17–19; tương tự 22–26, 23–29, 25–27). Mức "mắt mở" của clip = **trung vị EAR ở các
> frame eye=open của chính clip đó, tính riêng từng mắt**. Cờ đoạn **≥ 5 frame liên tiếp** có eye=open mà EAR < **45%**
> mức mở. Không dùng ngưỡng chung 0,2 (người đeo kính có EAR lúc mở ~0,2).
>
> **Kết quả ra.** Gọi `flag("dms", clip, "start-end", "ear_vs_nhan", "tb", "DMS × Bài 3", chi_tiet)` cho mỗi đoạn;
> start/end là số frame, tính cả hai đầu.
>
> **Ràng buộc.** Chỉ thư viện chuẩn (`statistics`, `collections`); không đọc ảnh/video; không sửa hàm khác; dưới 25 dòng.
> Không dán ảnh mặt hay video vào AI — chỉ dán tên cột và vài dòng toạ độ giả.

## 2. Bộ thử (dữ liệu tự tạo, 60 frame mỗi clip, không có người thật)

| Ca | Loại | Mô tả | Kỳ vọng | Kết quả |
|---|---|---|---|---|
| S1 | SAI | EAR 0,05 trong đúng 5 frame (20–24), nhãn open | 1 cờ | 1 cờ `20-24` ✅ |
| S2 | SAI | Nhắm dài 18 frame (10–27), nhãn open | 1 cờ | 1 cờ `10-27` ✅ |
| S3 | SAI | Đeo kính: mở 0,20, nhắm 0,06 trong 8 frame | 1 cờ | 1 cờ `30-37` ✅ |
| S4 | SAI | EAR 0,12 < 45% × 0,30 = 0,135 trong 10 frame | 1 cờ | 1 cờ `40-49` ✅ |
| S5 | SAI | Chỉ mắt phải (matphai) thấp 8 frame | 1 cờ | 1 cờ `5-12` ✅ |
| D1 | ĐÚNG | Đeo kính, EAR mở ổn định 0,20–0,21 cả clip | 0 cờ | 0 cờ ✅ |
| D2 | ĐÚNG | EAR thấp chỉ 4 frame (< 5) | 0 cờ | 0 cờ ✅ |
| D3 | ĐÚNG | Nhắm thật 16 frame và nhãn eye=closed | 0 cờ | 0 cờ ✅ |
| D4 | ĐÚNG | EAR 0,15 = 50% mức mở (trên ngưỡng 45%) | 0 cờ | 0 cờ ✅ |
| D5 | ĐÚNG | EAR thấp nhưng nhãn eye=half | 0 cờ | 0 cờ ✅ |

Lệnh chạy lại:

```sh
python tests/test_todo4_ear.py          # in số cờ từng ca
python -m pytest -q tests/test_todo4_ear.py
```

Kết quả: **5 ca sai → 5 cờ; 5 ca đúng → 0 cờ.**

## 3. Kết quả trên dữ liệu bài

- Lô luyện CAB-L01: bắt đúng `CAB-L01-009` (cab_9004, 142–159, eye ghi open khi mắt nhắm thật).
  Clip đeo kính cab_9002 (`CAB-L01-005`, trung vị EAR mở 0,216) **không** bị cờ.
- Lô chấm CAB-B01: 3 cờ `ear_vs_nhan` — cab_1003 154–171 (mattrai), cab_1004 92–109 (cả hai mắt, báo 2 dòng cùng đoạn).

## 4. Chỗ đã chỉnh so với bản AI viết đầu tiên

- Tách trung vị **theo từng mắt** thay vì gộp hai mắt: một mắt bị che/lóa kính không kéo mức mở của mắt kia.
- Bỏ qua frame có `EAR = None` (thiếu điểm hoặc điểm Outside) thay vì coi là 0, tránh cờ nhầm khi tay che mặt.
- Chỉ tính mức mở khi clip có ≥ 10 frame eye=open có EAR, để trung vị không dựa trên vài frame.
- Đã thử ngưỡng chung 0,2 để đối chứng: 75/248 frame mở của clip đeo kính cab_9002 có EAR < 0,2 và sẽ bị cờ nhầm
  (các clip không kính: 0–18 frame), nên giữ ngưỡng 45% theo clip.

## 5. Giới hạn

- Cờ là câu hỏi: EAR thấp có thể do **nhãn sai** (mắt nhắm thật) hoặc **điểm Bài 3 sai** (lóa kính, điểm mí đặt lệch).
  Phải mở frame bằng `python src/xem.py dms <lô> <clip> <frame>` trước khi quyết định.
- Không bắt chiều ngược lại (eye=closed mà EAR cao) — phần này thuộc đối chiếu sự kiện TODO-3.
