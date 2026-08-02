#!/usr/bin/env python3
"""reader-convert-test.py — Comprehensive synthetic test suite for reader-convert.py.

Creates DETAILED synthetic files for every supported format group,
runs the converter, and validates + previews the output.

Run via: ~/.claude/skills/reader/.venv/bin/python3 reader-convert-test.py
"""
from __future__ import annotations

import bz2
import gzip
import json
import lzma
import os
import plistlib
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

VENV_PYTHON = str(Path(__file__).parent.parent / ".venv" / "bin" / "python3")
CONVERTER = str(Path(__file__).parent / "reader-convert.py")
TEST_DIR = Path("/tmp/reader-test-data")

GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
BOLD = "\033[1m"
RESET = "\033[0m"

# ── Helpers ────────────────────────────────────────────────────────────────

def run_converter(path: Path) -> dict:
    r = subprocess.run(
        [VENV_PYTHON, CONVERTER, str(path)],
        capture_output=True, text=True, timeout=60,
    )
    if r.returncode != 0:
        return {"error": r.stderr.strip() or f"exit {r.returncode}"}
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"error": f"Bad JSON: {r.stdout[:100]}"}


def preview(result: dict, lines: int = 8) -> str:
    cpath = result.get("converted_path")
    if not cpath:
        return "(no converted path)"
    p = Path(cpath)
    if not p.exists():
        return "(converted file missing)"
    content = p.read_text(errors="replace")
    snippet = "\n".join(content.splitlines()[:lines])
    return snippet


# ── File creators: DETAILED synthetic content ─────────────────────────────

