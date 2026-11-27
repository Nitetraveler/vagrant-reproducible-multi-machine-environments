#!/usr/bin/env python3
from pathlib import Path
from collections import Counter
from html import escape
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/graphics"
OUT.mkdir(parents=True, exist_ok=True)

def text(x, y, value, size=20, color="#0f172a"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" '
        f'fill="{color}">{escape(str(value))}</text>'
    )

def rect(x, y, w, h, color):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        f'rx="8" fill="{color}"/>'
    )

def line(x1, y1, x2, y2):
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        'stroke="#64748b" stroke-width="3"/>'
    )

def node(x, y, name, detail, color):
    return (
        rect(x, y, 280, 76, color)
        + text(x+15, y+30, name, 21, "#ffffff")
        + text(x+15, y+55, detail, 16, "#ffffff")
    )

def save(name, body, height):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="1000" height="{height}" '
        f'viewBox="0 0 1000 {height}">'
        f'<rect width="1000" height="{height}" fill="#f8fafc"/>'
        f'<g font-family="Arial, sans-serif">{body}</g></svg>'
    )
    path = OUT / name
    path.write_text(svg)
    ET.parse(path)
    print(f"PASS: Generated and validated {path.name}")

# Infrastructure architecture
s = text(35, 45, "Vagrant Infrastructure Architecture", 30)
s += text(35, 78, "Author: Tariq Hussain | Ubuntu 24.04 | Docker", 18)
s += node(360, 105, "Nginx load balancer", "127.0.0.1:8090", "#334155")
s += line(500, 181, 500, 205)
s += line(190, 205, 810, 205)
s += line(190, 205, 190, 230)
s += line(810, 205, 810, 230)
s += node(50, 230, "app1 - Blue", "192.168.60.11 | v3.0", "#2563eb")
s += node(670, 230, "app2 - Green", "192.168.60.12 | v3.0", "#15803d")
s += text(360, 260, "Private network", 19)
s += text(360, 285, "192.168.60.0/24", 17)
s += node(50, 350, "Web server", "127.0.0.1:8080", "#475569")
s += node(360, 350, "Troubleshooting", "127.0.0.1:8095", "#475569")
s += node(670, 350, "HTTP box catalog", "127.0.0.1:8200", "#475569")
s += node(50, 465, "Fleet tools", "192.168.70.20 | Box 1.1.0", "#0f766e")
s += node(670, 465, "Fleet legacy", "192.168.70.21 | Box 1.0.0", "#0f766e")
s += text(360, 495, "YAML-driven fleet", 19)
s += text(360, 520, "192.168.70.0/24", 17)
s += text(35, 590, "8 running containers verified", 22, "#15803d")
save("architecture.svg", s, 630)

# Measured availability
statuses = (ROOT / "cluster/status.txt").read_text().splitlines()
total = len(statuses)
success = statuses.count("200")
failed = total - success

assert total >= 200 and failed == 0

s = text(35, 45, "Zero-Downtime Rolling Upgrade", 30)
s += text(35, 80, "Author: Tariq Hussain | Actual execution evidence", 18)
s += text(50, 150, f"{total} requests", 38)
s += text(450, 150, f"{success/total:.0%} success", 38, "#15803d")
s += rect(50, 190, 900, 65, "#e2e8f0")
s += rect(50, 190, 900*success/total, 65, "#15803d")
s += text(75, 232, f"HTTP 200: {success}", 26, "#ffffff")
s += text(50, 310, f"Failed requests: {failed}", 25, "#15803d")
s += text(50, 350, "Source: cluster/status.txt", 16)
save("availability.svg", s, 400)

# Actual failover measurements
s = text(35, 45, "Load Balancing and Failover", 30)
s += text(35, 80, "Author: Tariq Hussain | Measured backend responses", 18)
s += rect(50, 105, 22, 22, "#2563eb")
s += text(82, 123, "app1", 18)
s += rect(180, 105, 22, 22, "#15803d")
s += text(212, 123, "app2", 18)

datasets = [
    ("Normal operation", "task4-round-robin.jsonl"),
    ("app2 halted", "task4-failover.jsonl"),
    ("app2 recovered", "task4-recovery.jsonl"),
]

for i, (label, filename) in enumerate(datasets):
    rows = [
        json.loads(row)
        for row in (ROOT / "evidence" / filename).read_text().splitlines()
        if row.strip()
    ]
    counts = Counter(row["node"] for row in rows)
    n = len(rows)
    y = 165 + i*115
    a = 900*counts["app1"]/n
    b = 900*counts["app2"]/n

    s += text(50, y, f"{label}: {n} responses", 21)

    if a:
        s += rect(50, y+15, a, 38, "#2563eb")
    if b:
        s += rect(50+a, y+15, b, 38, "#15803d")

    s += text(
        50, y+78,
        f"app1: {counts['app1']} | app2: {counts['app2']}",
        18
    )

    print(f"{label}: {dict(counts)}")

save("failover.svg", s, 530)
