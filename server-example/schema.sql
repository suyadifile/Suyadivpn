CREATE TABLE IF NOT EXISTS app_installs (
  install_id   CHAR(36)     NOT NULL PRIMARY KEY,
  first_seen   DATETIME     NOT NULL,
  last_seen    DATETIME     NOT NULL,
  pings        INT UNSIGNED NOT NULL DEFAULT 1,
  app_version  VARCHAR(20)  NOT NULL,
  version_code INT          NOT NULL DEFAULT 0,
  android_sdk  SMALLINT     NOT NULL DEFAULT 0,
  abi          VARCHAR(20)  NOT NULL DEFAULT '',
  device       VARCHAR(80)  NOT NULL DEFAULT '',
  KEY idx_last_seen (last_seen)
);

CREATE TABLE IF NOT EXISTS app_ping_rate (
  ip      VARBINARY(16) NOT NULL,
  minute  INT UNSIGNED  NOT NULL,
  hits    SMALLINT UNSIGNED NOT NULL DEFAULT 1,
  PRIMARY KEY (ip, minute)
);