def create_docx(dest: Path) -> None:
    from docx import Document
    from docx.shared import Pt, RGBColor
    doc = Document()
    doc.add_heading("Annual Report 2024", level=1)
    doc.add_heading("Executive Summary", level=2)
    doc.add_paragraph(
        "This annual report covers the fiscal year 2024, highlighting key achievements, "
        "financial performance, and strategic initiatives undertaken by the organization. "
        "Overall revenue grew 23% year-over-year, driven by product expansion and new markets."
    )
    doc.add_heading("Financial Highlights", level=2)
    doc.add_paragraph("Total Revenue: $4.2M | Operating Profit: $1.1M | Net Margin: 26.2%")
    doc.add_heading("Quarterly Revenue Table", level=3)
    table = doc.add_table(rows=5, cols=4)
    headers = ["Quarter", "Revenue", "Expenses", "Net Profit"]
    data = [
        ("Q1 2024", "$950,000", "$620,000", "$330,000"),
        ("Q2 2024", "$1,100,000", "$710,000", "$390,000"),
        ("Q3 2024", "$980,000", "$650,000", "$330,000"),
        ("Q4 2024", "$1,170,000", "$740,000", "$430,000"),
    ]
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
    for r, row in enumerate(data, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    doc.add_heading("Team & Headcount", level=2)
    doc.add_paragraph("Engineering: 28 | Product: 12 | Sales: 18 | Operations: 9 | Total: 67")
    doc.add_heading("2025 Goals", level=2)
    for goal in ["Launch v3.0 platform", "Expand to APAC market", "Hire 20 engineers", "Achieve $6M ARR"]:
        doc.add_paragraph(f"• {goal}")
    doc.save(str(dest))


def create_xlsx(dest: Path) -> None:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = openpyxl.Workbook()

    # Sheet 1: Sales data
    ws1 = wb.active
    ws1.title = "Sales Data"
    headers = ["Month", "Region", "Product", "Units Sold", "Unit Price", "Revenue", "Cost", "Profit"]
    ws1.append(headers)
    regions = ["North", "South", "East", "West"]
    products = ["Widget Pro", "Gadget X", "Thingamajig 2000", "SuperTool"]
    import random; random.seed(42)
    for month in range(1, 13):
        for region in regions:
            prod = products[month % len(products)]
            units = random.randint(50, 300)
            price = round(random.uniform(9.99, 99.99), 2)
            revenue = round(units * price, 2)
            cost = round(revenue * 0.6, 2)
            profit = round(revenue - cost, 2)
            ws1.append([f"2024-{month:02d}", region, prod, units, price, revenue, cost, profit])

    # Sheet 2: Product catalog
    ws2 = wb.create_sheet("Product Catalog")
    ws2.append(["SKU", "Name", "Category", "Description", "Price", "Stock", "Active"])
    catalog = [
        ("WP-001", "Widget Pro", "Hardware", "Professional-grade widget", 49.99, 250, True),
        ("GX-002", "Gadget X", "Electronics", "Next-gen gadget with AI features", 89.99, 180, True),
        ("TG-003", "Thingamajig 2000", "Accessories", "Universal thingamajig adapter", 24.99, 500, True),
        ("ST-004", "SuperTool", "Software", "Productivity suite license", 199.99, 999, True),
        ("LG-005", "Legacy Gizmo", "Hardware", "Discontinued legacy model", 14.99, 12, False),
    ]
    for row in catalog:
        ws2.append(row)

    # Sheet 3: Summary stats
    ws3 = wb.create_sheet("Summary")
    ws3.append(["Metric", "Value", "YoY Change"])
    ws3.append(["Total Revenue", "$4,200,000", "+23%"])
    ws3.append(["Total Orders", "14,382", "+18%"])
    ws3.append(["Avg Order Value", "$291.96", "+4%"])
    ws3.append(["Active Customers", "3,241", "+31%"])

    wb.save(str(dest))


def create_pptx(dest: Path) -> None:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    prs = Presentation()

    slide_data = [
        ("Q4 2024 Business Review", "Presented by Leadership Team\nDecember 2024"),
        ("Revenue Performance", "Total Revenue: $1.17M\nGrowth vs Q3: +19.4%\nGrowth vs Q4 2023: +31.2%\nCustomers: 847 active"),
        ("Product Milestones", "✓ Launched v2.5 with AI features\n✓ Mobile app reached 50K downloads\n✓ API platform hit 1M daily calls\n✓ SOC 2 Type II certification achieved"),
        ("Team Updates", "Headcount grew from 52 to 67\nNew hires: 8 engineers, 4 sales, 3 ops\nEmployee NPS: 72 (up from 61)\nAttrition: 4.2% (industry avg: 12%)"),
        ("2025 Roadmap", "H1: v3.0 platform launch\nH1: APAC market entry\nH2: Enterprise tier rollout\nH2: Partnerships with 3 system integrators"),
        ("Thank You", "Questions & Discussion\nNext all-hands: January 15, 2025"),
    ]

    for title, body in slide_data:
        layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(layout)
        slide.shapes.title.text = title
        if len(slide.placeholders) > 1:
            slide.placeholders[1].text = body

    prs.save(str(dest))


def create_csv(dest: Path) -> None:
    rows = ["transaction_id,date,customer_id,customer_name,product,category,quantity,unit_price,total,payment_method,status"]
    data = [
        ("TXN-001", "2024-01-15", "C100", "Alice Johnson", "Widget Pro", "Hardware", 2, 49.99, 99.98, "Credit Card", "completed"),
        ("TXN-002", "2024-01-16", "C102", "Bob Smith", "Gadget X", "Electronics", 1, 89.99, 89.99, "PayPal", "completed"),
        ("TXN-003", "2024-01-17", "C103", "Carol White", "SuperTool", "Software", 3, 199.99, 599.97, "Invoice", "pending"),
        ("TXN-004", "2024-01-18", "C100", "Alice Johnson", "Thingamajig 2000", "Accessories", 5, 24.99, 124.95, "Credit Card", "completed"),
        ("TXN-005", "2024-01-19", "C104", "David Lee", "Widget Pro", "Hardware", 1, 49.99, 49.99, "Debit Card", "completed"),
        ("TXN-006", "2024-01-20", "C105", "Emma Davis", "Gadget X", "Electronics", 2, 89.99, 179.98, "Credit Card", "refunded"),
        ("TXN-007", "2024-01-21", "C106", "Frank Miller", "SuperTool", "Software", 1, 199.99, 199.99, "Invoice", "completed"),
        ("TXN-008", "2024-01-22", "C107", "Grace Wilson", "Widget Pro", "Hardware", 4, 49.99, 199.96, "PayPal", "completed"),
        ("TXN-009", "2024-01-23", "C108", "Henry Brown", "Thingamajig 2000", "Accessories", 2, 24.99, 49.98, "Credit Card", "completed"),
        ("TXN-010", "2024-01-24", "C102", "Bob Smith", "SuperTool", "Software", 1, 199.99, 199.99, "Invoice", "pending"),
    ]
    for row in data:
        rows.append(",".join(str(v) for v in row))
    dest.write_text("\n".join(rows))


def create_json(dest: Path) -> None:
    config = {
        "application": {
            "name": "MyService",
            "version": "3.1.4",
            "environment": "production",
            "debug": False,
        },
        "server": {
            "host": "0.0.0.0",
            "port": 8080,
            "workers": 4,
            "timeout_seconds": 30,
            "cors_origins": ["https://app.example.com", "https://admin.example.com"],
        },
        "database": {
            "primary": {"host": "db-primary.internal", "port": 5432, "name": "myservice_prod", "pool_size": 20},
            "replica": {"host": "db-replica.internal", "port": 5432, "name": "myservice_prod", "pool_size": 10},
        },
        "cache": {"backend": "redis", "host": "redis.internal", "port": 6379, "ttl_seconds": 3600},
        "auth": {
            "jwt_expiry_hours": 24,
            "refresh_token_days": 30,
            "allowed_providers": ["email", "google", "github"],
        },
        "features": {
            "ai_suggestions": True,
            "real_time_sync": True,
            "export_pdf": True,
            "legacy_api": False,
        },
        "monitoring": {
            "sentry_dsn": "https://example@sentry.io/12345",
            "metrics_endpoint": "/metrics",
            "health_check": "/health",
        },
    }
    dest.write_text(json.dumps(config, indent=2))


def create_yaml(dest: Path) -> None:
    dest.write_text("""\
# Kubernetes Deployment Configuration
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myservice
  namespace: production
  labels:
    app: myservice
    version: "3.1.4"
    team: platform
spec:
  replicas: 3
  selector:
    matchLabels:
      app: myservice
  template:
    metadata:
      labels:
        app: myservice
    spec:
      containers:
        - name: myservice
          image: registry.internal/myservice:3.1.4
          ports:
            - containerPort: 8080
          env:
            - name: DB_HOST
              valueFrom:
                secretKeyRef:
                  name: db-secret
                  key: host
            - name: REDIS_URL
              value: redis://redis.internal:6379
          resources:
            requests:
              memory: "256Mi"
              cpu: "250m"
            limits:
              memory: "512Mi"
              cpu: "500m"
          livenessProbe:
            httpGet:
              path: /health
              port: 8080
            initialDelaySeconds: 30
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /ready
              port: 8080
            initialDelaySeconds: 5
            periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: myservice-svc
  namespace: production
spec:
  selector:
    app: myservice
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8080
  type: ClusterIP
""")


def create_toml(dest: Path) -> None:
    dest.write_text("""\
[package]
name = "myservice"
version = "3.1.4"
description = "Core microservice for the platform"
authors = ["Platform Team <platform@example.com>"]
edition = "2021"
license = "MIT"

[dependencies]
axum = { version = "0.7", features = ["json", "tower-log"] }
tokio = { version = "1", features = ["full"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
sqlx = { version = "0.7", features = ["postgres", "runtime-tokio-native-tls"] }
redis = { version = "0.24", features = ["tokio-comp"] }
tracing = "0.1"
tracing-subscriber = { version = "0.3", features = ["json"] }
anyhow = "1"
uuid = { version = "1", features = ["v4", "serde"] }

[dev-dependencies]
tokio-test = "0.4"
mockall = "0.12"
wiremock = "0.6"

[profile.release]
opt-level = 3
lto = true
codegen-units = 1

[profile.dev]
debug = true
opt-level = 0

[[bin]]
name = "myservice"
path = "src/main.rs"
""")


def create_sqlite(dest: Path) -> None:
    if dest.exists():
        dest.unlink()
    conn = sqlite3.connect(str(dest))
    cur = conn.cursor()

    cur.execute("""CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL,
        full_name TEXT,
        role TEXT DEFAULT 'user',
        created_at TEXT,
        last_login TEXT,
        is_active INTEGER DEFAULT 1
    )""")
    users = [
        ("alice", "alice@example.com", "Alice Johnson", "admin", "2024-01-01", "2024-12-01"),
        ("bob", "bob@example.com", "Bob Smith", "user", "2024-02-15", "2024-11-28"),
        ("carol", "carol@example.com", "Carol White", "moderator", "2024-03-10", "2024-12-02"),
        ("david", "david@example.com", "David Lee", "user", "2024-04-20", "2024-11-30"),
        ("emma", "emma@example.com", "Emma Davis", "user", "2024-05-05", "2024-12-01"),
    ]
    cur.executemany("INSERT INTO users(username,email,full_name,role,created_at,last_login) VALUES(?,?,?,?,?,?)", users)

    cur.execute("""CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sku TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        category TEXT,
        price REAL,
        stock INTEGER DEFAULT 0,
        description TEXT
    )""")
    products = [
        ("WP-001", "Widget Pro", "Hardware", 49.99, 250, "Professional-grade widget for power users"),
        ("GX-002", "Gadget X", "Electronics", 89.99, 180, "Next-gen gadget with AI features and cloud sync"),
        ("TG-003", "Thingamajig 2000", "Accessories", 24.99, 500, "Universal adapter compatible with all platforms"),
        ("ST-004", "SuperTool", "Software", 199.99, 999, "Complete productivity suite with 50+ integrations"),
    ]
    cur.executemany("INSERT INTO products(sku,name,category,price,stock,description) VALUES(?,?,?,?,?,?)", products)

    cur.execute("""CREATE TABLE orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER REFERENCES users(id),
        product_id INTEGER REFERENCES products(id),
        quantity INTEGER,
        total_price REAL,
        order_date TEXT,
        status TEXT DEFAULT 'pending'
    )""")
    cur.executemany("INSERT INTO orders(user_id,product_id,quantity,total_price,order_date,status) VALUES(?,?,?,?,?,?)", [
        (1, 1, 2, 99.98, "2024-12-01", "completed"),
        (2, 2, 1, 89.99, "2024-12-01", "completed"),
        (3, 4, 1, 199.99, "2024-12-02", "pending"),
        (1, 3, 5, 124.95, "2024-12-02", "completed"),
        (4, 1, 3, 149.97, "2024-12-03", "processing"),
    ])

    conn.commit()
    conn.close()


def create_ipynb(dest: Path) -> None:
    nb = {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11.0"},
        },
        "cells": [
            {
                "cell_type": "markdown", "id": "md1",
                "source": ["# Data Analysis: Sales Performance 2024\n\n",
                           "This notebook analyzes the Q4 2024 sales data to identify trends and anomalies.\n\n",
                           "## Setup\n\nImport required libraries and configure display settings."],
                "metadata": {},
            },
            {
                "cell_type": "code", "id": "code1", "execution_count": 1,
                "source": ["import json\nimport math\nfrom collections import defaultdict\n\n",
                           "# Sales data\nmonthly_revenue = {\n",
                           "    'Jan': 320000, 'Feb': 285000, 'Mar': 410000,\n",
                           "    'Apr': 375000, 'May': 490000, 'Jun': 520000,\n",
                           "    'Jul': 445000, 'Aug': 510000, 'Sep': 480000,\n",
                           "    'Oct': 560000, 'Nov': 610000, 'Dec': 580000\n}\n\n",
                           "total = sum(monthly_revenue.values())\n",
                           "avg = total / len(monthly_revenue)\n",
                           "print(f'Total Revenue: ${total:,.0f}')\n",
                           "print(f'Monthly Average: ${avg:,.0f}')"],
                "outputs": [{"output_type": "stream", "name": "stdout",
                             "text": ["Total Revenue: $5,185,000\n", "Monthly Average: $432,083\n"]}],
                "metadata": {},
            },
            {
                "cell_type": "markdown", "id": "md2",
                "source": ["## Growth Analysis\n\nCalculate month-over-month growth rates."],
                "metadata": {},
            },
            {
                "cell_type": "code", "id": "code2", "execution_count": 2,
                "source": ["months = list(monthly_revenue.keys())\n",
                           "revenues = list(monthly_revenue.values())\n\n",
                           "growth = []\n",
                           "for i in range(1, len(revenues)):\n",
                           "    pct = (revenues[i] - revenues[i-1]) / revenues[i-1] * 100\n",
                           "    growth.append((months[i], round(pct, 1)))\n",
                           "    print(f'{months[i]}: {pct:+.1f}%')"],
                "outputs": [{"output_type": "stream", "name": "stdout",
                             "text": ["Feb: -10.9%\n", "Mar: +43.9%\n", "Apr: -8.5%\n",
                                      "May: +30.7%\n", "Jun: +6.1%\n", "Jul: -14.4%\n",
                                      "Aug: +14.6%\n", "Sep: -5.9%\n", "Oct: +16.7%\n",
                                      "Nov: +8.9%\n", "Dec: -4.9%\n"]}],
                "metadata": {},
            },
            {
                "cell_type": "code", "id": "code3", "execution_count": 3,
                "source": ["best_month = max(monthly_revenue, key=monthly_revenue.get)\n",
                           "worst_month = min(monthly_revenue, key=monthly_revenue.get)\n",
                           "print(f'Best month: {best_month} (${monthly_revenue[best_month]:,})')\n",
                           "print(f'Worst month: {worst_month} (${monthly_revenue[worst_month]:,})')"],
                "outputs": [{"output_type": "stream", "name": "stdout",
                             "text": ["Best month: Nov ($610,000)\n", "Worst month: Feb ($285,000)\n"]}],
                "metadata": {},
            },
        ],
    }
    dest.write_text(json.dumps(nb, indent=2))


