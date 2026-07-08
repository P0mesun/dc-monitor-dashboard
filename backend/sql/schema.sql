CREATE DATABASE IF NOT EXISTS dc_monitor DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dc_monitor;

CREATE TABLE IF NOT EXISTS host_detail (
  hostid VARCHAR(32) PRIMARY KEY,
  hostname VARCHAR(128),
  owner VARCHAR(64),
  model VARCHAR(64),
  location1 VARCHAR(64),
  location2 VARCHAR(64),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS mod_detail (
  mod VARCHAR(64) PRIMARY KEY,
  type VARCHAR(32),
  metric_desc VARCHAR(128),
  unit VARCHAR(32),
  tag VARCHAR(64),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_mod_type (type),
  INDEX idx_mod_tag (tag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS pref_tsar (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  ts BIGINT NOT NULL,
  event_time DATETIME NOT NULL,
  dt DATE NOT NULL,
  hour TINYINT NOT NULL,
  minute TINYINT NOT NULL,
  hostid VARCHAR(32) NOT NULL,
  type VARCHAR(32),
  mod VARCHAR(64) NOT NULL,
  value DOUBLE,
  tag VARCHAR(64),
  INDEX idx_pref_time (event_time),
  INDEX idx_pref_host_mod (hostid, mod),
  INDEX idx_pref_tag (tag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS disk_tsar (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  ts BIGINT NOT NULL,
  event_time DATETIME NOT NULL,
  dt DATE NOT NULL,
  hour TINYINT NOT NULL,
  minute TINYINT NOT NULL,
  hostid VARCHAR(32) NOT NULL,
  type VARCHAR(32),
  mod VARCHAR(64) NOT NULL,
  value DOUBLE,
  tag VARCHAR(64),
  INDEX idx_disk_time (event_time),
  INDEX idx_disk_host_mod (hostid, mod),
  INDEX idx_disk_tag (tag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
