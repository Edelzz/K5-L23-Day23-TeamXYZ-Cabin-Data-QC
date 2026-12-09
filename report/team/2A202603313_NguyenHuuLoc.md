# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603313
- **Họ và tên:** Nguyễn Hữu Lộc
- **Tên nhóm:** XYZ (Level 2–3)
- **Vai trò:** Thành viên B (TODO-3, điều phối cờ DMS, tổng hợp Ô 4, kiểm chéo phần C)

## Phần việc và bằng chứng

1. **Hoàn thiện `todo3_dms_su_kien_vs_frame(L)` trong `src/kiem_cabin.py`:**
   - Đối chiếu hai chiều giữa `dms/events.csv` và `dms/frames.csv` theo đúng bảng mã quy tắc (`docs/ma-quy-tac.md`):
     - Chiều sự kiện → frame (`su_kien_vs_frame`): sự kiện `eyes_closed` không được chứa frame `eye=open`; sự kiện `yawn`/`phone` phải có ít nhất 50% số frame khớp `mouth=yawn`/`gaze=phone` (bỏ qua sự kiện đã lỗi `end < start` hoặc `su_kien_qua_ngan` để tránh cờ nhầm).
     - Chiều frame → sự kiện (`frame_thieu_su_kien`): dùng `runs()` tìm đoạn liên tục `eye=closed` ≥ 16 frame, `mouth=yawn` ≥ 30 frame, `gaze=phone` ≥ 30 frame không có sự kiện cùng loại phủ ≥ 50% (tính cả hai đầu khoảng).
     - Kiểm tra tập giá trị hợp lệ `GIA_TRI` / `SU_KIEN` (`gia_tri_khong_hop_le`, gộp frame liên tiếp bằng `gop_frame()`).
     - Kiểm tra hai sự kiện cùng loại chồng lấn (`chong_lan`, tính cả trường hợp chạm đúng 1 frame đầu cuối).
   - **Kết quả kiểm thử:**
     - Trên lô luyện `luyen/CAB-L01`: bắt đủ 3/3 lỗi bắt buộc thuộc phạm vi TODO-3 (`ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`) với **0 cờ nhầm mới**; sau khi tích hợp với TODO-1/2 của Thành viên A, lô luyện đạt **precision 95.0%**, **recall 73.1% (19/26)**, **33/40** điểm script bắt buộc.
     - Đã kiểm chéo TODO-1/2 của Thành viên A (`todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran`) và TODO-4/5 của Thành viên C (`todo4_dms_ear`, `todo5_bai3_cau_truc`, `tests/test_todo4_ear.py`, `I-C01`..`I-C05`): đúng bảng mã quy tắc, toàn bộ 15/15 unit test đạt, lô luyện `CAB-L01` đạt **precision 95.7%**, **recall 84.6% (22/26)**, 0 cờ không khớp đáp án.
     - Bổ sung bộ unit test `tests/test_todo3.py` (5 test case bao phủ mốc 15/16 frame, 29/30 frame, phủ đúng 50%, nhãn ngoài `GIA_TRI`, chồng lấn sự kiện); toàn bộ 13/13 unit test đạt.

2. **Điều phối kiểm tra cờ DMS trên lô chấm `lo/CAB-B01` (`ket-qua/issue_list.csv`):**
   - Quét ra 9 cờ DMS, đối chiếu số liệu EAR/MAR và nhãn từng frame để xác nhận 7 issue độc lập (`I-D01` đến `I-D07`), tất cả đều là lỗi thật.

3. **Tổng hợp Ô 4 (`report/team/group_report.md`):**
   - Tích hợp hoàn chỉnh số liệu `ket-qua/report_CAB-B01.csv` sau đủ 7 TODO (55 cờ: 27 Hồ sơ, 16 DMS/Bài 3, 12 OMS; `CAB-L01` đạt precision 89,7%, recall 100,0%, 40/40 điểm script bắt buộc), tổng hợp 51 issue đã xác nhận (27 Hồ sơ của A + 7 DMS của B + 5 Bài 3/EAR của C + 12 OMS mức cao của D; precision ước lượng 98,2%) và chốt quyết định lô **Rework**.

## Điều rút ra

- **Ca cần kiểm tay tiêu biểu (`I-D03`, `cab_1004`, `70-109`, quy tắc `su_kien_vs_frame`):**
  - Máy chỉ báo sự kiện `eyes_closed` (`70-109`) chứa 18 frame `92-109` có nhãn `eye=open`. Nếu chỉ nhìn bảng sự kiện và bảng nhãn, ta không biết là **sự kiện bị gán dài quá** (giống `cab_1007` dòng 10 ở `I-D05`) hay **nhãn frame `eye=open` bị gán sai**.
  - Khi đối chiếu EAR trên `cab_1004`, trung vị EAR lúc mắt mở của clip là `0.301`, trong khi đoạn `92-109` có `avg_EAR = 0.058` (~19% mức mở, tương đương đoạn `70-91` là `0.057`). Do đó xác nhận mắt vẫn nhắm thật: hướng xử lý đúng là **sửa nhãn frame `92-109` thành `eye=closed`**, giữ nguyên sự kiện `70-109`.
- **Lỗi có thể bỏ lọt:**
  - Nếu một đoạn ngáp thật bị gán nhầm hoàn toàn thành `mouth=talk` hoặc `mouth=closed` và không có dòng sự kiện nào, TODO-3 sẽ không phát hiện ra vì cả hai bảng đều "khớp nhau một cách nhất quán". Để giảm bỏ lọt cần kết hợp chỉ số MAR (phần tùy chọn) và kiểm mẫu ngẫu nhiên ngoài cờ.
