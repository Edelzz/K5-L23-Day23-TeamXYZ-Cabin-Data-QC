# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603289
- **Họ và tên:** Nguyễn Tiến Đạt
- **Tên nhóm:** XYZ (Level 2–3)
- **Vai trò:** Thành viên D (TODO-6/7, kiểm toàn bộ cờ OMS mức `cao`, kiểm chéo phần C, soát tệp nộp)

## Phần việc và bằng chứng

1. **Hoàn thiện `todo6_bai2_mat_na(L)` và `todo7_bai4_pose(L)` trong [kiem_cabin.py](../../src/kiem_cabin.py):**
   - **TODO-6 (Bài 2 · mặt nạ dây an toàn):**
     - `thieu_mat_na`: cờ `person` có `belt=fastened` nhưng cùng ghế không có mặt nạ `seatbelt` `part=diagonal`.
     - `mat_na_phu_tay`: rasterize toàn bộ polygon `segmentation` của dây `diagonal` bằng `PIL.ImageDraw.polygon` và `numpy`, kiểm tra cổ tay Visible (`pose 10, 11`, `occluded=0`, `outside=0`) có nằm trong vùng mặt nạ không.
     - `mat_na_trung`: kiểm tra hai mặt nạ `seatbelt` trong cùng ảnh trùng nhau `> 30%` diện tích mặt nạ nhỏ hơn.
   - **TODO-7 (Bài 4 · pose 17 điểm, L = trái ảnh = số lẻ):**
     - `thieu_pose`: `person` không có skeleton nào trong `pose_points.csv`.
     - `pose_occ_out`: điểm có cả `occluded=1` và `outside=1`.
     - `pose_thieu_scope`: dưới `6` điểm Visible (`NGUONG_POSE_VISIBLE`) khi còn mốc đầu (`1–5`) nhưng `scope` khác `UNCERTAIN_SCOPE`.
     - `pose_dao_lr`: kiểm tra thứ tự trái/phải theo ảnh cho vai `x(7) < x(6)` và hông `x(13) < x(12)`, không kiểm cổ tay để giữ hợp lệ ca khoanh tay.
   - **Kết quả kiểm thử:**
     - Trên lô luyện `luyen/CAB-L01`: bắt đủ 100% các lỗi OMS bắt buộc (`that_day_khong_mask`, `mask_phu_tay`, `pose_dao_lr`, `pose_thieu_scope`, `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`), không cờ nhầm ca khoanh tay (`ảnh 11`), bế trẻ (`ảnh 4`), trẻ trong ghế trẻ em (`ảnh 7`). Sau tích hợp đủ A+B+C+D, `CAB-L01` đạt **recall 100,0% (26/26)**, **precision 89,7%**, **40/40** điểm script bắt buộc; toàn bộ **15/15** unit test đạt.

2. **Kiểm chéo phần C và tái tạo [report_CAB-B01.csv](../../ket-qua/report_CAB-B01.csv):**
   - Kiểm chéo `todo4_dms_ear`, `todo5_bai3_cau_truc` và [prompt_ai.md](../../ket-qua/prompt_ai.md) của Thành viên C (`tests/test_todo4_ear.py` đạt 5 ca sai → 5 cờ, 5 ca đúng → 0 cờ).
   - Chạy lại script đủ 7 TODO trên `lo/CAB-B01` tạo **55 cờ** (27 Hồ sơ, 16 DMS, 12 OMS).

3. **Kiểm tay toàn bộ 12/12 cờ OMS mức `cao` trên `CAB-B01` ([issue_list.csv](../../ket-qua/issue_list.csv)):**
   - Mở toàn bộ 12 ảnh bằng `src/xem.py oms`, lưu 12 ảnh cắt bằng chứng trong `ket-qua/issue/` và ghi nhận mã `I-O01` đến `I-O12` (12/12 đều là lỗi thật).

## Điều rút ra

- **Ca cần kiểm tay tiêu biểu (`I-O11` tại ảnh `33` `ann=219` và `I-O12` tại ảnh `38` `ann=246`, quy tắc `thieu_mat_na`):**
  - Cả hai ca đều bị script gắn cờ `thieu_mat_na` do `person` ghi `belt=fastened` mà ghế đó không có mặt nạ `diagonal`. Khi mở ảnh kiểm tra trực tiếp:
    - Ở **ảnh `33` (`ann=219`)**, có vật đen che kín ngực (điểm vai `6, 7` và hông `12, 13` đều `occluded=1`), nên lỗi gốc không phải thiếu mặt nạ mà là **gán đoán `belt=fastened`** — hướng xử lý đúng là sửa `belt=unknown`, không vẽ mặt nạ.
    - Ở **ảnh `38` (`ann=246`)**, người ngồi nghiêng đầu sang `S4` nhưng hông và dây an toàn (`#247/#248`) nằm ở `S3` — hướng xử lý đúng là **sửa `seat` của `#246` từ `S4` về `S3`**.
  - Điều này khẳng định nguyên tắc: mỗi dòng report là một câu hỏi để người kiểm mở ảnh xác nhận nguyên nhân gốc trước khi sửa.
- **Lỗi có thể bỏ lọt khi kiểm mẫu ngoài cờ:**
  - Khi mở kiểm 3 ảnh OMS không bị script gắn cờ (`15`, `24`, `37`), phát hiện ở **ảnh `15`** (`ann=106 child_seat S4` và `ann=107 person child`): trẻ ngồi ngay bên trong ghế trẻ em ở `S4` nhưng lại bị gán nhầm `seat=S5` (lỗi `ghe_tre_lech` thuộc nhóm quy tắc OMS nâng cao chưa có trong bản bắt buộc). Hai ảnh đối chứng còn lại (`24` khoanh tay, `37` ghế trẻ em trống) đều hợp lệ.
