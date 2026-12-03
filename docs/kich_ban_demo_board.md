# Kịch bản demo SoC RISC-V trên board DE2

Thời lượng khoảng 2 phút (thêm 1 phút nếu có phần máy tính). Firmware: `board_demo`.
Nguồn: `fpga/README.md`, `sw/fpga/board_demo/board_demo.c`, `fpga/board/key_cmd.sv`, `fpga/board/board_display.sv`.

## 0. Chuẩn bị

1. Cắm nguồn 9 V, cắm cáp USB vào cổng USB Blaster, bật nguồn.
2. Công tắc RUN/PROG để ở RUN.
3. Nạp `fpga/output_files/de2_soc.sof` bằng Quartus: Tools → Programmer → USB-Blaster → JTAG → Start.
   (Nếu đã ghi vào EPCS16 thì chỉ cần bật nguồn.)
4. Gạt tất cả công tắc SW xuống.

## 1. Kịch bản

| Bước | Thao tác | Board hiện | Lời nói |
|---|---|---|---|
| 1 | Nhấn **KEY0** | LEDG0, LEDG1 sáng; LEDG8 nhấp nháy; 7 đoạn hiện `--------` | "Đây là SoC RISC-V RV32IMC chạy ở 24 MHz trên FPGA Cyclone II. LEDG0 báo PLL đã khóa, LEDG1 báo lõi đang chạy, LEDG8 là nhịp tim của clock." |
| 2 | Chờ vài giây, chỉ vào **LEDR8–LEDR15** | LED đếm giây dạng nhị phân; LEDG5 nháy | "Dãy LED này đếm giây bằng ngắt timer. Mỗi lần có ngắt, LEDG5 nháy." |
| 3 | Gạt vài công tắc **SW0–SW7** | LEDR0–LEDR7 đổi theo; LEDG6 nháy | "Gạt công tắc tạo ngắt GPIO, đi qua bộ điều khiển ngắt INTC tới lõi. Chương trình xử lý ngắt rồi bật LED tương ứng." |
| 4 | Nhấn **KEY2** | 7 đoạn: `tESt PASS`; LEDG7 sáng; LEDG2 chớp | "SoC tự kiểm tra 13 phép: nhân, chia, RAM, thanh ghi CSR và timer. Tất cả đạt." |
| 5 | Nhấn **KEY1** | 7 đoạn: `391209`; LEDG2 chớp | "Lõi chạy một bài đo tính toán hai lần. Lần hai mất 391 209 chu kỳ, trùng đúng với mô phỏng. CPI khoảng 1,21, dự đoán rẽ nhánh đúng khoảng 97 %." |
| 6 | Gạt **SW16** lên (SW17 xuống) | 7 đoạn: địa chỉ dạng `8000xxxx` | "Đây là PC, địa chỉ lệnh lõi đang nạp từ RAM." |
| 7 | **SW17** lên, **SW16** xuống | 7 đoạn: số cỡ hàng chục triệu | "Đây là số lần nạp lệnh trong một giây." |
| 8 | **SW17** và **SW16** đều lên | 7 đoạn: số ký tự đã gửi | "Đây là số ký tự lõi đã gửi qua UART từ lúc reset." |
| 9 | Gạt SW16, SW17 xuống; nhấn **KEY3** | LEDR16 chớp rất nhanh | "KEY3 yêu cầu lõi đọc mã nhận dạng chip flash qua SPI. LEDR16 báo SPI đang chọn thiết bị." |
| 10 | Kết thúc | | "Demo cho thấy lõi, bộ nhớ, timer, GPIO, ngắt, UART và SPI chạy trên phần cứng thật." |

Lưu ý:

- Bước 9: KEY3 không đổi nội dung 7 đoạn. Mã flash chỉ in ra UART. Không gắn module flash thì terminal ghi
  `(no flash on GPIO_0)`; chỉ nói "đọc được mã flash" khi terminal hiện `ef 40 16` (W25Q32).
- LEDR16 chỉ sáng khoảng 0,1 giây, nên nhìn kỹ hoặc quay cận.
- Nếu LEDR17 sáng hoặc 7 đoạn hiện `tESt FAIL`: nhấn KEY0, thử lại; vẫn lỗi thì nạp lại bitstream.

## 2. Phần máy tính (tùy chọn, qua cáp USB-Blaster)

Đóng cửa sổ Programmer của Quartus, mở Command Prompt trong thư mục `fpga`:

    python tools/jtag_uart.py term

Nhấn Ctrl+R để reset, rồi gõ từng lệnh và nhấn Enter. Ctrl+Q để thoát.

| Lệnh | Kết quả | Lời nói |
|---|---|---|
| `h` | danh sách lệnh | "Chương trình nhận lệnh qua UART." |
| `i` | tần số, `misa = 0x40001104`, mcycle, minstret, CPI | "misa cho biết lõi hỗ trợ I, M, C." |
| `s` | `SW[15:0] = 0x....` | "Lõi đọc trạng thái công tắc qua GPIO." |
| `t` | `RESULT selftest: PASS (13 checks, 0 errors)` | "Kết quả tự kiểm tra." |
| `b` | lần 2: `cycles=391209 instret=323167`, `result = 0x1dfc7c31` | "Số chu kỳ và kết quả trùng với mô phỏng." |
| `f` | `JEDEC ID : ef 40 16` hoặc `(no flash on GPIO_0)` | "Đọc flash qua SPI." |

## 3. Câu hỏi hay gặp

- **Vì sao 391 209 quan trọng?** Cùng file chương trình, cùng thiết kế: board và mô phỏng ra cùng số chu kỳ,
  nghĩa là phần cứng chạy đúng như đã mô phỏng.
- **CPI 1,21 nghĩa là gì?** Trung bình mỗi lệnh mất 1,21 chu kỳ. Phần vượt quá 1 chủ yếu do phép chia, nhân
  phải chờ và đoán sai rẽ nhánh.
- **Phím KEY hoạt động thế nào?** Khối `key_cmd` biến lần nhấn thành ký tự `b`, `t`, `f` gửi vào chân RX của
  UART, giống như gõ từ máy tính.
- **Màn hình 7 đoạn lấy số từ đâu?** Khối `board_display` chỉ quan sát chữ lõi in ra UART, không can thiệp SoC.
- **RAM trên board bao nhiêu?** 32 KB (mô phỏng dùng 128 KB) do giới hạn của FPGA.
