#!/usr/bin/env python3
"""Dependency-free, deterministic rendering of the committed Palmer sample."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import struct
import zlib
from pathlib import Path
from xml.sax.saxutils import escape


WIDTH, HEIGHT = 960, 720
PLOT = (130, 80, 880, 600)  # left, top, right, bottom
BLUE = (31, 119, 180)
BLACK = (35, 35, 35)
GRID = (210, 215, 220)
WHITE = (255, 255, 255)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [{"bill_length_mm": float(row["bill_length_mm"]), "body_mass_g": float(row["body_mass_g"]), "source_row_id": row["source_row_id"]} for row in rows]


def scale(rows: list[dict]):
    xs = [row["bill_length_mm"] for row in rows]
    ys = [row["body_mass_g"] for row in rows]
    xmin, xmax = min(xs) - 0.3, max(xs) + 0.3
    ymin, ymax = min(ys) - 75, max(ys) + 75
    left, top, right, bottom = PLOT
    def point(row):
        x = left + (row["bill_length_mm"] - xmin) / (xmax - xmin) * (right - left)
        y = bottom - (row["body_mass_g"] - ymin) / (ymax - ymin) * (bottom - top)
        return round(x, 2), round(y, 2)
    return xmin, xmax, ymin, ymax, point


def svg(rows: list[dict], spec: dict) -> str:
    xmin, xmax, ymin, ymax, point = scale(rows)
    left, top, right, bottom = PLOT
    content = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
               f'<title id="title">{escape(spec["figure_id"])}</title>', f'<desc id="desc">{escape(spec["accessibility_text"])}</desc>',
               f'<rect width="{WIDTH}" height="{HEIGHT}" fill="white"/>',
               '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#232323}.grid{stroke:#d2d7dc;stroke-width:1}.axis{stroke:#232323;stroke-width:2}.point{fill:#1f77b4;stroke:#ffffff;stroke-width:2}</style>']
    for n in range(5):
        x = left + n * (right - left) / 4
        y = top + n * (bottom - top) / 4
        content.extend([f'<line class="grid" x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bottom}"/>', f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}"/>'])
        content.append(f'<text x="{x:.1f}" y="630" text-anchor="middle" font-size="18">{xmin + n*(xmax-xmin)/4:.1f}</text>')
        content.append(f'<text x="112" y="{y+6:.1f}" text-anchor="end" font-size="18">{ymax - n*(ymax-ymin)/4:.0f}</text>')
    content.extend([f'<line class="axis" x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}"/>', f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{bottom}"/>',
                    '<text x="505" y="680" text-anchor="middle" font-size="22">Bill length (mm)</text>', '<text x="32" y="350" text-anchor="middle" font-size="22" transform="rotate(-90 32 350)">Body mass (g)</text>',
                    '<text x="130" y="42" font-size="24" font-weight="bold">Fixed five-row Adelie demonstration subset (n=5)</text>'])
    for row in rows:
        x, y = point(row)
        content.append(f'<circle class="point" cx="{x}" cy="{y}" r="8"><title>Source row {escape(row["source_row_id"])}</title></circle>')
    content.append('</svg>')
    return "\n".join(content)


def canvas():
    return bytearray(WHITE * (WIDTH * HEIGHT))


def pixel(buf: bytearray, x: int, y: int, color: tuple[int, int, int]):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        index = (y * WIDTH + x) * 3
        buf[index:index + 3] = bytes(color)


def line(buf, x0, y0, x1, y1, color):
    steps = max(abs(x1 - x0), abs(y1 - y0)) or 1
    for i in range(steps + 1):
        pixel(buf, round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps), color)


def circle(buf, cx, cy, radius, color):
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2:
                pixel(buf, x, y, color)


def raster(rows: list[dict]) -> bytes:
    buf = canvas()
    _, _, _, _, point = scale(rows)
    left, top, right, bottom = PLOT
    for n in range(5):
        x = round(left + n * (right - left) / 4)
        y = round(top + n * (bottom - top) / 4)
        line(buf, x, top, x, bottom, GRID)
        line(buf, left, y, right, y, GRID)
    line(buf, left, bottom, right, bottom, BLACK)
    line(buf, left, top, left, bottom, BLACK)
    for row in rows:
        x, y = point(row)
        circle(buf, round(x), round(y), 8, BLUE)
    return bytes(buf)


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)


def write_png(path: Path, pixels: bytes):
    rows = b"".join(b"\x00" + pixels[y * WIDTH * 3:(y + 1) * WIDTH * 3] for y in range(HEIGHT))
    payload = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)) + png_chunk(b"pHYs", struct.pack(">IIB", 11811, 11811, 1)) + png_chunk(b"IDAT", zlib.compress(rows, 9)) + png_chunk(b"IEND", b"")
    path.write_bytes(payload)


def write_tiff(path: Path, pixels: bytes):
    count, ifd_offset = 12, 8
    extras_offset = ifd_offset + 2 + count * 12 + 4
    bits_offset, xres_offset, yres_offset = extras_offset, extras_offset + 6, extras_offset + 14
    data_offset = extras_offset + 22
    def short(value): return struct.pack(">H", value) + b"\x00\x00"
    def entry(tag, typ, amount, value): return struct.pack(">HHI", tag, typ, amount) + value
    entries = [
        entry(256, 4, 1, struct.pack(">I", WIDTH)), entry(257, 4, 1, struct.pack(">I", HEIGHT)), entry(258, 3, 3, struct.pack(">I", bits_offset)),
        entry(259, 3, 1, short(1)), entry(262, 3, 1, short(2)), entry(273, 4, 1, struct.pack(">I", data_offset)),
        entry(277, 3, 1, short(3)), entry(278, 4, 1, struct.pack(">I", HEIGHT)), entry(279, 4, 1, struct.pack(">I", len(pixels))),
        entry(282, 5, 1, struct.pack(">I", xres_offset)), entry(283, 5, 1, struct.pack(">I", yres_offset)), entry(296, 3, 1, short(2)),
    ]
    payload = b"MM\x00*\x00\x00\x00\x08" + struct.pack(">H", count) + b"".join(entries) + b"\x00\x00\x00\x00" + struct.pack(">HHH", 8, 8, 8) + struct.pack(">II", 300, 1) + struct.pack(">II", 300, 1) + pixels
    path.write_bytes(payload)


def write_pdf(path: Path, rows: list[dict], spec: dict):
    _, _, _, _, point = scale(rows)
    left, top, right, bottom = PLOT
    def pxy(x, y): return x * 0.64, (HEIGHT - y) * 0.64
    commands = ["0.14 0.14 0.14 RG 1.5 w", f"{pxy(left,bottom)[0]:.1f} {pxy(left,bottom)[1]:.1f} m {pxy(right,bottom)[0]:.1f} {pxy(right,bottom)[1]:.1f} l S", f"{pxy(left,bottom)[0]:.1f} {pxy(left,bottom)[1]:.1f} m {pxy(left,top)[0]:.1f} {pxy(left,top)[1]:.1f} l S", "0.12 0.47 0.71 rg"]
    for row in rows:
        x, y = point(row); px, py = pxy(x, y)
        commands.append(f"{px-4:.1f} {py-4:.1f} 8 8 re f")
    commands.extend(["0 g BT /F1 12 Tf 72 420 Td (Fixed five-row Adelie demonstration subset, n=5) Tj ET", "BT /F1 11 Tf 235 28 Td (Bill length (mm)) Tj ET", "BT /F1 11 Tf 18 220 Td (Body mass (g)) Tj ET"])
    stream = "\n".join(commands).encode("ascii")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>", b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 468] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>", b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"]
    out, offsets = bytearray(b"%PDF-1.4\n"), [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(out)); out.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(out); out.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]: out.extend(f"{offset:010d} 00000 n \n".encode())
    out.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    path.write_bytes(bytes(out))


def main() -> int:
    root = Path(__file__).resolve().parents[2] / "examples" / "palmer-penguins"
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=root / "input_subset.csv")
    parser.add_argument("--spec", type=Path, default=root / "visualization_spec.json")
    parser.add_argument("--profile", type=Path, default=root / "publication_figure_profile.json")
    parser.add_argument("--out", type=Path, default=root / "figures")
    args = parser.parse_args()
    rows, spec, profile, out = read_rows(args.input), json.loads(args.spec.read_text(encoding="utf-8")), json.loads(args.profile.read_text(encoding="utf-8")), args.out
    if (spec["input_sha256"] != sha256(args.input) or spec["profile_sha256"] != sha256(args.profile)
            or spec["project_id"] != profile["project_id"]):
        print("BLOCKED: project, input, or publication-profile hash binding failed")
        return 1
    if (spec["semantic_gate_status"] != "PASS" or spec["result_evidence_class"] not in {"measured", "documented"}
            or spec["result_verification_status"] != "verified"):
        print("BLOCKED: rendering requires a PASS semantic gate and verified measured/documented result")
        return 1
    out.mkdir(parents=True, exist_ok=True)
    pixels = raster(rows)
    (out / "palmer_adelie_scatter.svg").write_text(svg(rows, spec), encoding="utf-8")
    write_png(out / "palmer_adelie_scatter.png", pixels)
    write_tiff(out / "palmer_adelie_scatter.tiff", pixels)
    write_pdf(out / "palmer_adelie_scatter.pdf", rows, spec)
    artifacts = [{"path": name, "sha256": sha256(out / name), "bytes": (out / name).stat().st_size} for name in ("palmer_adelie_scatter.svg", "palmer_adelie_scatter.pdf", "palmer_adelie_scatter.tiff", "palmer_adelie_scatter.png")]
    lineage = {"schema_version": "data_lineage_manifest/v1", "project_id": spec["project_id"], "lineage_id": "palmer-adelie-five-row/v1", "input_sha256": sha256(args.input), "profile_sha256": sha256(args.profile), "input_artifacts": [{"path": "../input_subset.csv", "sha256": sha256(args.input)}], "transformations": ["parse five committed CSV rows", "map bill_length_mm to x", "map body_mass_g to y", "render formats with Python standard library"], "output_artifacts": artifacts, "status": "NOT_VERIFIED"}
    lineage_path = out / "data_lineage_manifest.json"
    lineage_path.write_text(json.dumps(lineage, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {"schema_version": "figure_manifest/v1", "project_id": spec["project_id"], "figure_id": spec["figure_id"], "input_sha256": sha256(args.input), "profile_sha256": sha256(args.profile), "visualization_spec": "../visualization_spec.json", "data_lineage": "data_lineage_manifest.json", "data_lineage_sha256": sha256(lineage_path), "formats": ["svg", "pdf", "tiff", "png"], "artifacts": artifacts, "status": "NOT_VERIFIED"}
    (out / "figure_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"NOT_VERIFIED: preview rendered {len(artifacts)} formats to {out}; use the isolated golden renderer and independent QA")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
