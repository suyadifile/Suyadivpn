<?php
// Contoh endpoint: letakkan di /api/app/ping (sesuaikan koneksi DB dengan website kamu).
header('Content-Type: application/json');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }

$pdo = new PDO('mysql:host=localhost;dbname=NAMA_DB;charset=utf8mb4', 'USER_DB', 'PASSWORD_DB', [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
]);

// Batas laju: maksimal 30 permintaan per IP per menit.
$ip = inet_pton($_SERVER['REMOTE_ADDR'] ?? '0.0.0.0');
$minute = intdiv(time(), 60);
$st = $pdo->prepare('INSERT INTO app_ping_rate (ip, minute, hits) VALUES (?, ?, 1)
                     ON DUPLICATE KEY UPDATE hits = hits + 1');
$st->execute([$ip, $minute]);
$st = $pdo->prepare('SELECT hits FROM app_ping_rate WHERE ip = ? AND minute = ?');
$st->execute([$ip, $minute]);
if ((int)$st->fetchColumn() > 30) { http_response_code(429); echo '{"ok":false}'; exit; }
if (random_int(1, 200) === 1) { $pdo->prepare('DELETE FROM app_ping_rate WHERE minute < ?')->execute([$minute - 10]); }

$d = json_decode(file_get_contents('php://input', false, null, 0, 4096), true);
if (!is_array($d)) { http_response_code(400); echo '{"ok":false}'; exit; }

$id = (string)($d['install_id'] ?? '');
if (!preg_match('/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i', $id)) {
    http_response_code(400); echo '{"ok":false}'; exit;
}
$clip = fn($v, $n) => mb_substr((string)$v, 0, $n);
$now = date('Y-m-d H:i:s');

$sql = 'INSERT INTO app_installs
          (install_id, first_seen, last_seen, app_version, version_code, android_sdk, abi, device)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON DUPLICATE KEY UPDATE last_seen = VALUES(last_seen), pings = pings + 1,
          app_version = VALUES(app_version), version_code = VALUES(version_code),
          android_sdk = VALUES(android_sdk), abi = VALUES(abi), device = VALUES(device)';
$pdo->prepare($sql)->execute([
    strtolower($id), $now, $now,
    $clip($d['app_version'] ?? '', 20), (int)($d['version_code'] ?? 0), (int)($d['android_sdk'] ?? 0),
    $clip($d['abi'] ?? '', 20), $clip($d['device'] ?? '', 80),
]);
echo '{"ok":true}';
