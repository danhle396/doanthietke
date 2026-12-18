# Unit testbench – tổng kết

| Testbench             | Kết quả | Seed | Thời gian (s) | Ghi chú      |
| --------------------- | ------- | ---- | ------------- | ------------ |
| tb_alu                | PASS    |    1 |          25.1 | 15440 checks |
| tb_regfile            | PASS    |    1 |          36.5 | 40134 checks |
| tb_muldiv             | PASS    |    1 |          25.2 | 4316 checks  |
| tb_compressed_decoder | PASS    |    1 |          32.3 | 2104 checks  |
| tb_bp                 | PASS    |    1 |          33.1 | 6304 checks  |
| tb_csr                | PASS    |    1 |          72.5 | 136 checks   |
| tb_fifo               | PASS    |    1 |          27.0 | 77335 checks |
| tb_apb_bridge         | PASS    |    1 |          25.7 | 3038 checks  |
| tb_dbus_xbar          | PASS    |    1 |          30.7 | 5815 checks  |
| tb_uart               | PASS    |    1 |          35.6 | 549 checks   |
| tb_spi                | PASS    |    1 |          21.0 | 395 checks   |
| tb_timer              | PASS    |    1 |          17.9 | 220 checks   |
| tb_gpio               | PASS    |    1 |          17.0 | 617 checks   |
| tb_intc               | PASS    |    1 |          20.5 | 2209 checks  |

Tái tạo: `make unit` (= `.venv/bin/python scripts/run_unit.py`)
