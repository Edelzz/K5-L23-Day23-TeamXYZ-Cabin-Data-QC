# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Hữu Lộc (2A202603313)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

> **Trạng thái tích hợp:** Đã cập nhật số liệu cuối từ `ket-qua/report_CAB-B01.csv` sau khi tích hợp đủ **TODO-1/2 (A)**, **TODO-3 (B)**, **TODO-4/5 (C)** và **TODO-6/7 (D)** (đạt **precision 89,7%**, **recall 100,0% = 26/26**, **40/40 điểm** trên `CAB-L01`).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 27 | 24 *(3 cờ `o_thieu` mức `tb`)* |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 16 | 13 *(3 cờ `ear_vs_nhan` mức `tb`)* |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 12 | 12 |

## 2. Người xem gì
- **Đã kiểm tra:** **55/55 cờ** (gồm 27 cờ Hồ sơ `I-H01`..`I-H27` do A xác nhận + 9 cờ DMS tương ứng 7 issue `I-D01`..`I-D07` do B xác nhận + 7 cờ Bài 3/EAR tương ứng 5 issue `I-C01`..`I-C05` do C xác nhận có ảnh trong `ket-qua/issue/` + toàn bộ **12/12 cờ OMS mức `cao`** `I-O01`..`I-O12` do D xác nhận kèm 12 ảnh cắt trong `ket-qua/issue/`; trong đó 2 cờ `ear_vs_nhan` ở `cab_1004` `92-109` trỏ cùng sự cố `I-D03`). Tổng cộng **51 issue độc lập**, vượt mốc tối thiểu 20 cờ và phủ 100% cờ OMS mức `cao`.
- **Trong số đã kiểm (51 issue / 55 cờ):**
  - Hồ sơ: 26 lỗi thật, 1 hợp lệ (`I-H07`: `cab_2019.mp4` ghi `"GPS tắt khi thu"`, không chứa tọa độ).
  - DMS (sự kiện & frame): 7/7 issue (9/9 cờ) là lỗi thật, 0 hợp lệ.
  - Bài 3 & DMS × Bài 3 (EAR): 5/5 issue (`I-C01`..`I-C05`, 7/7 cờ) là lỗi thật, 0 hợp lệ.
  - OMS (Bài 1, 2, 4): 12/12 issue (`I-O01`..`I-O12`, 12/12 cờ) là lỗi thật, 0 hợp lệ (trong đó `I-O11` ảnh `33` và `I-O12` ảnh `38` báo đúng bất thường nhưng lỗi gốc nằm ở `belt` và `seat`).
  - **Tổng cộng:** 54 cờ lỗi thật, 1 cờ hợp lệ -> **precision ước lượng = 98,2%** *(theo số issue độc lập: 50/51 = 98,0%)*.
- **Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ):** D đã mở kiểm **3 ảnh OMS ngoài cờ** (`15`, `24`, `37`) → phát hiện **1 lỗi bị bỏ lọt** ở ảnh `15` (`ann=106 child_seat S4`, `ann=107 person child` nằm ngay trong ghế trẻ em nhưng gán nhầm `seat=S5` — lỗi `ghe_tre_lech` thuộc nhóm nâng cao) và 2 ca đối chứng hợp lệ (`24` khoanh tay, `37` ghế trẻ em trống). Tỉ lệ lỗi lọt ước lượng trên mẫu OMS kiểm ngoài cờ = **1/3 ảnh**. *(Clip DMS sạch chưa bị cờ như `cab_1008` có thể kiểm bổ sung nếu rà soát thêm).*

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được (hoặc chưa quét nếu thiếu phần tùy chọn):**
  - Hồ sơ: mẫu danh tính nâng cao (tên chữ thường có dấu chấm, tọa độ không ghi chữ `GPS`, biển số xe) nằm ở phần tùy chọn; `danh_tinh` cơ bản báo nhầm chuỗi `"GPS tắt khi thu"` (`I-H07`).
  - DMS & Bài 3: đoạn ngáp thật bị gán sai nhãn `mouth=talk/closed` đồng bộ cả hai bảng sẽ không bị TODO-3 phát hiện (cần MAR); điểm nhảy 1 frame đơn lẻ (`nhay_diem`) hoặc điểm nằm ngoài hộp mặt (`diem_ngoai_hop`) nằm ở phần tùy chọn.
  - OMS: bounding box lỏng/chặt, thiếu hẳn box `person`/`child_seat`, trẻ trong ghế trẻ em bị gán lệch `seat` (như ảnh `15` ngoài cờ `ghe_tre_lech`), hoặc `belt=fastened` khi ngực bị che (`belt_khong_can_cu`, thực tế vẫn có thể lộ gián tiếp qua `thieu_mat_na` như `I-O11`).
