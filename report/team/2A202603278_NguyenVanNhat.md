# Báo cáo cá nhân · Day 23

- MSSV 2A202603278
- Họ và tên Nguyễn Văn Nhất
- Tên nhóm XYZ
- Vai trò trưởng nhóm, thành viên A

## Phần việc và bằng chứng

Tôi phụ trách TODO-1 và TODO-2 trong [checker](../../src/kiem_cabin.py). Phần này kiểm phiếu đồng ý cho dữ liệu thật, synthetic trong test, rò rỉ người giữa train và test, và độ phủ theo phụ kiện × ánh sáng. Trên CAB-L01, phiên bản có TODO-1/2 đạt precision 94,1% và recall 61,5% ở phần bắt buộc.

Tôi đối chiếu 27 cờ hồ sơ của CAB-B01. [Issue list](../../ket-qua/issue_list.csv) ghi 26 lỗi thật và 1 ca hợp lệ. I-H04 ghi phiếu đồng ý gắn sai người. I-H06 ghi hai clip của cùng một người xuất hiện ở train và test.

## Điều rút ra

I-H07 được cờ vì ghi chú nhắc đến GPS. Kiểm trực tiếp cho thấy ghi chú chỉ nêu GPS đã tắt khi thu. Tôi ghi nhận mục này hợp lệ. Ca này cho thấy cần xem bằng chứng tọa độ trước khi kết luận có lỗi định danh.