def create_plist(dest: Path) -> None:
    data = {
        "CFBundleIdentifier": "com.example.myapp",
        "CFBundleName": "MyApp",
        "CFBundleDisplayName": "My Application",
        "CFBundleVersion": "42",
        "CFBundleShortVersionString": "3.1.4",
        "CFBundleExecutable": "MyApp",
        "MinimumOSVersion": "16.0",
        "LSRequiresIPhoneOS": True,
        "UIMainStoryboardFile": "Main",
        "UISupportedInterfaceOrientations": ["UIInterfaceOrientationPortrait", "UIInterfaceOrientationLandscapeLeft"],
        "NSCameraUsageDescription": "Used to capture profile photos",
        "NSLocationWhenInUseUsageDescription": "Used to find nearby services",
        "NSAppTransportSecurity": {"NSAllowsArbitraryLoads": False},
        "UIRequiredDeviceCapabilities": ["armv7", "camera"],
        "ITSAppUsesNonExemptEncryption": False,
    }
    with open(str(dest), "wb") as f:
        plistlib.dump(data, f)


def create_epub(dest: Path) -> None:
    chapter1 = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head><title>Chapter 1: The Beginning</title></head>
<body>
<h1>Chapter 1: The Beginning</h1>
<p>In the dawn of the digital age, software became the language of civilization. Every transaction,
every communication, every creative act passed through layers of code invisible to most but
fundamental to all.</p>
<p>Alice had spent fifteen years building systems that millions relied on daily. She understood
better than anyone how fragile these digital edifices could be — and how resilient good design
made them.</p>
<p>The meeting request appeared at 9:47 PM on a Tuesday. Subject: "Critical — Production Down."
She opened her laptop before her feet hit the floor.</p>
</body>
</html>"""
    chapter2 = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head><title>Chapter 2: The Investigation</title></head>
<body>
<h1>Chapter 2: The Investigation</h1>
<p>The dashboard told a grim story: 47,000 errors in the last hour, error rate at 94%, and three
data centers showing cascading failures. Alice pulled up the deployment history first — always
start with what changed.</p>
<p>"Three deploys today," she said aloud. "9 AM, 2 PM, and 7 PM." The 7 PM deploy was the obvious
suspect, but obvious suspects are often red herrings.</p>
<p>She cross-referenced the error timestamps with the deploy timeline. The failures started at
7:23 PM — thirteen minutes after the last deploy. Not immediate. Something was warming up, or
a race condition was accumulating.</p>
</body>
</html>"""
    with zipfile.ZipFile(str(dest), "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/epub+zip")
        zf.writestr("META-INF/container.xml",
                    '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                    '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                    '</rootfiles></container>')
        zf.writestr("OEBPS/chapter1.xhtml", chapter1)
        zf.writestr("OEBPS/chapter2.xhtml", chapter2)
        zf.writestr("OEBPS/content.opf",
                    '<?xml version="1.0"?><package version="3.0" xmlns="http://www.idpf.org/2007/opf">'
                    '<metadata><dc:title xmlns:dc="http://purl.org/dc/elements/1.1/">Debug Story</dc:title>'
                    '<dc:creator xmlns:dc="http://purl.org/dc/elements/1.1/">Test Author</dc:creator></metadata>'
                    '<manifest><item id="ch1" href="chapter1.xhtml" media-type="application/xhtml+xml"/>'
                    '<item id="ch2" href="chapter2.xhtml" media-type="application/xhtml+xml"/></manifest>'
                    '<spine><itemref idref="ch1"/><itemref idref="ch2"/></spine></package>')


