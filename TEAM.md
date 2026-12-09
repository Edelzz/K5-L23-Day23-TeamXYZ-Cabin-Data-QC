# Nhóm Day 23 · Cabin Data QC

- Tên nhóm XYZ
- Level/lớp 2–3
- URL fork public: https://github.com/Edelzz/K5-L23-Day23-TeamXYZ-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603278 | Nguyễn Văn Nhất | Trưởng nhóm, thành viên A. TODO-1/2, cờ hồ sơ, tích hợp và tái tạo report | B |
| 2A202603313 | Nguyễn Hữu Lộc | Thành viên B. TODO-3, điều phối cờ DMS, tổng hợp Ô 4 | C |
| 2A202603292 | Lê Minh Thắng | Thành viên C. TODO-4/5, đối chiếu video & Bài 3, prompt AI và bộ thử | D |
| 2A202603289 | Nguyễn Tiến Đạt | Thành viên D. TODO-6/7, kiểm toàn bộ cờ OMS mức cao, soát tệp nộp | A |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Văn Nhất (A) | `src/kiem_cabin.py` (TODO-1/2), `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Nguyễn Văn Nhất (A), Nguyễn Hữu Lộc (B), Lê Minh Thắng (C), Nguyễn Tiến Đạt (D) | `ket-qua/issue_list.csv` (`I-H01`..`I-H27`, `I-D01`..`I-D07`, `I-C01`..`I-C05`, `I-O01`..`I-O12`) |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Hữu Lộc (B) | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Nguyễn Tiến Đạt (D), Nguyễn Văn Nhất (A) | `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv` |

## Kết quả tích hợp cuối

- A hoàn thành TODO-1/2 và xác nhận 27 cờ hồ sơ. B hoàn thành TODO-3, xác nhận 7 issue DMS và tổng hợp Ô 4. C hoàn thành TODO-4/5, xác nhận 5 issue DMS/Bài 3 và ghi bộ thử prompt. D hoàn thành TODO-6/7 và kiểm toàn bộ 12 cờ OMS mức cao.
- CAB-L01 đạt precision 89,7%, recall 100,0% (26/26), tương ứng 40/40 theo grader lô luyện. Toàn bộ 15 test đạt.
- [Report CAB-B01](ket-qua/report_CAB-B01.csv) tái tạo được 55 cờ (27 hồ sơ, 16 DMS, 12 OMS). [Issue list](ket-qua/issue_list.csv) ghi 51 issue, gồm 50 lỗi thật và 1 ca hợp lệ. Bốn cờ DMS liên quan được gộp vào I-D01, I-D03 và I-D05.
- [Ô 4](report/team/group_report.md) chốt Rework. Đã có đủ bốn báo cáo cá nhân và [hồ sơ quy tắc nhờ AI](ket-qua/prompt_ai.md).
- Mỗi thành viên tự nộp URL fork và tệp Ô 5 qua LMS theo mục và hạn Coach công bố.
