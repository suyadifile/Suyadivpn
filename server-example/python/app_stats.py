"""Statistik pemasangan aplikasi SuyadiVPN. Murni Python standar (sqlite3), tanpa pustaka tambahan.

Dipakai oleh adaptor Flask (flask_stats.py) atau FastAPI (fastapi_stats.py).
Data disimpan di file SQLite (default: app_stats.db di folder kerja, ubah lewat env APP_STATS_DB).
"""
import os
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone

DB_PATH = os.environ.get("APP_STATS_DB", "app_stats.db")
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
RATE_LIMIT_PER_MIN = 30

_lock = threading.Lock()
_hits = {}  # (ip, menit) -> jumlah


def _db():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute(
        """CREATE TABLE IF NOT EXISTS app_installs (
            install_id TEXT PRIMARY KEY, first_seen TEXT NOT NULL, last_seen TEXT NOT NULL,
            pings INTEGER NOT NULL DEFAULT 1, app_version TEXT NOT NULL DEFAULT '',
            version_code INTEGER NOT NULL DEFAULT 0, android_sdk INTEGER NOT NULL DEFAULT 0,
            abi TEXT NOT NULL DEFAULT '', device TEXT NOT NULL DEFAULT '')"""
    )
    con.execute("CREATE INDEX IF NOT EXISTS idx_last_seen ON app_installs(last_seen)")
    return con


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def allowed(ip: str) -> bool:
    """Batas laju sederhana per IP (di memori, cukup untuk satu proses)."""
    minute = int(time.time() // 60)
    with _lock:
        for k in [k for k in _hits if k[1] < minute - 2]:
            del _hits[k]
        _hits[(ip, minute)] = _hits.get((ip, minute), 0) + 1
        return _hits[(ip, minute)] <= RATE_LIMIT_PER_MIN


def record_ping(d: dict) -> bool:
    """Simpan satu ping. Mengembalikan False jika data tidak valid."""
    if not isinstance(d, dict):
        return False
    install_id = str(d.get("install_id", "")).lower()
    if not UUID_RE.match(install_id):
        return False

    def s(key, n):
        return str(d.get(key, ""))[:n]

    def i(key):
        try:
            return int(d.get(key, 0))
        except (TypeError, ValueError):
            return 0

    now = _now()
    with _lock, _db() as con:
        con.execute(
            """INSERT INTO app_installs (install_id, first_seen, last_seen, app_version, version_code,
                                         android_sdk, abi, device)
               VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(install_id) DO UPDATE SET last_seen=excluded.last_seen, pings=pings+1,
                 app_version=excluded.app_version, version_code=excluded.version_code,
                 android_sdk=excluded.android_sdk, abi=excluded.abi, device=excluded.device""",
            (install_id, now, now, s("app_version", 20), i("version_code"), i("android_sdk"),
             s("abi", 20), s("device", 80)),
        )
    return True


def summary() -> dict:
    """Angka untuk panel admin."""
    ago = lambda days: (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    with _db() as con:
        one = lambda q, *a: con.execute(q, a).fetchone()[0]
        group = lambda col: [dict(r) for r in con.execute(
            f"SELECT {col} AS nilai, COUNT(*) AS jumlah FROM app_installs GROUP BY {col} ORDER BY jumlah DESC LIMIT 20")]
        return {
            "total_install": one("SELECT COUNT(*) FROM app_installs"),
            "aktif_hari_ini": one("SELECT COUNT(*) FROM app_installs WHERE last_seen >= ?", ago(1)),
            "aktif_7_hari": one("SELECT COUNT(*) FROM app_installs WHERE last_seen >= ?", ago(7)),
            "aktif_30_hari": one("SELECT COUNT(*) FROM app_installs WHERE last_seen >= ?", ago(30)),
            "baru_per_hari": [dict(r) for r in con.execute(
                "SELECT substr(first_seen,1,10) AS tanggal, COUNT(*) AS baru FROM app_installs "
                "WHERE first_seen >= ? GROUP BY tanggal ORDER BY tanggal", (ago(30),))],
            "versi_aplikasi": group("app_version"),
            "abi": group("abi"),
            "android_sdk": group("android_sdk"),
        }


ADMIN_HTML = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Statistik aplikasi</title>
<style>body{font-family:system-ui;background:#07111F;color:#E6EEF8;margin:0;padding:18px}
h1{font-size:20px}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.c{background:#0E1C30;border:1px solid #1C3050;border-radius:14px;padding:14px}.c b{display:block;font-size:28px}
.c span{color:#8CA0B8;font-size:13px}table{width:100%;border-collapse:collapse;margin:8px 0 18px}
td,th{padding:6px 8px;border-bottom:1px solid #1C3050;text-align:left;font-size:14px}h2{font-size:15px;color:#38BDF8;margin:18px 0 4px}</style>
<h1>Statistik aplikasi SuyadiVPN</h1><div class=g id=top></div><div id=tbl></div>
<script>
const rows=(t,a,k)=>"<h2>"+t+"</h2><table>"+a.map(r=>"<tr><td>"+r[k]+"</td><td>"+(r.jumlah??r.baru)+"</td></tr>").join("")+"</table>";
fetch("data").then(r=>r.json()).then(d=>{
 top.innerHTML=[["Total pemasangan",d.total_install],["Aktif hari ini",d.aktif_hari_ini],["Aktif 7 hari",d.aktif_7_hari],["Aktif 30 hari",d.aktif_30_hari]]
  .map(x=>"<div class=c><b>"+x[1]+"</b><span>"+x[0]+"</span></div>").join("");
 tbl.innerHTML=rows("Pemasangan baru per hari (30 hari)",d.baru_per_hari,"tanggal")+rows("Versi aplikasi",d.versi_aplikasi,"nilai")
  +rows("Jenis CPU (ABI)",d.abi,"nilai")+rows("Versi Android (SDK)",d.android_sdk,"nilai");});
</script>"""