def create_zip(dest: Path) -> None:
    with zipfile.ZipFile(str(dest), "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("README.md", "# Project Archive\n\nThis archive contains source files for the MyService project.\n\n## Structure\n\n- `src/` — source code\n- `config/` — configuration files\n- `docs/` — documentation\n")
        zf.writestr("config/production.json", json.dumps({"env": "production", "debug": False, "db_pool": 20}, indent=2))
        zf.writestr("config/staging.json", json.dumps({"env": "staging", "debug": True, "db_pool": 5}, indent=2))
        zf.writestr("src/main.py",
                    '"""Main entry point for MyService."""\n\nimport asyncio\nfrom pathlib import Path\n\n\nasync def main() -> None:\n    """Start the service."""\n    print("Starting MyService v3.1.4")\n    # Initialize components\n    await initialize_db()\n    await start_server()\n\n\nif __name__ == "__main__":\n    asyncio.run(main())\n')
        zf.writestr("src/models.py",
                    '"""Data models."""\nfrom dataclasses import dataclass\nfrom typing import Optional\n\n\n@dataclass\nclass User:\n    id: int\n    username: str\n    email: str\n    role: str = "user"\n\n\n@dataclass\nclass Product:\n    id: int\n    sku: str\n    name: str\n    price: float\n    stock: int = 0\n')
        zf.writestr("docs/API.md",
                    "# API Reference\n\n## Authentication\n\nAll endpoints require a Bearer token.\n\n## Endpoints\n\n### GET /users\nReturns list of users.\n\n### POST /orders\nCreate a new order.\n\n**Body:**\n```json\n{\"product_id\": 1, \"quantity\": 2}\n```\n")


def create_png(dest: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (400, 300), color=(245, 247, 250))
    draw = ImageDraw.Draw(img)
    # Header bar
    draw.rectangle([0, 0, 400, 60], fill=(41, 128, 185))
    draw.text((15, 18), "Reader Skill — Test Image", fill=(255, 255, 255))
    # Content boxes
    for i, (label, val, color) in enumerate([
        ("Revenue", "$4.2M", (39, 174, 96)),
        ("Users", "3,241", (142, 68, 173)),
        ("Orders", "14,382", (211, 84, 0)),
    ]):
        x = 20 + i * 125
        draw.rectangle([x, 80, x + 110, 180], fill=color)
        draw.text((x + 10, 95), label, fill=(255, 255, 255))
        draw.text((x + 10, 130), val, fill=(255, 255, 255))
    # Footer
    draw.text((15, 270), "Generated for /reader skill test suite", fill=(100, 100, 100))
    img.save(str(dest), optimize=True)


def create_pdf(dest: Path) -> None:
    try:
        from fpdf import FPDF, XPos, YPos
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)

        pdf.add_page()
        pdf.set_font("Helvetica", "B", 20)
        pdf.cell(0, 12, "Technical Design Document", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 8, "MyService v3.1.4 - Architecture Overview", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(8)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "1. Introduction", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7,
            "MyService is a high-performance microservice built on Rust (Axum framework) "
            "providing RESTful and GraphQL APIs for the platform. It handles authentication, "
            "authorization, user management, and order processing for 3,000+ active customers.\n\n"
            "The service processes approximately 2.5M requests per day with a P99 latency of 45ms.")
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "2. Architecture", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7,
            "The service follows a layered architecture:\n"
            "  - API Layer: Axum HTTP handlers with middleware for auth and logging\n"
            "  - Service Layer: Business logic and orchestration\n"
            "  - Repository Layer: PostgreSQL via SQLx with connection pooling\n"
            "  - Cache Layer: Redis for session tokens and hot data")

        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "3. Performance Metrics", new_x=XPos.LMARGIN, new_y=YPos.NEXT)  # noqa
        pdf.set_font("Helvetica", "B", 11)
        for col in ["Metric", "P50", "P95", "P99"]:
            pdf.cell(45, 8, col, border=1)
        pdf.ln()
        pdf.set_font("Helvetica", "", 11)
        for row in [("GET /users", "8ms", "22ms", "41ms"), ("POST /orders", "18ms", "45ms", "89ms"),
                    ("GET /products", "5ms", "14ms", "28ms"), ("Auth middleware", "2ms", "6ms", "12ms")]:
            for cell in row:
                pdf.cell(45, 8, cell, border=1)
            pdf.ln()
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "4. Deployment", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7,
            "Deployed as 3 replicas in Kubernetes (production namespace). "
            "CI/CD via GitHub Actions with automated testing and canary deployments. "
            "Observability: Prometheus metrics, Jaeger tracing, structured JSON logging to Loki.")
        pdf.output(str(dest))
    except ImportError:
        dest.write_bytes(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
                         b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
                         b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]>>endobj\n%%EOF\n")


