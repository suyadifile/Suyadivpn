"""Adaptor Flask. Pasang di aplikasi Flask kamu:

    from flask_stats import stats_bp
    app.register_blueprint(stats_bp)

Endpoint:  POST /api/app/ping            (dipanggil aplikasi, terbuka)
           GET  /admin/app-stats/        (halaman statistik, WAJIB admin)
           GET  /admin/app-stats/data    (JSON)
Ubah is_admin() agar memakai login admin yang sudah ada di panel kamu.
"""
from flask import Blueprint, Response, abort, jsonify, request

import app_stats

stats_bp = Blueprint("app_stats", __name__)


def is_admin() -> bool:
    # GANTI dengan pemeriksaan sesi admin milik panel kamu, misalnya: return session.get("is_admin") is True
    # Selama belum diganti, halaman admin DITOLAK (aman bawaan).
    return False


@stats_bp.post("/api/app/ping")
def ping():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "0").split(",")[0].strip()
    if not app_stats.allowed(ip):
        return jsonify(ok=False), 429
    data = request.get_json(silent=True, force=True)
    if not app_stats.record_ping(data):
        return jsonify(ok=False), 400
    return jsonify(ok=True)


@stats_bp.get("/admin/app-stats/")
def page():
    if not is_admin():
        abort(403)
    return Response(app_stats.ADMIN_HTML, mimetype="text/html")


@stats_bp.get("/admin/app-stats/data")
def data():
    if not is_admin():
        abort(403)
    return jsonify(app_stats.summary())
