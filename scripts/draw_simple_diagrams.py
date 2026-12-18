"""Sơ đồ khối đơn giản cho báo cáo.

Mỗi sơ đồ được mô tả một lần (hộp, mũi tên, nhãn) rồi xuất ra hai dạng:
  docs/diagrams/so_do_khoi.drawio   (mở và sửa bằng draw.io, mỗi sơ đồ một trang)
  docs/diagrams/png/so_do_khoi_*.png      (ảnh dùng trong báo cáo)

Chạy: python scripts/draw_simple_diagrams.py
"""
import os
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "docs", "diagrams")
PNG_DIR = os.path.join(OUT_DIR, "png")

plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]

# Sơ đồ không màu: nền trắng, viền và chữ đen. Các loại hộp/đường vẫn giữ tên riêng để
# phân biệt trong code; đường ngắt, cập nhật... phân biệt bằng nét đứt và nhãn.
# fill, stroke
C = {k: ("#FFFFFF", "#000000") for k in ("cpu", "mem", "bus", "per", "tim", "ctl", "gry", "wht", "box")}
LINE = {k: "#000000" for k in ("data", "irq", "fwd", "ctl", "upd")}
TEXT = "#000000"


FS = 1.35  # phóng chữ để khi thu sơ đồ vào khổ 16 cm chữ vẫn khoảng 7–8 pt