def create_rtf(dest: Path) -> None:
    dest.write_bytes(
        b"{\\rtf1\\ansi\\deff0\n"
        b"{\\fonttbl{\\f0 Helvetica;}}\n"
        b"{\\colortbl;\\red0\\green0\\blue0;\\red41\\green128\\blue185;}\n"
        b"\\f0\\fs28\\b\\cf2 Technical Memo: Service Architecture Update\\b0\\cf1\\fs22\\par\n"
        b"\\par\n"
        b"\\b Date:\\b0  December 3, 2024\\par\n"
        b"\\b From:\\b0  Platform Engineering Team\\par\n"
        b"\\b To:\\b0  All Engineering Staff\\par\n"
        b"\\par\n"
        b"\\b Summary\\b0\\par\n"
        b"Following the Q4 architecture review, we are migrating the auth service from Python\\par\n"
        b"(FastAPI) to Rust (Axum) to address latency issues observed under peak load. This\\par\n"
        b"migration is scheduled for January 2025.\\par\n"
        b"\\par\n"
        b"\\b Action Items\\b0\\par\n"
        b"1. Review the new Rust auth service PR by Dec 10\\par\n"
        b"2. Update load testing scripts for the new endpoints\\par\n"
        b"3. Schedule performance benchmarking session\\par\n"
        b"}"
    )


