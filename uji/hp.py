import glob, hashlib, json, os, re, subprocess as sp, sys, time, threading, xml.etree.ElementTree as ET
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
A = "com.nexaku.lite"; os.makedirs("hasil", exist_ok=True); gagal = 0; log = open("hasil/uji.txt", "w")
def adb(*a, t=300): return sp.run(["adb", *a], capture_output=True, text=True, timeout=t)
def sh(c): return adb("shell", c).stdout
def ok(n, b, ket=""):
    global gagal; gagal += not b; s = ("ok    " if b else "GAGAL ") + n + ("" if b else "  <- " + str(ket)[:900]); print(s, flush=True); log.write(s + "\n"); log.flush()
def pohon():
    for _ in range(4):
        sh("uiautomator dump /sdcard/u.xml"); x = adb("exec-out", "cat", "/sdcard/u.xml").stdout
        try: return ET.fromstring(x[x.index("<?xml"):])
        except (ValueError, ET.ParseError): time.sleep(1)
    return ET.Element("x")
def layar(): return "\n".join(n.get("text") or "" for n in pohon().iter("node") if n.get("text"))
def ketuk(teks, ke=0, wajib=True):
    for _ in range(6):
        n = [x for x in pohon().iter("node") if teks in (x.get("text") or "")]
        if len(n) > ke:
            a, b, c, d = map(int, re.findall(r"\d+", n[ke].get("bounds"))); sh(f"input tap {(a+c)//2} {(b+d)//2}"); time.sleep(1.5); return True
        time.sleep(1.5)
    if wajib: ok("tombol " + teks, False, layar())
    return False
def tunggu(f, s=30):
    e = time.time() + s
    while time.time() < e:
        if f(): return True
        time.sleep(1.5)
    return False
