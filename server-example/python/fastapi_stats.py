"""Adaptor FastAPI. Pasang:

    from fastapi_stats import router as stats_router
    app.include_router(stats_router)

Ubah require_admin() agar memakai login admin yang sudah ada.
"""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse

import app_stats

router = APIRouter()


def require_admin(request: Request):
    # GANTI dengan pemeriksaan sesi admin milik panel kamu. Selama belum diganti, halaman admin DITOLAK.
    raise HTTPException(status_code=403)


@router.post("/api/app/ping")
async def ping(request: Request):
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "0")).split(",")[0].strip()
    if not app_stats.allowed(ip):
        return JSONResponse({"ok": False}, status_code=429)
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"ok": False}, status_code=400)
    if not app_stats.record_ping(data):
        return JSONResponse({"ok": False}, status_code=400)
    return {"ok": True}


@router.get("/admin/app-stats/", response_class=HTMLResponse)
def page(request: Request):
    require_admin(request)
    return app_stats.ADMIN_HTML


@router.get("/admin/app-stats/data")
def data(request: Request):
    require_admin(request)
    return app_stats.summary()