def create_tar(dest: Path) -> None:
    tmp_dir = Path("/tmp/reader-tar-src"); tmp_dir.mkdir(exist_ok=True)
    (tmp_dir / "manifest.txt").write_text("MyService Deployment Package\nVersion: 3.1.4\nDate: 2024-12-03\n")
    (tmp_dir / "deploy.sh").write_text("#!/bin/bash\nset -e\necho 'Deploying MyService v3.1.4'\nkubectl apply -f k8s/\nkubectl rollout status deployment/myservice\n")
    (tmp_dir / "version.json").write_text(json.dumps({"version": "3.1.4", "build": "2024.12.03.001"}, indent=2))
    with tarfile.open(str(dest), "w") as tf:
        for f in tmp_dir.iterdir():
            tf.add(str(f), arcname=f.name)


def create_gz(dest: Path) -> None:
    content = ("access_log 2024-12-03T00:00:01Z GET /health 200 2ms\n"
               "access_log 2024-12-03T00:00:02Z POST /orders 201 18ms\n"
               "access_log 2024-12-03T00:00:03Z GET /users 200 9ms\n"
               "error_log 2024-12-03T00:01:45Z ERROR db connection timeout after 30s\n"
               "access_log 2024-12-03T00:02:00Z GET /products 200 7ms\n") * 20
    with gzip.open(str(dest), "wb") as gz:
        gz.write(content.encode())


def create_bz2(dest: Path) -> None:
    content = json.dumps({
        "backup": {"timestamp": "2024-12-03T02:00:00Z", "type": "incremental"},
        "tables": {"users": 5241, "products": 89, "orders": 147293},
        "size_bytes": 84291038,
    }, indent=2).encode()
    dest.write_bytes(bz2.compress(content))


def create_xz(dest: Path) -> None:
    content = ("-- MyService DB schema dump\n"
               "CREATE TABLE users (id BIGSERIAL PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL, "
               "email VARCHAR(255) NOT NULL, created_at TIMESTAMPTZ DEFAULT NOW());\n"
               "CREATE TABLE products (id BIGSERIAL PRIMARY KEY, sku VARCHAR(20) UNIQUE NOT NULL, "
               "name VARCHAR(255) NOT NULL, price NUMERIC(10,2), stock INTEGER DEFAULT 0);\n"
               "CREATE INDEX idx_users_email ON users(email);\n"
               "CREATE INDEX idx_products_sku ON products(sku);\n")
    dest.write_bytes(lzma.compress(content.encode()))


