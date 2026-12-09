# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Hữu Lộc (2A202603313)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

> **Trạng thái tích hợp:** Đã cập nhật số liệu từ `ket-qua/report_CAB-B01.csv` sau khi tích hợp **TODO-1, TODO-2 (A)** và **TODO-3 (B)**. Các ô đánh dấu `[Chờ C/D]` sẽ được cập nhật lần cuối sau khi C gộp TODO-4/5 và D gộp TODO-6/7 kèm kiểm tay toàn bộ cờ OMS mức cao.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ (sau A+B) | Cờ mức cao (sau A+B) |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 27 | 24 *(3 cờ `o_thieu` mức `tb`)* |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 9 *(chờ C gộp TODO-4/5)* | 9 *(chờ C gộp TODO-4/5)* |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 3 *(chờ D gộp TODO-6/7)* | 3 *(chờ D gộp TODO-6/7)* |

## 2. Người xem gì
- **Đã kiểm tra (tính đến sau A+B):** **36 cờ** (gồm 27 cờ Hồ sơ `I-H01`..`I-H27` do A xác nhận + 9 cờ DMS tương ứng 7 issue `I-D01`..`I-D07` do B xác nhận; đã vượt mốc tối thiểu 20 cờ). `[Chờ cộng thêm toàn bộ cờ OMS mức cao của D và cờ Bài 3/EAR của C]`.
- **Trong số đã kiểm (34 issue / 36 cờ):**
  - Hồ sơ: 26 lỗi thật, 1 hợp lệ (`I-H07`: `cab_2019.mp4` ghi `"GPS tắt khi thu"`, không chứa tọa độ).
  - DMS: 7/7 issue (9/9 cờ) là lỗi thật, 0 hợp lệ.
  - **Tổng tạm thời:** 35 cờ lỗi thật, 1 cờ hợp lệ -> **precision ước lượng = 97,2%** *(theo số issue: 33/34 = 97,1%)*. `[Cập nhật lại sau khi gộp C và D]`.
- **Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ):** `[Chờ nhóm kiểm bổ sung ít nhất 1 clip DMS sạch (vd `cab_1006`/`cab_1008`) và ảnh OMS không bị cờ để ghi nhận lỗi lọt]`.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được (hoặc chưa quét nếu thiếu phần tùy chọn):**
  - Hồ sơ: mẫu danh tính nâng cao (tên chữ thường có dấu chấm, tọa độ không ghi chữ `GPS`, biển số xe) chỉ được bắt ở phần tùy chọn; `danh_tinh` cơ bản báo nhầm chuỗi `"GPS tắt khi thu"` (`I-H07`).
  - DMS: đoạn ngáp thật bị gán sai nhãn `mouth=talk/closed` đồng bộ cả hai bảng sẽ không bị TODO-3 phát hiện (cần MAR); sai lệch ranh giới nhỏ; điểm mắt sai do lóa kính cần đối chiếu video cùng TODO-4.
  - OMS: bounding box lỏng/chặt, thiếu hẳn box `person`/`child_seat` hoặc ghế trẻ em trống.
- **Quy tắc cần kiểm tay cẩn thận trước khi sửa:**
  - `su_kien_vs_frame` ở `eyes_closed` có thể do **nhãn frame sai** (`I-D03`, `cab_1004` frame `92-109` ghi `eye=open` nhưng `EAR = 0.058`) hoặc do **sự kiện kéo dài quá mức** (`I-D05`, `cab_1007` dòng 10 kéo sang đoạn mắt đã mở `EAR = 0.249`). Luôn phải đối chiếu EAR/video trước khi quyết định sửa bảng nào.

## 4. Quyết định lô: Rework *(tạm chốt sau A+B, xác nhận lại sau khi D kiểm toàn bộ OMS mức cao)*
- **Quyết định:** **Rework**
- **Lý do (dẫn mã issue):**
  - **Hồ sơ (26 lỗi thật):** lộ danh tính (`I-H08`, `I-H09`), thiếu phiếu (`I-H01`, `I-H19`), phiếu sai người (`I-H04`), phiếu đã rút/thiếu mục/nhân viên tự tick (`I-H02`, `I-H03`, `I-H05`, `I-H10`..`I-H18`, `I-H20`, `I-H21`), rò rỉ người giữa train/test (`I-H06`), dữ liệu synthetic trong tập test (`I-H22`..`I-H24`), thiếu độ phủ ma trận (`I-H25`..`I-H27`).
  - **DMS (7 lỗi thật):** sự kiện `yawn` lệch +60 frame (`I-D01`), thiếu sự kiện `eyes_closed` 48 frame (`I-D02`), nhãn `eye=open` sai khi mắt vẫn nhắm (`I-D03`), 5 frame thiếu giá trị `gaze` (`I-D04`), chồng lấn sự kiện `eyes_closed` (`I-D05`), đảo `start/end` (`I-D06`), sự kiện quá ngắn 6 frame (`I-D07`).
  - **OMS:** `[Bổ sung mã issue OMS mức cao sau khi D hoàn tất TODO-6/7]`.
- **Việc phải xong trước khi gửi khách:**
  1. Xử lý toàn bộ lỗi Hồ sơ (`I-H01`..`I-H06`, `I-H08`..`I-H27`): tạm giữ/xóa clip phiếu đã rút hoặc thiếu phiếu, giả danh hóa tên file & xóa GPS, tách lại train/test không rò rỉ người và không có synthetic trong test, thu bổ sung cho 3 ô ma trận thiếu.
  2. Sửa toàn bộ 7 lỗi DMS (`I-D01`..`I-D07`) trong `dms/events.csv` và `dms/frames.csv`.
  3. Hoàn tất kiểm tra và xử lý các lỗi từ TODO-4/5 (C) và TODO-6/7 (D), sau đó chạy lại `src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` để xác nhận hết lỗi mức cao.
