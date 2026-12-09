# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603292
- **Họ và tên:** Lê Minh Thắng
- **Tên nhóm:** XYZ (Level 2–3)
- **Vai trò:** Thành viên C (TODO-4/5, đối chiếu video và điểm mặt, prompt AI và bộ thử, kiểm chéo phần D)

## Phần việc và bằng chứng

1. **TODO-4 `todo4_dms_ear(L)` trong `src/kiem_cabin.py`** (commit `d9d444a`, PR #1):
   - Mức "mắt mở" = trung vị EAR ở các frame `eye=open` của **chính clip đó, tính riêng từng mắt** (`ear_mat` trên 6/8 điểm).
   - Cờ `ear_vs_nhan` cho đoạn ≥ 5 frame liên tiếp `eye=open` mà EAR < 45% mức mở. Bỏ qua frame thiếu điểm/Outside (EAR = None).
   - Lô luyện: bắt `CAB-L01-009` (cab_9004, 142–159). Clip đeo kính cab_9002 (trung vị EAR mở 0,216) **không** bị cờ;
     nếu dùng ngưỡng chung 0,2 thì 75/248 frame mở của clip này sẽ bị cờ nhầm.

2. **TODO-5 `todo5_bai3_cau_truc(L)`** (cùng commit):
   - `trung_point_id` (Point ID lặp trong group), `thieu_skeleton` (thiếu hẳn 1 trong 7 skeleton), `occ_va_out`,
     `dao_trai_phai` (x trung bình mattrai ≥ matphai hoặc longmaytrai ≥ longmayphai — trái/phải **theo ảnh**).
     Gộp frame liền nhau bằng `gop_frame()`.
   - Lô luyện: bắt đủ `CAB-L01-004` (dao_trai_phai), `-007` (trung_point_id), `-008` (occ_va_out), 0 cờ nhầm mới.
   - Sau khi gộp A + B + C: lô luyện **precision 95,7 %, recall 84,6 % (22/26)**.

3. **Prompt AI và bộ thử** (commit `46f2b38`): `ket-qua/prompt_ai.md` (4 phần) và `tests/test_todo4_ear.py`.
   Kết quả: **5 ca sai → 5 cờ, 5 ca đúng → 0 cờ** (gồm ca đeo kính, đoạn 4 frame, nhãn closed, EAR 50 %, nhãn half).

4. **Đối chiếu video và điểm mặt trên CAB-B01** (commit `d376668`): mở frame bằng `src/xem.py dms`, xác nhận
   5 issue `I-C01`…`I-C05` trong `ket-qua/issue_list.csv`, ảnh cắt ở `ket-qua/issue/`:

   | Issue | Clip · frame | Quy tắc | Kết luận |
   |---|---|---|---|
   | I-C01 | cab_1002 · 30–60 | dao_trai_phai | Lỗi thật: điểm …phai nằm bên trái ảnh → đổi Point ID |
   | I-C02 | cab_1005 · 200–209 | trung_point_id | Lỗi thật: ID 20 lặp, thiếu 21 |
   | I-C03 | cab_1006 · 220–230 | occ_va_out | Lỗi thật: điểm 27 vừa Occluded vừa Outside |
   | I-C04 | cab_1006 · 20–80 | thieu_skeleton | Lỗi thật: thiếu longmayphai dù lông mày nhìn thấy |
   | I-C05 | cab_1003 · 154–171 | ear_vs_nhan | Lỗi điểm Bài 3, **giữ nhãn** eye=open |

## Điều rút ra

**Ca cần kiểm tay: `I-C05` (cab_1003, 154–171, `ear_vs_nhan`).** Người trong clip đeo kính (trung vị EAR mở
mattrai = 0,210). Checker báo 18 frame ghi `eye=open` mà EAR mattrai < 45 % mức mở. Nếu tin cờ, người sửa sẽ đổi nhãn
thành `closed`. Mở frame 150, 160, 175: ở f150 hai mắt nhắm thật (nhãn đã đúng là closed); ở f160 mắt trái ảnh **mở
rõ** (thấy lòng trắng và đồng tử) nhưng 8 điểm mattrai bị dồn thành một đường thẳng gần chỗ lóa kính, còn matphai bám
đúng mí. Vậy lỗi nằm ở **điểm Bài 3**, không phải nhãn: giữ `eye=open`, sửa lại 8 điểm 14–21.
Bài học: cờ EAR là câu hỏi "nhãn sai hay điểm sai", phải mở ảnh trước khi sửa.

**Lỗi có thể bỏ lọt:** TODO-4 chỉ xét chiều `eye=open` mà EAR thấp. Nếu cả nhãn và điểm cùng sai theo một hướng
(mắt nhắm nhưng người gán vừa ghi `open` vừa đặt điểm mí mở), EAR vẫn cao và checker không thấy. TODO-5 cũng chỉ kiểm
cấu trúc: điểm đúng ID, đúng phía nhưng đặt lệch khỏi mí vài pixel sẽ lọt. Cách giảm: kiểm mẫu ngẫu nhiên vài frame mỗi
clip không bị cờ, và làm thêm quy tắc tùy chọn `diem_ngoai_hop` / `nhay_diem`.
