import os
import struct
import zlib

W, H = 1024, 1024


class Canvas:
    def __init__(self, color):
        self.buf = bytearray(bytes(color) * (W * H))

    def put(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, min(x0, x1)), min(W, max(x0, x1))
        y0, y1 = max(0, min(y0, y1)), min(H, max(y0, y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def ellipse(self, x0, y0, x1, y1, color):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
        for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            span = rx * (1 - dy * dy) ** 0.5
            self.rect(int(cx - span), y, int(cx + span) + 1, y + 1, color)

    def disc(self, cx, cy, r, color):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, color)

    def poly(self, points, color):
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            for i, (x1, y1) in enumerate(points):
                x2, y2 = points[(i + 1) % len(points)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                self.rect(a, y, b + 1, y + 1, color)

    def save(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw.extend(self.buf[y * stride:(y + 1) * stride])

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as handle:
            handle.write(png)


def draw():
    c = Canvas((214, 168, 112))
    # wall, baseboard, floor
    c.rect(0, 0, W, 418, (236, 198, 140))
    c.rect(0, 418, W, 442, (156, 98, 62))
    c.rect(0, 442, W, H, (168, 112, 70))
    for y in range(460, H, 28):
        c.rect(0, y, W, y + 2, (150, 98, 60))
    # high window and a hard noon shaft
    c.rect(64, 42, 268, 268, (92, 62, 40))
    c.rect(78, 56, 254, 254, (255, 226, 140))
    c.rect(92, 70, 240, 240, (255, 244, 198))
    c.rect(158, 70, 174, 240, (92, 62, 40))
    c.rect(92, 148, 240, 164, (92, 62, 40))
    c.poly([(240, 254), (268, 254), (520, 700), (430, 700)], (255, 220, 150))
    # rug with a worn duel lane
    c.ellipse(70, 500, 960, 930, (108, 40, 36))
    c.ellipse(110, 535, 920, 895, (158, 54, 44))
    c.ellipse(170, 580, 860, 855, (188, 78, 52))
    c.ellipse(300, 640, 730, 820, (168, 64, 46))
    # shadows
    c.ellipse(210, 735, 500, 790, (92, 52, 36))
    c.ellipse(620, 742, 830, 792, (92, 52, 36))
    # robot vacuum, low and round, facing right
    c.disc(350, 640, 168, (34, 36, 42))
    c.disc(350, 640, 150, (58, 64, 74))
    c.disc(350, 640, 118, (78, 86, 98))
    c.ellipse(318, 500, 382, 548, (28, 30, 36))
    c.disc(350, 522, 16, (90, 210, 170))
    c.disc(318, 600, 18, (244, 240, 228))
    c.disc(382, 600, 18, (244, 240, 228))
    c.disc(324, 604, 8, (22, 22, 26))
    c.disc(388, 604, 8, (22, 22, 26))
    c.ellipse(300, 690, 400, 730, (28, 30, 34))
    # side brush drawn like a hand over a holster
    c.ellipse(470, 668, 545, 712, (46, 40, 36))
    for i, ang in enumerate((-28, -12, 4, 20, 36)):
        x = 508 + int(ang * 0.7)
        c.poly([(500, 688), (x + 18, 640 + i * 4), (x + 28, 648 + i * 4), (512, 696)], (214, 176, 92))
    # dust kicked up between the rivals
    for cx, cy, r in ((545, 700, 16), (575, 678, 22), (610, 708, 14), (590, 730, 12), (630, 690, 10)):
        c.disc(cx, cy, r, (214, 186, 140))
        c.disc(cx - 4, cy - 4, max(4, r // 3), (236, 214, 176))
    # one stubborn sock, standing its ground
    c.poly([(690, 500), (760, 492), (772, 690), (700, 700)], (244, 236, 222))
    c.ellipse(688, 470, 768, 530, (244, 236, 222))
    c.rect(694, 500, 766, 548, (188, 52, 48))
    c.rect(702, 512, 758, 524, (244, 220, 210))
    c.ellipse(668, 668, 820, 760, (244, 236, 222))
    c.ellipse(790, 690, 848, 748, (232, 220, 204))
    c.ellipse(700, 700, 790, 748, (214, 196, 176))
    # sock leans in, toe cocked toward the vacuum
    c.poly([(700, 690), (668, 640), (700, 628), (724, 686)], (244, 236, 222))
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
