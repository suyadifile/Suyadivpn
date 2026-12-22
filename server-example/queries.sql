-- Total perangkat yang pernah memasang
SELECT COUNT(*) AS total_install FROM app_installs;

-- Aktif hari ini / 7 hari / 30 hari
SELECT
  SUM(last_seen >= NOW() - INTERVAL 1 DAY)  AS aktif_hari_ini,
  SUM(last_seen >= NOW() - INTERVAL 7 DAY)  AS aktif_7_hari,
  SUM(last_seen >= NOW() - INTERVAL 30 DAY) AS aktif_30_hari
FROM app_installs;

-- Pemasangan baru per hari (30 hari terakhir)
SELECT DATE(first_seen) AS tanggal, COUNT(*) AS baru
FROM app_installs WHERE first_seen >= NOW() - INTERVAL 30 DAY
GROUP BY DATE(first_seen) ORDER BY tanggal;

-- Sebaran versi aplikasi, ABI, dan Android
SELECT app_version, COUNT(*) AS jumlah FROM app_installs GROUP BY app_version ORDER BY jumlah DESC;
SELECT abi, COUNT(*) AS jumlah FROM app_installs GROUP BY abi ORDER BY jumlah DESC;
SELECT android_sdk, COUNT(*) AS jumlah FROM app_installs GROUP BY android_sdk ORDER BY android_sdk DESC;
