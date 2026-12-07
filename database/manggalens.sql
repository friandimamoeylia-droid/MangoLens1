-- Impor lewat phpMyAdmin Laragon (atau HeidiSQL): menu Import -> pilih file ini
CREATE DATABASE IF NOT EXISTS mangolens CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mangolens;

CREATE TABLE IF NOT EXISTS penyakit (
  id INT AUTO_INCREMENT PRIMARY KEY,
  kelas_id TINYINT NOT NULL UNIQUE,          -- sama dengan ID kelas pada model YOLO
  slug VARCHAR(60) NOT NULL UNIQUE,
  nama VARCHAR(120) NOT NULL,
  nama_ilmiah VARCHAR(160),
  deskripsi TEXT, gejala TEXT, penyebab TEXT, pengendalian TEXT
);

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  email VARCHAR(120) UNIQUE,
  password_hash VARCHAR(255),
  dibuat_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS riwayat_deteksi (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  nama_file VARCHAR(255) NOT NULL,
  kelas_id TINYINT NULL,
  nama_penyakit VARCHAR(120) NOT NULL,
  adalah_sehat TINYINT(1) NOT NULL DEFAULT 0,
  confidence DECIMAL(5,2) NULL,
  persentase_gejala DECIMAL(5,2) NULL,
  gambar_asli VARCHAR(255) NOT NULL,
  dibuat_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX (dibuat_pada), INDEX (nama_penyakit),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS hasil_analisis (
  id INT AUTO_INCREMENT PRIMARY KEY,
  riwayat_id INT NOT NULL,
  gambar_yolo VARCHAR(255), gambar_morfologi VARCHAR(255), gambar_akhir VARCHAR(255),
  total_piksel_daun INT, piksel_gejala INT, persentase_gejala DECIMAL(5,2),
  waktu_proses DECIMAL(6,2),
  sumber_mask_daun VARCHAR(20) DEFAULT 'perkiraan',
  FOREIGN KEY (riwayat_id) REFERENCES riwayat_deteksi(id) ON DELETE CASCADE
);