- **Quy tắc cần kiểm tay video/ảnh trước khi chọn hướng sửa:**
  - `su_kien_vs_frame` và `ear_vs_nhan`: cùng là cảnh báo giữa nhãn `eye=open` và EAR/sự kiện nhưng có 3 hướng sửa khác nhau tùy ảnh thực tế:
    1. **Sửa nhãn frame** khi mắt nhắm thật (`I-D03`, `cab_1004` `92-109`: `eye=open` nhưng `EAR ~ 0.058`).
    2. **Sửa điểm Bài 3** khi mắt mở rõ nhưng điểm bị dồn do lóa kính (`I-C05`, `cab_1003` `154-171`: giữ `eye=open`, vẽ lại 8 điểm `mattrai`).
    3. **Xóa/thu gọn sự kiện** khi mắt đã mở thật (`I-D05`, `cab_1007` dòng 10 kéo dài sang đoạn `EAR = 0.249`).
  - `thieu_mat_na` (OMS): cần mở ảnh xác nhận là thiếu vẽ mặt nạ thật (`I-O04`, ảnh `17`) hay lỗi gốc ở `belt` bị che (`I-O11`, ảnh `33`: sửa `belt=unknown`) hoặc `seat` gán theo đầu thay vì hông (`I-O12`, ảnh `38`: sửa `seat=S3`).

## 4. Quyết định lô: Rework
- **Quyết định:** **Rework**
- **Lý do (dẫn mã issue):**
  - **Hồ sơ (26 lỗi thật):** lộ danh tính (`I-H08`, `I-H09`), thiếu phiếu (`I-H01`, `I-H19`), phiếu sai người (`I-H04`), phiếu đã rút/thiếu mục/nhân viên tự tick (`I-H02`, `I-H03`, `I-H05`, `I-H10`..`I-H18`, `I-H20`, `I-H21`), rò rỉ người giữa train/test (`I-H06`), dữ liệu synthetic trong tập test (`I-H22`..`I-H24`), thiếu độ phủ ma trận (`I-H25`..`I-H27`).
  - **DMS (7 lỗi thật):** sự kiện `yawn` lệch +60 frame (`I-D01`), thiếu sự kiện `eyes_closed` 48 frame (`I-D02`), nhãn `eye=open` sai khi mắt vẫn nhắm (`I-D03`), 5 frame thiếu giá trị `gaze` (`I-D04`), chồng lấn sự kiện `eyes_closed` (`I-D05`), đảo `start/end` (`I-D06`), sự kiện quá ngắn 6 frame (`I-D07`).
  - **Bài 3 & EAR (5 lỗi thật):** đảo trái/phải theo ảnh (`I-C01`), trùng Point ID 20 thiếu 21 (`I-C02`), điểm 27 vừa Occluded vừa Outside (`I-C03`), thiếu hẳn skeleton `longmayphai` 61 frame (`I-C04`), 8 điểm `mattrai` dồn thành đường thẳng do lóa kính (`I-C05`).
  - **OMS (12 lỗi thật):** trùng ghế (`I-O01`), trẻ ở ghế lái (`I-O02`), thiếu thuộc tính `belt` (`I-O03`), thiếu mặt nạ `diagonal` (`I-O04`), hai mặt nạ trùng 91,6% (`I-O05`), mặt nạ phủ cổ tay (`I-O06`), pose đảo L/R (`I-O07`), điểm 14 vừa Occluded vừa Outside (`I-O08`), thiếu `UNCERTAIN_SCOPE` (`I-O09`), thiếu bộ pose (`I-O10`), ngực bị che nhưng đoán `belt=fastened` (`I-O11`), sai `seat` theo đầu thay vì hông (`I-O12`), kèm 1 lỗi lọt ngoài cờ tại ảnh `15` (`ghe_tre_lech`).
- **Việc phải xong trước khi gửi khách:**
  1. Xử lý toàn bộ lỗi Hồ sơ (`I-H01`..`I-H06`, `I-H08`..`I-H27`): tạm giữ/xóa clip phiếu đã rút hoặc thiếu phiếu, giả danh hóa tên file & xóa GPS, tách lại train/test không rò rỉ người và không có synthetic trong test, thu bổ sung cho 3 ô ma trận thiếu.
  2. Sửa toàn bộ 7 lỗi DMS (`I-D01`..`I-D07`) trong `dms/events.csv`, `dms/frames.csv` và 5 lỗi Bài 3 (`I-C01`..`I-C05`) trong `dms/face_points.csv`.
  3. Sửa toàn bộ 12 lỗi OMS (`I-O01`..`I-O12`) cùng ca lệch ghế trẻ em ngoài cờ tại ảnh `15` trong `oms/instances_default.json` và `oms/pose_points.csv`, sau đó chạy lại `src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` để xác nhận hết lỗi mức cao.