def create_7z(dest: Path) -> None:
    import py7zr
    tmp_dir = Path("/tmp/reader-7z-src"); tmp_dir.mkdir(exist_ok=True)
    (tmp_dir / "README.md").write_text("# Compressed Archive\n\nThis 7-zip archive contains project artifacts.\n")
    (tmp_dir / "data.csv").write_text("id,name,value\n1,alpha,100\n2,beta,200\n3,gamma,300\n")
    (tmp_dir / "config.yaml").write_text("env: production\nversion: 3.1.4\nreplicas: 3\n")
    with py7zr.SevenZipFile(str(dest), "w") as zf:
        for f in tmp_dir.iterdir():
            zf.write(str(f), f.name)


def create_whl(dest: Path) -> None:
    with zipfile.ZipFile(str(dest), "w") as zf:
        zf.writestr("mypackage-1.0.0.dist-info/METADATA",
                    "Metadata-Version: 2.1\nName: mypackage\nVersion: 1.0.0\n"
                    "Summary: A test Python package\nAuthor: Test Author\n"
                    "Requires-Python: >=3.9\nRequires-Dist: requests>=2.28\nRequires-Dist: pydantic>=2.0\n")
        zf.writestr("mypackage/__init__.py", '"""MyPackage — test wheel for reader skill."""\n__version__ = "1.0.0"\n')
        zf.writestr("mypackage/core.py",
                    'from dataclasses import dataclass\n\n@dataclass\nclass Config:\n    host: str\n    port: int = 8080\n    debug: bool = False\n')


def create_jar(dest: Path) -> None:
    with zipfile.ZipFile(str(dest), "w") as zf:
        zf.writestr("META-INF/MANIFEST.MF",
                    "Manifest-Version: 1.0\nMain-Class: com.example.Main\nImplementation-Title: MyService\n"
                    "Implementation-Version: 3.1.4\nCreated-By: 21.0.1 (Eclipse Adoptium)\n")
        zf.writestr("com/example/Main.java",
                    "package com.example;\npublic class Main {\n    public static void main(String[] args) {\n"
                    "        System.out.println(\"MyService v3.1.4 starting...\");\n    }\n}\n")


def create_db(dest: Path) -> None:
    if dest.exists():
        dest.unlink()
    conn = sqlite3.connect(str(dest))
    conn.execute("CREATE TABLE metrics (id INTEGER PRIMARY KEY, name TEXT, value REAL, recorded_at TEXT)")
    conn.executemany("INSERT INTO metrics VALUES(?,?,?,?)", [
        (1, "cpu_usage_pct", 34.2, "2024-12-03T12:00:00Z"),
        (2, "memory_usage_mb", 412.8, "2024-12-03T12:00:00Z"),
        (3, "request_rate_rps", 289.4, "2024-12-03T12:00:00Z"),
        (4, "error_rate_pct", 0.12, "2024-12-03T12:00:00Z"),
        (5, "p99_latency_ms", 41.3, "2024-12-03T12:00:00Z"),
    ])
    conn.commit(); conn.close()


def create_xcodeproj(dest: Path) -> None:
    dest.mkdir(exist_ok=True)
    (dest / "project.pbxproj").write_text(
        "// !$*UTF8*$!\n{\n\tarchiveVersion = 1;\n\tclasses = {};\n"
        "\tobjectVersion = 56;\n\tobjects = {\n"
        "\t\t/* Begin PBXBuildFile section */\n"
        "\t\t\tAA1234 /* AppDelegate.swift in Sources */ = {isa = PBXBuildFile; fileRef = BB1234; };\n"
        "\t\t\tAA2345 /* ContentView.swift in Sources */ = {isa = PBXBuildFile; fileRef = BB2345; };\n"
        "\t\t/* End PBXBuildFile section */\n"
        "\t\t/* Begin PBXFileReference section */\n"
        "\t\t\tBB1234 /* AppDelegate.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = AppDelegate.swift; };\n"
        "\t\t\tBB2345 /* ContentView.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ContentView.swift; };\n"
        "\t\t/* End PBXFileReference section */\n"
        "\t};\n\trootObject = ROOTOBJ;\n}\n"
    )


def create_xcworkspace(dest: Path) -> None:
    dest.mkdir(exist_ok=True)
    (dest / "contents.xcworkspacedata").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Workspace version="1.0">\n'
        '  <FileRef location="group:MyApp.xcodeproj"/>\n'
        '  <FileRef location="group:Pods/Pods.xcodeproj"/>\n'
        '</Workspace>\n'
    )


def _pil_img(mode: str, size: tuple, color, dest: Path, fmt: str | None = None) -> None:
    from PIL import Image
    img = Image.new(mode, size, color=color)
    save_kwargs = {"format": fmt} if fmt else {}
    img.save(str(dest), **save_kwargs)