class Diagram:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.items = []

    def box(self, x, y, w, h, title, sub="", color="wht", fs=13, rot=False, group=False, align="center"):
        self.items.append(("box", dict(x=x, y=y, w=w, h=h, title=title, sub=sub, color=color, fs=round(fs * FS),
                                       rot=rot, group=group, align=align)))

    def line(self, pts, kind="data", label="", lpos=None, arrow=True, both=False, dashed=False, fs=11):
        self.items.append(("line", dict(pts=pts, kind=kind, label=label, lpos=lpos, arrow=arrow, both=both,
                                        dashed=dashed, fs=round(fs * FS))))

    def dot(self, x, y):
        self.items.append(("dot", dict(x=x, y=y)))

    def text(self, x, y, s, fs=11, color=TEXT, bold=False):
        self.items.append(("text", dict(x=x, y=y, s=s, fs=round(fs * FS), color=color, bold=bold)))

    # ------------------------------------------------------------------ PNG
    def png(self, path, dpi=220):
        k = 0.72  # 1 đơn vị = 0,01 inch = 0,72 pt
        fig = plt.figure(figsize=(self.w / 100, self.h / 100), dpi=dpi)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, self.w); ax.set_ylim(self.h, 0); ax.axis("off")
        for kind, d in self.items:
            if kind == "box":
                fill, stroke = C[d["color"]]
                if d["group"]:
                    ax.add_patch(Rectangle((d["x"], d["y"]), d["w"], d["h"], fc=fill, ec=stroke, lw=1.0, ls="--"))
                    ax.text(d["x"] + 10, d["y"] + 8, d["title"], fontsize=d["fs"] * k, fontweight="bold",
                            va="top", ha="left", color=TEXT)
                    continue
                ax.add_patch(FancyBboxPatch((d["x"], d["y"]), d["w"], d["h"],
                                            boxstyle="round,pad=0,rounding_size=6", fc=fill, ec=stroke, lw=1.2))
                cx, cy = d["x"] + d["w"] / 2, d["y"] + d["h"] / 2
                if d["rot"]:
                    ax.text(cx, cy, d["title"], rotation=90, fontsize=d["fs"] * k, fontweight="bold",
                            ha="center", va="center", color=TEXT)
                    continue
                sub_lines = d["sub"].split("\n") if d["sub"] else []
                lh_t, lh_s = d["fs"] * 1.25, (d["fs"] - 2) * 1.3
                total = lh_t * len(d["title"].split("\n")) + lh_s * len(sub_lines)
                y0 = cy - total / 2
                for t in d["title"].split("\n"):
                    ax.text(cx, y0 + lh_t / 2, t, fontsize=d["fs"] * k, fontweight="bold", ha="center", va="center",
                            color=TEXT)
                    y0 += lh_t
                for s in sub_lines:
                    ax.text(cx, y0 + lh_s / 2, s, fontsize=(d["fs"] - 2) * k, ha="center", va="center",
                            color=TEXT)
                    y0 += lh_s
            elif kind == "line":
                col = LINE[d["kind"]]
                ls = (0, (5, 3)) if d["dashed"] else "-"
                pts = d["pts"]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                ax.plot(xs[:-1] + [xs[-1]], ys[:-1] + [ys[-1]], color=col, lw=1.4, ls=ls, solid_capstyle="butt")
                st = dict(arrowstyle="-|>", color=col, lw=1.4, mutation_scale=12, shrinkA=0, shrinkB=0)
                if d["arrow"]:
                    ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=st)
                if d["both"]:
                    ax.annotate("", xy=pts[0], xytext=pts[1], arrowprops=st)
                if d["label"]:
                    lx, ly = d["lpos"] or ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
                    ax.text(lx, ly, d["label"], fontsize=d["fs"] * k, ha="center", va="center", color=col,
                            bbox=dict(fc="white", ec="none", pad=1.2))
            elif kind == "dot":
                ax.add_patch(Circle((d["x"], d["y"]), 3.2, fc="#000000", ec="#000000", zorder=5))
            elif kind == "text":
                ax.text(d["x"], d["y"], d["s"], fontsize=d["fs"] * k, ha="center", va="center", color=d["color"],
                        fontweight="bold" if d["bold"] else "normal")
        fig.savefig(path, dpi=dpi, facecolor="white")
        plt.close(fig)

    # ------------------------------------------------------------------ draw.io
    def drawio(self, page_id):
        cells, n = [], [2]

        def nid():
            n[0] += 1
            return f"{page_id}_{n[0]}"

        for kind, d in self.items:
            if kind == "box":
                fill, stroke = C[d["color"]]
                if d["group"]:
                    style = (f"rounded=0;whiteSpace=wrap;html=1;dashed=1;fillColor={fill};strokeColor={stroke};"
                             f"verticalAlign=top;align=left;spacingLeft=8;fontStyle=1;fontSize={d['fs']};")
                    val = escape(d["title"])
                else:
                    style = (f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
                             f"fontSize={d['fs']};" + ("horizontal=0;fontStyle=1;" if d["rot"] else ""))
                    val = "<b>" + escape(d["title"]).replace("\n", "<br>") + "</b>"
                    if d["rot"]:
                        val = escape(d["title"])
                    if d["sub"]:
                        val += f'<br><font style="font-size:{d["fs"] - 2}px">' + \
                               escape(d["sub"]).replace("\n", "<br>") + "</font>"
                cells.append(f'<mxCell id="{nid()}" value="{escape(val, {chr(34): "&quot;"})}" style="{style}" '
                             f'vertex="1" parent="1"><mxGeometry x="{d["x"]}" y="{d["y"]}" width="{d["w"]}" '
                             f'height="{d["h"]}" as="geometry"/></mxCell>')
            elif kind == "line":
                col = LINE[d["kind"]]
                style = (f"html=1;rounded=0;strokeColor={col};strokeWidth=1.5;fontColor={col};fontSize={d['fs']};"
                         f"labelBackgroundColor=#FFFFFF;endArrow={'block' if d['arrow'] else 'none'};endFill=1;"
                         f"startArrow={'block' if d['both'] else 'none'};startFill=1;"
                         + ("dashed=1;" if d["dashed"] else ""))
                pts = d["pts"]
                mid = "".join(f'<mxPoint x="{p[0]}" y="{p[1]}"/>' for p in pts[1:-1])
                eid = nid()
                cells.append(f'<mxCell id="{eid}" value="" style="{style}" edge="1" parent="1">'
                             f'<mxGeometry relative="1" as="geometry">'
                             f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/>'
                             f'<mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/>'
                             + (f'<Array as="points">{mid}</Array>' if mid else "") +
                             '</mxGeometry></mxCell>')
                if d["label"]:
                    lx, ly = d["lpos"] or ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
                    w = 9 * len(d["label"]) * d["fs"] / 13 + 10
                    cells.append(f'<mxCell id="{nid()}" value="{escape(d["label"])}" style="text;html=1;align=center;'
                                 f'verticalAlign=middle;fontSize={d["fs"]};fontColor={col};labelBackgroundColor=#FFFFFF;"'
                                 f' vertex="1" parent="1"><mxGeometry x="{lx - w / 2}" y="{ly - 10}" width="{w}" '
                                 f'height="20" as="geometry"/></mxCell>')
            elif kind == "dot":
                cells.append(f'<mxCell id="{nid()}" value="" style="ellipse;html=1;fillColor=#000000;strokeColor=#000000;" '
                             f'vertex="1" parent="1"><mxGeometry x="{d["x"] - 3}" y="{d["y"] - 3}" width="6" height="6" '
                             f'as="geometry"/></mxCell>')
            elif kind == "text":
                w = 9 * len(d["s"]) + 10
                cells.append(f'<mxCell id="{nid()}" value="{escape(d["s"])}" style="text;html=1;align=center;'
                             f'verticalAlign=middle;fontSize={d["fs"]};fontColor={d["color"]};'
                             f'{"fontStyle=1;" if d["bold"] else ""}" vertex="1" parent="1"><mxGeometry '
                             f'x="{d["x"] - w / 2}" y="{d["y"] - 10}" width="{w}" height="20" as="geometry"/></mxCell>')
        return (f'<diagram id="{page_id}" name="{escape(self.name)}"><mxGraphModel dx="1200" dy="800" grid="1" '
                f'gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
                f'pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0"><root><mxCell id="0"/>'
                f'<mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram>")


# ====================================================================== sơ đồ
def soc():
    d = Diagram("1. Kiến trúc SoC", 990, 590)
    d.box(80, 30, 250, 180, "Lõi RISC-V RV32IMC",
          "Pipeline 5 tầng\nDự đoán rẽ nhánh BHT + BTB\nNhân/chia, lệnh nén 16 bit\nCSR, ngắt, ngoại lệ", "cpu", fs=14)
    d.box(440, 30, 230, 70, "RAM 128 KB", "chứa lệnh và dữ liệu", "mem")
    d.box(440, 140, 230, 70, "Bộ giải mã địa chỉ", "chọn RAM hoặc ngoại vi", "bus")
    d.box(440, 245, 230, 65, "Cầu nối sang APB", "Wishbone → APB", "bus")
    d.box(80, 345, 860, 30, "Bus APB", "", "bus", fs=12)
    per = [("TIMER64", "bộ định thời 64 bit", "tim"),
           ("UART", "thu/phát nối tiếp\nchân TX, RX", "per"),
           ("SPI master", "SCLK, MOSI, MISO\nCS[3:0]", "per"),
           ("GPIO", "16 chân vào/ra", "tim"),
           ("INTC", "gom ngắt UART,\nSPI, GPIO", "ctl")]
    xs = [80, 255, 430, 605, 780]
    for (t, s, c), x in zip(per, xs):
        d.box(x, 405, 160, 80, t, s, c)
        d.line([(x + 80, 375), (x + 80, 405)])
    d.line([(330, 65), (440, 65)], label="bus lệnh", lpos=(385, 52))
    d.line([(330, 175), (440, 175)], label="bus dữ liệu", lpos=(385, 162))
    d.line([(555, 140), (555, 100)], both=True)
    d.line([(555, 210), (555, 245)])
    d.line([(555, 310), (555, 345)])
    # ngắt
    d.line([(335, 485), (335, 510), (860, 510), (860, 485)], kind="irq", dashed=True, label="yêu cầu ngắt",
           lpos=(770, 510))
    d.line([(510, 485), (510, 510)], kind="irq", dashed=True, arrow=False)
    d.line([(685, 485), (685, 510)], kind="irq", dashed=True, arrow=False)
    d.line([(160, 485), (160, 540), (55, 540), (55, 180), (80, 180)], kind="irq", dashed=True,
           label="ngắt timer", lpos=(110, 540))
    d.line([(940, 445), (965, 445), (965, 570), (35, 570), (35, 120), (80, 120)], kind="irq", dashed=True,
           label="ngắt ngoài", lpos=(500, 570))
    return d


def pipeline():
    d = Diagram("2. Lõi pipeline 5 tầng", 1000, 515)
    stages = [("IF – Nạp lệnh", [("Bộ đếm PC", ""), ("Dự đoán rẽ nhánh", "BHT + BTB"), ("Đọc lệnh", "từ RAM")]),
              ("ID – Giải mã", [("Giải nén lệnh C", "16 → 32 bit"), ("Giải mã lệnh", "tạo hằng số"),
                                ("Tệp thanh ghi", "32 × 32 bit")]),
              ("EX – Thực thi", [("ALU", ""), ("Nhân / chia", ""), ("Kiểm tra nhánh", "đúng / sai dự đoán")]),
              ("MEM – Bộ nhớ", [("Load / store", "RAM, ngoại vi"), ("CSR", "ngắt, ngoại lệ")]),
              ("WB – Ghi kết quả", [("Ghi thanh ghi", ""), ("Bộ đếm", "hiệu năng")])]
    regs = ["IF/ID", "ID/EX", "EX/MEM", "MEM/WB"]
    x = 14
    sw, rw, gap = 172, 16, 6
    xs = []
    for i, (title, blocks) in enumerate(stages):
        xs.append(x)
        d.box(x, 90, sw, 250, title, "", "box", group=True, fs=13)
        n = len(blocks)
        bh = 52
        space = (250 - 35 - n * bh) / (n + 1)
        for j, (t, s) in enumerate(blocks):
            col = "tim" if t == "Dự đoán rẽ nhánh" else ("mem" if t == "Tệp thanh ghi" else
                                                         ("ctl" if t == "CSR" else "wht"))
            d.box(x + 8, 90 + 35 + space + j * (bh + space), sw - 16, bh, t, s, col, fs=12)
        x += sw
        if i < 4:
            d.line([(x, 318), (x + gap, 318)])
            d.box(x + gap, 90, rw, 250, regs[i], "", "ctl", rot=True, fs=11)
            d.line([(x + gap + rw, 318), (x + 2 * gap + rw, 318)])
            x += 2 * gap + rw
    ex, mem, wb, idx, ifx = xs[2], xs[3], xs[4], xs[1], xs[0]
    # đổi hướng PC (trên)
    d.line([(mem + 60, 90), (mem + 60, 22), (ifx + 40, 22), (ifx + 40, 90)], kind="ctl",
           label="trap, ngắt: nhảy tới trình xử lý", lpos=(470, 22))
    d.line([(ex + 110, 90), (ex + 110, 44), (ifx + 80, 44), (ifx + 80, 90)], kind="ctl",
           label="sai dự đoán: nạp lại PC, hủy lệnh sai", lpos=(300, 44))
    d.line([(ex + 50, 90), (ex + 50, 66), (ifx + 120, 66), (ifx + 120, 90)], kind="upd", dashed=True,
           label="cập nhật BHT, BTB", lpos=(300, 66))
    # forwarding và ghi ngược (dưới)
    d.line([(mem + 60, 340), (mem + 60, 365), (ex + 110, 365), (ex + 110, 340)], kind="fwd", dashed=True,
           label="forwarding", lpos=(mem - 10, 365))
    d.line([(wb + 60, 340), (wb + 60, 390), (ex + 60, 390), (ex + 60, 340)], kind="fwd", dashed=True,
           label="forwarding", lpos=(wb - 10, 390))
    d.line([(wb + 120, 340), (wb + 120, 415), (idx + 80, 415), (idx + 80, 340)], kind="fwd",
           label="ghi kết quả vào tệp thanh ghi", lpos=(560, 415))
    d.box(14, 445, 972, 60, "Khối xử lý xung đột (hazard unit)",
          "dừng (stall) khi load-use, nhân/chia chưa xong, chờ bus; hủy (flush) lệnh khi sai dự đoán hoặc trap",
          "gry", fs=13)
    return d


def predictor():
    # BP_MODE 2 (rtl/core/bp/branch_predictor.sv, if_stage.sv, id_stage.sv, ex_stage.sv)
    d = Diagram("3. Dự đoán rẽ nhánh", 1000, 610)
    # hàng trên: tầng IF
    d.box(15, 200, 120, 70, "Thanh ghi\nPC", "", "cpu")
    d.box(175, 95, 330, 305, "Bộ dự đoán (BP_MODE 2, tra ở tầng IF)", "", "box", group=True, fs=12)
    d.box(195, 140, 280, 95, "BTB – 32 mục", "mỗi mục: hợp lệ, tag, đích, loại\nhit khi hợp lệ và tag khớp PC",
          "tim")
    d.box(195, 280, 280, 95, "BHT – 256 bộ đếm 2 bit", "00, 01: đoán không nhảy\n10, 11: đoán nhảy", "tim")
    d.box(535, 195, 180, 100, "Đoán nhảy?", "BTB hit VÀ\n(loại JAL/JALR\nHOẶC BHT đoán nhảy)", "ctl")
    d.box(760, 195, 215, 100, "Chọn PC kế tiếp", "đoán nhảy: đích từ BTB\nkhông: PC + 2 / PC + 4", "ctl")
    d.line([(135, 235), (160, 235), (160, 187), (195, 187)])
    d.line([(160, 235), (160, 327), (195, 327)])
    d.line([(475, 155), (737, 155), (737, 215), (760, 215)], label="đích", lpos=(610, 155))
    d.line([(475, 215), (535, 215)], label="hit, loại", lpos=(505, 200))
    d.line([(475, 327), (505, 327), (505, 270), (535, 270)], label="bit cao", lpos=(505, 345))
    d.line([(715, 260), (760, 260)])
    # đường chính: PC đoán được nạp vào PC ở chu kỳ sau
    d.line([(867, 195), (867, 40), (75, 40), (75, 200)],
           label="PC đoán nạp vào PC ở chu kỳ sau – đoán đúng thì không mất chu kỳ nào", lpos=(470, 40))
    # hàng dưới: tầng ID, EX và cập nhật
    d.box(175, 455, 330, 90, "Quy tắc cập nhật (ở EX)",
          "BHT: mọi lệnh nhánh có điều kiện\nBTB ghi: khi lệnh nhảy thật\nBTB xóa: lệnh thường bị đoán nhảy", "gry")
    d.box(530, 460, 190, 80, "Tầng ID", "JAL chưa có trong BTB?", "wht")
    d.box(760, 460, 215, 80, "Tầng EX kiểm tra", "PC kế tiếp thật ≠ PC đoán?", "wht")
    d.line([(720, 500), (760, 500)])
    d.line([(867, 295), (867, 460)], label="PC đoán đi kèm lệnh", lpos=(867, 375))
    d.line([(790, 460), (790, 425), (340, 425), (340, 400)], kind="upd", dashed=True,
           label="cập nhật BHT, BTB khi lệnh rời EX", lpos=(565, 425))
    # sửa sai
    d.line([(625, 540), (625, 562), (95, 562), (95, 270)], kind="ctl",
           label="ID: nạp PC + imm, mất 1 chu kỳ", lpos=(360, 562))
    d.line([(867, 540), (867, 590), (55, 590), (55, 270)], kind="ctl",
           label="EX đoán sai: hủy 2 lệnh ở IF, ID, nạp PC đúng – mất 2 chu kỳ", lpos=(470, 590))
    return d


def uart_spi():
    d = Diagram("4. Ngoại vi UART và SPI", 1000, 600)
    for row, (name, eng1, eng2, gen, pins_out, pin_in) in enumerate([
        ("UART – địa chỉ 0x1000_0000", ("Bộ phát", "start, 8 bit, parity, stop"),
         ("Bộ thu", "lấy mẫu giữa bit (×16)"), ("Tạo tốc độ baud", "BAUD_DIV"), "TX", "RX"),
        ("SPI master – địa chỉ 0x1000_1000", ("Bộ dịch SPI", "mode 0 – 3\nMSB hoặc LSB trước"),
         None, ("Tạo SCLK", "CLK_DIV"), "SCLK, MOSI, CS", "MISO")]):
        y0 = 15 + row * 300
        d.box(10, y0, 980, 280, name, "", "box", group=True, fs=13)
        d.box(25, y0 + 45, 195, 190, "Thanh ghi", "DATA, STATUS, CTRL\nhệ số chia\nbật ngắt, cờ ngắt", "bus", fs=13)
        d.box(270, y0 + 50, 160, 55, "TX FIFO", "16 byte", "ctl")
        d.box(270, y0 + 175, 160, 55, "RX FIFO", "16 byte", "ctl")
        d.line([(220, y0 + 77), (270, y0 + 77)], label="ghi", lpos=(245, y0 + 62))
        d.line([(270, y0 + 202), (220, y0 + 202)], label="đọc", lpos=(245, y0 + 187))
        if eng2:
            d.box(480, y0 + 50, 250, 55, *eng1, "per")
            d.box(480, y0 + 175, 250, 55, *eng2, "per")
            d.box(530, y0 + 115, 150, 50, *gen, "gry", fs=12)
            d.line([(605, y0 + 115), (605, y0 + 105)])
            d.line([(605, y0 + 165), (605, y0 + 175)])
        else:
            d.box(480, y0 + 50, 250, 180, eng1[0], eng1[1] + "\nvừa phát vừa thu\n8 bit mỗi lần", "per")
            d.box(790, y0 + 115, 150, 50, *gen, "gry", fs=12)
            d.line([(790, y0 + 140), (730, y0 + 140)])
        d.line([(430, y0 + 77), (480, y0 + 77)])
        d.line([(480, y0 + 202), (430, y0 + 202)])
        d.line([(730, y0 + 77), (970, y0 + 77)], label=pins_out, lpos=(865, y0 + 62))
        d.line([(970, y0 + 202), (730, y0 + 202)], label=pin_in, lpos=(865, y0 + 187))
        d.line([(120, y0 + 235), (120, y0 + 258), (970, y0 + 258)], kind="irq", dashed=True,
               label="ngắt tới INTC: FIFO đạt ngưỡng, truyền xong, lỗi", lpos=(560, y0 + 258))
    return d


def board():
    d = Diagram("5. Hệ thống trên board DE2", 960, 430)
    d.box(160, 15, 655, 300, "Board DE2 – FPGA Cyclone II EP2C35", "", "box", group=True, fs=13)
    d.box(20, 60, 120, 50, "Thạch anh", "50 MHz", "wht")
    d.box(190, 60, 150, 50, "PLL", "tạo clock 24 MHz", "tim")
    d.box(190, 170, 150, 50, "Nút KEY0", "reset", "wht")
    d.box(400, 50, 220, 245, "SoC RISC-V", "lõi RV32IMC\nRAM 32 KB (khối M4K)\nUART, SPI, TIMER\nGPIO, INTC\n\n"
                                            "chương trình nạp sẵn\ntrong RAM", "cpu", fs=14)
    rows = [("Công tắc SW", 50, "in"), ("LED, LED 7 đoạn", 115, "out"), ("Header JP1", 180, "both"),
            ("Cổng RS-232", 245, "both")]
    for t, y, dirn in rows:
        d.box(650, y, 145, 45, t, "", "wht", fs=12)
        if dirn == "in":
            d.line([(650, y + 22), (620, y + 22)])
        else:
            d.line([(620, y + 22), (650, y + 22)], both=(dirn == "both"))
    d.box(830, 172, 125, 60, "Flash SPI", "W25Qxx", "gry")
    d.box(830, 240, 125, 55, "Máy tính", "terminal UART", "gry")
    d.line([(795, 202), (830, 202)], both=True)
    d.line([(795, 267), (830, 267)], both=True)
    d.box(400, 350, 220, 60, "Máy tính – Quartus II", "biên dịch, nạp qua JTAG", "gry")
    d.line([(140, 85), (190, 85)])
    d.line([(340, 85), (400, 85)], label="24 MHz", lpos=(370, 72))
    d.line([(340, 195), (400, 195)])
    d.line([(510, 350), (510, 295)], label="cấu hình FPGA", lpos=(570, 330))
    return d


def flow():
    d = Diagram("6. Quy trình thiết kế", 760, 665)
    steps = [("Đặc tả", "chức năng, bản đồ bộ nhớ, thanh ghi", "gry"),
             ("Thiết kế kiến trúc", "sơ đồ khối SoC, pipeline, bus", "cpu"),
             ("Viết RTL bằng SystemVerilog", "tăng dần: single-cycle → pipeline → M, C\n→ dự đoán rẽ nhánh → ngoại vi",
              "mem"),
             ("Xác minh", "testbench từng khối, riscv-tests, so với Spike,\nchương trình C trên SoC", "ctl"),
             ("Đánh giá hiệu năng", "CPI, độ chính xác dự đoán, kích thước mã", "tim"),
             ("Tổng hợp logic", "diện tích, tần số tối đa, đường găng", "tim"),
             ("Hiện thực", "FPGA DE2 (Quartus II), layout ASIC (OpenLane)", "per")]
    y = 15
    ys = []
    for t, s, c in steps:
        h = 75 if "\n" in s else 62
        d.box(150, y, 420, h, t, s, c, fs=14)
        ys.append((y, h))
        y += h + 28
    for (y1, h1), (y2, h2) in zip(ys, ys[1:]):
        d.line([(360, y1 + h1), (360, y2)])
    (yx, hx), (yr, hr) = ys[3], ys[2]
    d.line([(570, yx + hx / 2), (640, yx + hx / 2), (640, yr + hr / 2), (570, yr + hr / 2)], kind="ctl",
           label="có lỗi: sửa RTL", lpos=(660, yx - 5))
    (yp, hp) = ys[5]
    d.line([(150, yp + hp / 2), (90, yp + hp / 2), (90, ys[1][0] + ys[1][1] / 2), (150, ys[1][0] + ys[1][1] / 2)],
           kind="ctl", label="chưa đạt", lpos=(90, (yp + ys[1][0]) / 2 + 40))
    return d


def verify():
    d = Diagram("7. Luồng xác minh", 1000, 400)
    d.box(10, 25, 220, 75, "Chương trình", "riscv-tests, C, benchmark", "gry")
    d.box(10, 160, 220, 65, "RISC-V GCC", "biên dịch ra file nhị phân", "gry")
    d.box(300, 125, 260, 130, "Mô phỏng RTL", "Verilator\nSoC + mô hình UART,\nflash SPI (BFM)", "mem", fs=14)
    d.box(300, 15, 260, 75, "Spike", "mô hình chuẩn RISC-V", "tim")
    d.box(300, 295, 260, 70, "Testbench từng khối", "14 testbench tự kiểm tra", "mem")
    d.box(615, 55, 220, 75, "So sánh từng lệnh", "PC, mã lệnh, kết quả", "ctl")
    d.box(615, 185, 220, 75, "Kiểm tra đầu ra", "UART, mã thoát, bus", "ctl")
    d.box(875, 150, 115, 75, "ĐẠT /\nKHÔNG ĐẠT", "", "per", fs=12)
    d.line([(120, 100), (120, 160)])
    d.line([(230, 192), (300, 192)])
    d.line([(265, 192), (265, 52), (300, 52)])
    d.line([(560, 52), (588, 52), (588, 80), (615, 80)])
    d.line([(560, 160), (588, 160), (588, 105), (615, 105)])
    d.line([(560, 222), (615, 222)])
    d.line([(560, 330), (932, 330), (932, 225)])
    d.line([(835, 92), (932, 92), (932, 150)])
    d.line([(835, 222), (875, 222)])
    return d


def datapath_2hang():
    d = Diagram("8. Đường dữ liệu của lõi", 940, 900)
    # ---- khung các tầng: hàng trên IF, ID; hàng dưới EX, MEM, WB
    for x, y, w, h, t in [(44, 30, 328, 290, "IF – Nạp lệnh"), (400, 30, 530, 290, "ID – Giải mã"),
                          (66, 470, 380, 270, "EX – Thực thi"), (474, 470, 210, 270, "MEM – Bộ nhớ"),
                          (712, 470, 218, 270, "WB – Ghi kết quả")]:
        d.box(x, y, w, h, t, "", "box", group=True, fs=13)
    for x, y, t in [(378, 30, "IF/ID"), (44, 470, "ID/EX"), (452, 470, "EX/MEM"), (690, 470, "MEM/WB")]:
        d.box(x, y, 16, 290 if y == 30 else 270, t, "", "ctl", rot=True, fs=11)

    # ---- IF
    d.box(58, 70, 44, 200, "Mux\nPC", "", "wht", fs=12)
    d.box(130, 80, 100, 46, "PC", "", "wht", fs=13)
    d.box(248, 80, 112, 46, "Bộ nhớ lệnh", "", "mem", fs=12)
    d.box(130, 150, 70, 40, "PC + 2/4", "", "wht", fs=11)
    d.box(130, 220, 200, 54, "BHT + BTB", "đoán rẽ nhánh", "tim", fs=12)
    d.line([(102, 103), (130, 103)])
    d.line([(230, 103), (248, 103)])
    d.line([(150, 126), (150, 150)])
    d.line([(215, 126), (215, 220)])
    d.line([(130, 170), (102, 170)])
    d.line([(130, 247), (102, 247)])
    d.line([(360, 103), (378, 103)])

    # ---- ID
    d.box(416, 66, 130, 50, "Giải nén lệnh C", "16 → 32 bit", "wht", fs=12)
    d.box(416, 150, 130, 50, "Giải mã lệnh", "", "wht", fs=12)
    d.box(416, 235, 130, 50, "Tạo hằng số", "", "wht", fs=12)
    d.box(600, 66, 150, 174, "Tệp\nthanh ghi", "32 × 32 bit", "mem", fs=13)
    d.line([(394, 91), (416, 91)])
    d.line([(481, 116), (481, 150)])
    d.line([(481, 200), (481, 235)])
    d.line([(546, 190), (600, 190)])
    d.line([(546, 160), (570, 160), (570, 50), (790, 50)], arrow=False)
    d.line([(750, 110), (790, 110)], arrow=False)
    d.line([(750, 210), (790, 210)], arrow=False)
    d.line([(546, 265), (790, 265)], arrow=False)
    d.line([(790, 50), (790, 335), (52, 335), (52, 470)])
    for y in (110, 210, 265):
        d.dot(790, y)

    # ---- EX
    d.box(80, 545, 96, 150, "Mux\nforwarding", "", "wht", fs=12)
    d.box(204, 555, 44, 50, "Mux", "", "wht", fs=12)
    d.box(204, 635, 44, 50, "Mux", "", "wht", fs=12)
    d.box(290, 555, 84, 130, "ALU", "", "wht", fs=14)
    d.box(230, 498, 200, 40, "Nhánh", "so sánh, tính đích", "wht", fs=12)
    d.box(280, 698, 100, 30, "Nhân / chia", "", "wht", fs=11)
    d.box(396, 555, 40, 170, "Mux", "", "wht", fs=12)
    d.line([(60, 575), (80, 575)])
    d.line([(60, 655), (80, 655)])
    d.line([(176, 580), (204, 580)])
    d.line([(176, 660), (204, 660)])
    d.line([(248, 580), (290, 580)])
    d.line([(248, 660), (290, 660)])
    d.line([(60, 530), (226, 530), (226, 555)], label="PC", lpos=(120, 530))
    d.line([(60, 740 - 12), (226, 740 - 12), (226, 685)], label="hằng số", lpos=(195, 728))
    d.line([(150, 545), (150, 510), (230, 510)])
    d.line([(160, 695), (160, 713), (280, 713)])
    d.line([(374, 620), (396, 620)])
    d.line([(380, 713), (396, 713)])
    d.line([(416, 538), (416, 555)])
    d.line([(436, 640), (452, 640)])

    # ---- MEM
    d.box(490, 500, 130, 56, "CSR", "ngắt, ngoại lệ", "ctl", fs=12)
    d.box(490, 580, 130, 70, "Load / store", "RAM, ngoại vi", "wht", fs=12)
    d.box(638, 500, 36, 220, "Mux", "", "wht", fs=12)
    d.line([(468, 528), (490, 528)])
    d.line([(468, 605), (490, 605)])
    d.line([(468, 632), (490, 632)])
    d.line([(620, 528), (638, 528)])
    d.line([(620, 615), (638, 615)])
    d.line([(468, 712), (638, 712)])
    d.line([(674, 610), (690, 610)])

    # ---- WB
    d.box(728, 560, 186, 70, "Ghi kết quả", "vào tệp thanh ghi", "wht", fs=12)
    d.box(728, 660, 186, 56, "Bộ đếm", "hiệu năng", "wht", fs=12)
    d.line([(706, 595), (728, 595)])
    d.line([(706, 688), (728, 688)])
    d.line([(905, 560), (905, 365), (675, 365), (675, 240)])

    # ---- đổi hướng PC và cập nhật bộ dự đoán
    d.line([(618, 500), (618, 380), (92, 380), (92, 270)], kind="ctl", label="trap, ngắt", lpos=(470, 380))
    d.line([(250, 498), (250, 400), (68, 400), (68, 270)], kind="ctl", label="sửa PC khi đoán sai",
           lpos=(160, 400))
    d.line([(420, 498), (420, 360), (300, 360), (300, 274)], kind="upd", dashed=True,
           label="cập nhật BHT, BTB", lpos=(360, 360))
    # ---- forwarding
    d.line([(460, 740), (460, 765), (126, 765), (126, 695)], kind="fwd", dashed=True, label="forwarding",
           lpos=(300, 765))
    d.line([(698, 740), (698, 790), (100, 790), (100, 695)], kind="fwd", dashed=True, label="forwarding",
           lpos=(400, 790))
    d.box(44, 820, 886, 66, "Khối xử lý xung đột (hazard unit)",
          "dừng (stall) khi load-use, nhân/chia chưa xong, chờ bus; hủy (flush) lệnh khi sai dự đoán hoặc trap",
          "gry", fs=13)
    return d


def datapath():
    d = Diagram("8. Đường dữ liệu của lõi", 1560, 755)
    top, bot = 55, 580
    gh = bot - top
    for x, w, t in [(10, 290, "IF – Nạp lệnh"), (332, 320, "ID – Giải mã"), (684, 380, "EX – Thực thi"),
                    (1096, 230, "MEM – Bộ nhớ"), (1358, 190, "WB – Ghi kết quả")]:
        d.box(x, top, w, gh, t, "", "box", group=True, fs=13)
    for x, t in [(306, "IF/ID"), (658, "ID/EX"), (1070, "EX/MEM"), (1332, "MEM/WB")]:
        d.box(x, top, 20, gh, t, "", "ctl", rot=True, fs=11)

    # ---- IF
    d.box(40, 150, 44, 230, "Mux\nPC", "", "wht", fs=12)
    d.box(96, 215, 64, 50, "PC", "", "wht", fs=13)
    d.box(96, 100, 190, 48, "BHT + BTB", "đoán rẽ nhánh", "tim", fs=12)
    d.box(96, 335, 90, 44, "PC + 2/4", "", "wht", fs=12)
    d.box(180, 215, 110, 50, "Bộ nhớ lệnh", "", "mem", fs=12)
    d.line([(160, 240), (180, 240)])
    d.line([(128, 215), (128, 148)])
    d.line([(128, 265), (128, 335)])
    d.line([(96, 124), (62, 124), (62, 150)])
    d.line([(96, 357), (84, 357)])
    d.line([(84, 240), (96, 240)])
    d.line([(290, 240), (306, 240)])

    # ---- ID
    d.box(350, 100, 140, 56, "Giải nén lệnh C", "16 → 32 bit", "wht", fs=12)
    d.box(350, 185, 140, 60, "Giải mã lệnh", "", "wht", fs=12)
    d.box(350, 290, 140, 50, "Tạo hằng số", "", "wht", fs=12)
    d.box(520, 100, 120, 240, "Tệp\nthanh ghi", "32 × 32 bit", "mem", fs=13)
    d.line([(326, 128), (350, 128)])
    d.line([(420, 156), (420, 185)])
    d.line([(420, 245), (420, 290)])
    d.line([(490, 215), (520, 215)])
    d.line([(640, 150), (658, 150)])
    d.line([(640, 260), (658, 260)])
    d.line([(490, 315), (500, 315), (500, 340), (658, 340)])
    d.line([(350, 215), (338, 215), (338, 520), (658, 520)], label="điều khiển", lpos=(500, 520))

    # ---- EX
    d.box(700, 150, 100, 190, "Mux\nforwarding", "", "wht", fs=12)
    d.line([(678, 180), (700, 180)])
    d.line([(678, 300), (700, 300)])
    d.box(824, 150, 44, 60, "Mux", "", "wht", fs=12)
    d.box(824, 270, 44, 60, "Mux", "", "wht", fs=12)
    d.box(900, 170, 98, 160, "ALU", "", "wht", fs=14)
    d.box(900, 100, 140, 52, "Nhánh", "so sánh, tính đích", "wht", fs=12)
    d.box(900, 355, 98, 46, "Nhân / chia", "", "wht", fs=12)
    d.box(1016, 200, 36, 130, "Mux", "", "wht", fs=12)
    d.line([(800, 180), (824, 180)])
    d.line([(800, 300), (824, 300)])
    d.line([(868, 180), (900, 180)])
    d.line([(868, 300), (900, 300)])
    d.line([(812, 180), (812, 126), (900, 126)])
    d.line([(812, 300), (812, 378), (900, 378)])
    d.line([(678, 98), (846, 98), (846, 150)], label="PC", lpos=(760, 98))
    d.line([(678, 460), (846, 460), (846, 330)], label="hằng số", lpos=(750, 460))
    d.line([(998, 250), (1016, 250)])
    d.line([(998, 378), (1034, 378), (1034, 330)])
    d.line([(1034, 152), (1034, 200)])
    d.line([(1052, 265), (1070, 265)])
    d.line([(812, 300), (812, 430), (1070, 430)], label="dữ liệu store", lpos=(950, 430))

    # ---- MEM
    d.box(1110, 115, 110, 70, "CSR", "ngắt, ngoại lệ", "ctl", fs=12)
    d.box(1110, 230, 110, 80, "Load / store", "RAM, ngoại vi", "wht", fs=12)
    d.box(1260, 130, 40, 200, "Mux", "", "wht", fs=12)
    d.line([(1090, 150), (1110, 150)])
    d.line([(1090, 255), (1110, 255)])
    d.line([(1090, 292), (1110, 292)])
    d.line([(1220, 150), (1260, 150)])
    d.line([(1220, 270), (1260, 270)])
    d.line([(1090, 420), (1280, 420), (1280, 330)])
    d.line([(1300, 230), (1332, 230)])

    # ---- WB
    d.box(1372, 190, 160, 70, "Ghi kết quả", "vào tệp thanh ghi", "wht", fs=12)
    d.box(1372, 105, 160, 60, "Bộ đếm", "hiệu năng", "wht", fs=12)
    d.line([(1352, 225), (1372, 225)])
    d.line([(1352, 135), (1372, 135)])

    d.line([(1452, 260), (1452, 640), (580, 640), (580, 340)], label="ghi kết quả vào tệp thanh ghi",
           lpos=(1000, 640))
    d.line([(1080, 580), (1080, 600), (745, 600), (745, 340)], kind="fwd", dashed=True, label="forwarding",
           lpos=(900, 600))
    d.line([(1342, 580), (1342, 620), (715, 620), (715, 340)], kind="fwd", dashed=True, label="forwarding",
           lpos=(1200, 620))
    d.line([(970, 100), (970, 30), (24, 30), (24, 200), (40, 200)], kind="ctl", label="sửa PC khi đoán sai",
           lpos=(560, 30))
    d.line([(1165, 115), (1165, 10), (14, 10), (14, 235), (40, 235)], kind="ctl",
           label="trap, ngắt: nhảy tới trình xử lý", lpos=(560, 10))
    d.line([(940, 100), (940, 49), (180, 49), (180, 100)], kind="upd", dashed=True, label="cập nhật BHT, BTB",
           lpos=(560, 49))
    d.box(10, 675, 1540, 70, "Khối xử lý xung đột (hazard unit)",
          "dừng (stall) khi load-use, nhân/chia chưa xong, chờ bus; hủy (flush) lệnh khi sai dự đoán hoặc trap",
          "gry", fs=13)
    return d


def main():
    os.makedirs(PNG_DIR, exist_ok=True)
    ds = [("soc", soc()), ("pipeline", pipeline()), ("du_doan_re_nhanh", predictor()), ("uart_spi", uart_spi()),
          ("board_de2", board()), ("quy_trinh", flow()), ("xac_minh", verify()), ("datapath", datapath())]
    pages = []
    for i, (key, d) in enumerate(ds, 1):
        d.png(os.path.join(PNG_DIR, f"so_do_khoi_{i}_{key}.png"))
        pages.append(d.drawio(f"s{i}"))
    with open(os.path.join(OUT_DIR, "so_do_khoi.drawio"), "w", encoding="utf-8") as f:
        f.write('<mxfile host="drawio" version="24.7.17">' + "".join(pages) + "</mxfile>\n")
    print("ok:", ", ".join(k for k, _ in ds))


if __name__ == "__main__":
    main()
