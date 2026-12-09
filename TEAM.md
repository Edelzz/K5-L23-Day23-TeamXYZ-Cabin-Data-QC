# Nhóm Day 23 · Cabin Data QC

- Tên nhóm XYZ
- Level/lớp 2–3
- URL fork public: https://github.com/Edelzz/K5-L23-Day23-TeamXYZ-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603278 | Nguyễn Văn Nhất | Trưởng nhóm, thành viên A. TODO-1/2, cờ hồ sơ, tích hợp và tái tạo report | B |
| 2A202603313 | Nguyễn Hữu Lộc | Thành viên B. TODO-3, điều phối cờ DMS, tổng hợp Ô 4 | C |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Văn Nhất (A) | `src/kiem_cabin.py` (TODO-1/2), `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Nguyễn Văn Nhất (A), Nguyễn Hữu Lộc (B), C, D | `ket-qua/issue_list.csv` (`I-H01`..`I-H27`, `I-D01`..`I-D07`) |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Hữu Lộc (B) | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | D, A | |

## Bàn giao phần A

- A đã hoàn tất TODO-1/2. CAB-L01 đạt precision 94,1%, recall 61,5%. Tám test hiện có đạt.
- B kiểm chéo TODO-1/2 và tiếp tục TODO-3. C tiếp tục TODO-4/5. D tiếp tục TODO-6/7.
- [Report CAB-B01](ket-qua/report_CAB-B01.csv) hiện có 32 cờ. A đã xác nhận 27 cờ hồ sơ, mã I-H01 đến I-H27, trong [issue list](ket-qua/issue_list.csv).
- Thêm cờ DMS/OMS vào cùng issue list với mã riêng. Sau tích hợp, chạy lại checker, đối chiếu report, kiểm toàn bộ cờ OMS mức cao và chốt Ô 4.
- Cần điền thông tin B–D và URL fork trước khi nộp.

## Bàn giao phần B

- B đã kiểm chéo TODO-1/2 của A (khớp bảng mã quy tắc, 0 lỗi) và hoàn tất TODO-3 kèm 5 unit test trong `tests/test_todo3.py` (tổng 13/13 test đạt).
- Sau khi tích hợp A + B: `CAB-L01` đạt **precision 95,0%**, **recall 73,1% (19/26)**, **33/40** điểm script bắt buộc, 0 cờ không khớp đáp án.
- Đã tái tạo [Report CAB-B01](ket-qua/report_CAB-B01.csv) (39 cờ: 27 Hồ sơ, 9 DMS, 3 OMS) và thêm 7 issue DMS (`I-D01` đến `I-D07`) vào [issue list](ket-qua/issue_list.csv).
- Đã cập nhật bản nháp Ô 4 tại [group_report.md](report/team/group_report.md) và báo cáo cá nhân tại [2A202603313_NguyenHuuLoc.md](report/team/2A202603313_NguyenHuuLoc.md).
- Tiếp theo: C hoàn tất TODO-4/5 (B kiểm chéo); D hoàn tất TODO-6/7 và kiểm toàn bộ cờ OMS mức cao; sau đó tái tạo `report_CAB-B01.csv` và chốt Ô 4.