# ── Test matrix ───────────────────────────────────────────────────────────
TEST_CASES = [
    # (filename, creator_fn, expect_converted, group_label)
    # B: PDF
    ("test.pdf",       create_pdf,         True,  "B: PDF"),
    # C: Images
    ("test.png",       create_png,         True,  "C: Image (PNG)"),
    ("test.jpg",       lambda d: _pil_img("RGB",(200,150),(180,120,60),d),          True,  "C: Image (JPG)"),
    ("test.gif",       lambda d: _pil_img("RGB",(100,100),(60,120,200),d),          True,  "C: Image (GIF)"),
    ("test.tiff",      lambda d: _pil_img("RGB",(100,100),(200,200,200),d),         True,  "C: Image (TIFF)"),
    ("test.bmp",       lambda d: _pil_img("RGB",(100,100),(100,150,200),d),         True,  "C: Image (BMP)"),
    ("test.webp",      lambda d: _pil_img("RGB",(100,100),(50,200,100),d,fmt="WEBP"), True, "C: Image (WebP)"),
    # D: Office
    ("test.docx",      create_docx,        True,  "D: Office (DOCX)"),
    ("test.xlsx",      create_xlsx,        True,  "D: Office (XLSX)"),
    ("test.pptx",      create_pptx,        True,  "D: Office (PPTX)"),
    ("test.rtf",       create_rtf,         True,  "E: RTF"),
    # F: Archives
    ("test.zip",       create_zip,         True,  "F: Archive (ZIP)"),
    ("test.tar",       create_tar,         True,  "F: Archive (TAR)"),
    ("test.gz",        create_gz,          True,  "F: Archive (GZ)"),
    ("test.bz2",       create_bz2,         True,  "F: Archive (BZ2)"),
    ("test.xz",        create_xz,          True,  "F: Archive (XZ)"),
    ("test.7z",        create_7z,          True,  "F: Archive (7Z)"),
    ("test.whl",       create_whl,         True,  "F: Archive (WHL/ZIP)"),
    ("test.jar",       create_jar,         True,  "F: Archive (JAR/ZIP)"),
    # G: Structured
    ("test.sqlite",    create_sqlite,      True,  "G: Structured (SQLite)"),
    ("test.db",        create_db,          True,  "G: Structured (DB)"),
    ("test.ipynb",     create_ipynb,       True,  "G: Structured (Notebook)"),
    ("test.plist",     create_plist,       True,  "G: Structured (Plist)"),
    ("test.epub",      create_epub,        True,  "G: Structured (EPUB)"),
    # G+: Xcode
    ("test.xcodeproj",    create_xcodeproj,   True,  "G+: Xcode (xcodeproj)"),
    ("test.xcworkspace",  create_xcworkspace, True,  "G+: Xcode (xcworkspace)"),
    # A: Pass-through (spot-check)
    ("test.csv",       create_csv,         False, "A: Pass-through (CSV)"),
    ("test.json",      create_json,        False, "A: Pass-through (JSON)"),
    ("test.yaml",      create_yaml,        False, "A: Pass-through (YAML)"),
    ("test.toml",      create_toml,        False, "A: Pass-through (TOML)"),
]


def main() -> int:
    # Clean and recreate test dir
    if TEST_DIR.exists():
        shutil.rmtree(str(TEST_DIR))
    TEST_DIR.mkdir()
    print(f"\n{BOLD}Reader Convert — Detailed Synthetic Test Suite{RESET}")
    print(f"Test dir: {TEST_DIR}   |   Converter: {CONVERTER}\n")

    passed = failed = 0
    fail_details = []

    for filename, creator, expect_converted, group in TEST_CASES:
        dest = TEST_DIR / filename
        try:
            creator(dest)
        except Exception as e:
            print(f"{RED}SKIP{RESET}  {filename:<28} {group:<28} — create failed: {e}")
            failed += 1
            fail_details.append((filename, f"create: {e}"))
            continue

        result = run_converter(dest)
        err = result.get("error")
        got_converted = result.get("was_converted", False)
        ok = (not err) and (got_converted == expect_converted)

        if ok:
            tag = f"{GREEN}PASS{RESET}"
            passed += 1
        else:
            tag = f"{RED}FAIL{RESET}"
            failed += 1
            reason = err or f"expected converted={expect_converted}, got {got_converted}"
            fail_details.append((filename, reason))

        conv_label = result.get("converter_used", "?")
        print(f"{tag}  {filename:<28} {group:<28} [{conv_label}]")

        # Show content preview for converted files
        if ok and expect_converted:
            pv = preview(result, lines=6)
            for line in pv.splitlines():
                print(f"      {CYAN}│{RESET} {line}")
            print()

    print("=" * 80)
    color = GREEN if failed == 0 else RED
    print(f"{color}{BOLD}{passed} passed, {failed} failed{RESET} out of {passed + failed} tests\n")

    if fail_details:
        print(f"{RED}Failures:{RESET}")
        for name, reason in fail_details:
            print(f"  • {name}: {reason}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