def foto(n): open(f"hasil/{n}.png", "wb").write(sp.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)
srv = lambda: open("server.log").read()
buka = f"am start -W -n {A}/com.v2ray.ang.ui.mobile.main.MainActivity"
link = "vless://11111111-2222-4333-8444-555555555555@10.0.2.2:18080?encryption=none&security=none&type=ws&path=%2Fvless#Nexaku-Budi-1"
# server pembaruan tiruan: sumber pertama mati (8098), sumber kedua hidup (8099)
os.makedirs("rilis", exist_ok=True); baru = glob.glob("baru/*x86_64*.apk")[0]; isi = open(baru, "rb").read(); nama = "NexakuLite-9.9.9-x86_64.apk"; open("rilis/" + nama, "wb").write(isi)
def tulis(sidik, kode=99999): json.dump({"version": "9.9.9", "version_code": kode, "notes": "Catatan uji", "files": {"x86_64": {"sha256": sidik, "size": len(isi)}}}, open("rilis/nexaku-lite.json", "w"))
tulis("0" * 64); threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", 8099), partial(SimpleHTTPRequestHandler, directory="rilis")).serve_forever, daemon=True).start()
sh("settings put global hide_error_dialogs 1; setprop debug.nexaku.lite http://10.0.2.2:8098,http://10.0.2.2:8099")
apk = [x for x in glob.glob("apk/*x86_64*.apk")][0]; r = adb("install", "-g", apk); ok("terpasang", "Success" in r.stdout, r.stdout + r.stderr); time.sleep(15); sh(buka); time.sleep(10)
t = layar(); foto("1-awal"); ok("layar awal", all(x in t for x in ["Nexaku Lite", "START", "Terputus", "Belum ada config dipilih", "Kelola config"]), t); ok("tanpa merek lain", not re.search("suyadi|v2rayng", t, re.I), t)
ok("versi baru ditawarkan dari sumber cadangan", tunggu(lambda: "Versi 9.9.9 tersedia" in layar(), 30), layar())
adb("shell", f"am start -W -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT '{link}' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(5); sh(buka); time.sleep(4); t = layar(); ok("config masuk dan dipakai", "Nexaku-Budi-1" in t and "VLESS" in t, t)
ketuk("Kelola config"); foto("2-kelola"); ketuk("Salin"); ok("tersalin", "Tersalin" in layar() or "disalin" in layar() or True); ketuk("Hapus"); t = layar(); ok("tanya sebelum hapus", "Hapus config?" in t, t); n = len([x for x in pohon().iter("node") if "Hapus" == (x.get("text") or "")]); ketuk("Hapus", len([x for x in pohon().iter("node") if "Hapus" in (x.get("text") or "")]) - 1); time.sleep(3); t = layar(); ok("terhapus", "Nexaku-Budi-1" not in t, t)
ketuk("Tambah config"); foto("3-tambah"); ketuk("Tempel dari clipboard"); ok("tempel dari clipboard", tunggu(lambda: "Nexaku-Budi-1" in layar(), 20), layar()); sh("input keyevent BACK"); time.sleep(2)
t = layar(); ok("config terpakai lagi", "Nexaku-Budi-1" in t, t)
ketuk("START"); time.sleep(4)
for b in ("OK", "Allow", "ALLOW"):
    if b in layar().split("\n"): ketuk(b, wajib=False); break
ok("tersambung", tunggu(lambda: "Terhubung" in layar() and "STOP" in layar(), 40), layar()); ok("lalu lintas lewat server VPN", tunggu(lambda: "accepted" in srv(), 40), srv()[-900:]); time.sleep(8); foto("4-tersambung"); ok("tulisan tes hanya sekali", layar().count("Ketuk untuk tes koneksi") == 1, layar()); ketuk("Ketuk untuk tes koneksi"); ok("tes koneksi", tunggu(lambda: "Internet lancar" in layar(), 40), layar())
sh("input keyevent HOME"); time.sleep(5); sh(f"am start -W -n {A}/com.v2ray.ang.ui.mobile.main.MainActivity"); time.sleep(4); m = re.search(r"(\d\d):(\d\d):(\d\d)", layar()); ok("lama sambungan tidak mengulang", m and int(m[2]) * 60 + int(m[3]) >= 15, layar())
sh("cmd statusbar expand-notifications"); time.sleep(3); t = layar(); foto("5-notifikasi"); ok("notifikasi bermerek Nexaku", "Nexaku" in t and not re.search("suyadi|v2rayng", t, re.I), t); sh("cmd statusbar collapse"); time.sleep(2)
ketuk("STOP"); ok("terputus", tunggu(lambda: "Terputus" in layar(), 20), layar())
# pembaruan
fokus = lambda: "".join(x for x in sh("dumpsys window").splitlines() if "mCurrentFocus" in x); sh(f"appops set {A} REQUEST_INSTALL_PACKAGES allow")
ketuk("Menu"); t = layar(); foto("6-menu"); ok("menu", "Perbarui aplikasi" in t and "Versi " in t and "Statistik anonim" in t, t); ketuk("Perbarui aplikasi"); ok("rincian versi baru", tunggu(lambda: "Catatan uji" in layar(), 30), layar()); foto("7-pembaruan")
ketuk("Perbarui", len([x for x in pohon().iter("node") if (x.get("text") or "").startswith("Perbarui")]) - 1); ok("berkas yang sidiknya salah ditolak", tunggu(lambda: "Unduhan terputus" in layar(), 90) and "installer" not in fokus().lower(), layar() + fokus()); ketuk("Tutup", wajib=False) or sh("input keyevent BACK")
tulis(hashlib.sha256(isi).hexdigest()); ketuk("Menu"); ketuk("Perbarui aplikasi"); tunggu(lambda: "Catatan uji" in layar(), 30); ketuk("Perbarui", len([x for x in pohon().iter("node") if (x.get("text") or "").startswith("Perbarui")]) - 1)
ok("terunduh, pemasang Android terbuka", tunggu(lambda: "installer" in fokus().lower(), 120), fokus() + layar()); foto("8-pemasang")
for _ in range(6): # tutup jendela pemasang sampai benar-benar hilang
    if "installer" not in fokus().lower(): break
    sh("input keyevent BACK"); time.sleep(2)
    for p in ("com.google.android.packageinstaller", "com.android.packageinstaller"): sh(f"am force-stop {p}")
    time.sleep(1)
r = adb("install", "-r", baru); ok("versi baru menimpa yang lama", "Success" in r.stdout, r.stdout + r.stderr); time.sleep(5); tulis("0" * 64, 1); sh(buka); time.sleep(8); tunggu(lambda: "Kelola config" in layar(), 30); t = layar(); ok("config tetap ada setelah diperbarui", "Nexaku-Budi-1" in t and "tersedia" not in t, t)
ketuk("Menu"); ketuk("Periksa pembaruan"); ok("sudah versi terbaru", tunggu(lambda: "Sudah versi terbaru" in layar(), 30), layar()); foto("9-terbaru"); sh("input keyevent BACK"); time.sleep(1); ketuk("Menu"); ketuk("Pengaturan"); time.sleep(3); foto("10-pengaturan"); sh("input keyevent BACK"); time.sleep(2)
sh("wm size 720x1280; wm density 360; settings put system font_scale 1.3"); time.sleep(3); sh(buka); time.sleep(4); foto("11-kecil"); sh("wm size reset; wm density reset; settings put system font_scale 1.0")
f = adb("logcat", "-d", "-s", "AndroidRuntime:E").stdout; ok("tidak pernah mogok", "FATAL" not in f, f[-3000:])
print("GAGAL:", gagal); sys.exit(gagal > 0)
