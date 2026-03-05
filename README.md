# Doraemon Personal Assistant (WhatsApp Bot via Fonnte + OpenAI)

Ini adalah asisten pribadi WhatsApp berbasis AI (memori Doraemon) yang menggunakan **OpenAI API** untuk kecerdasannya dan **Fonnte API** untuk mengirim/menerima pesan WhatsApp 24/7. Bot ini mengingat riwayat percakapan sebelumnya secara persisten menggunakan PostgreSQL Database agar ingatannya tidak hilang meski server di-restart!

## Fitur
1. **Chat Pintar Berbasis OpenAI**: Bisa menjawab apa saja.
2. **Memori Persisten (Cloud Database)**: Mengingat percakapan sebelumnya selamanya menggunakan PostgreSQL.
3. **Standby 24/7**: Siap di-deploy ke Render agar hidup terus.

## Persiapan Awal (API Keys & Database)
Kamu memerlukan 2 API Keys dan 1 URL Database:
1. **Fonnte Token (API Key Fonnte)**
   - Daftar di [Fonnte](https://fonnte.com/) secara gratis.
   - Hubungkan nomor WhatsApp kamu di Dashboard Fonnte (scan QR Code).
   - Masuk ke menu `Device`, ambil **Token** (ini adalah `FONNTE_TOKEN`).
2. **OpenAI API Key**
   - Daftar di [OpenAI Platform](https://platform.openai.com/).
   - Buat kunci API baru, salin kuncinya (ini adalah `OPENAI_API_KEY`).
3. **URL PostgreSQL (Gratis)**
   - Daftar di **Supabase** (supabase.com) atau **Neon** (neon.tech) atau buat database gratis di **Render**.
   - Ambil URL Koneksi database kamu (ini adalah `DATABASE_URL`), formatnya seperti ini: `postgresql://user:password@host/dbname`.

## Cara Deploy ke Render (Gratis 24/7)
Render adalah platform gratis untuk hosting Web Service agar bot ini bisa menyala 24 jam penuh dan menerima *webhook* dari Fonnte.

1. **Upload ke GitHub**
   - Buat repositori baru di GitHub.
   - Push semua file di folder ini (`main.py`, `db_utils.py`, `requirements.txt`) ke repositori tersebut.
2. **Buat Web Service di Render**
   - Buka [Render](https://render.com/) dan login menggunakan GitHub kamu.
   - Klik **New** > **Web Service**.
   - Pilih **Build and deploy from a Git repository**.
   - Sambungkan dengan repositori GitHub yang baru kamu buat.
3. **Konfigurasi Render**
   - **Name**: (Bebas, misalnya: `doraemon-wa-bot`)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port 10000`
   - **Instance Type**: `Free`
4. **Environment Variables di Render**
   Scroll ke bawah pada halaman pembuatan, cari menu **Environment Variables**, klik **Add Environment Variable**:
   - Key: `OPENAI_API_KEY` | Value: `[Masukkan OpenAI API Key kamu]`
   - Key: `FONNTE_TOKEN` | Value: `[Masukkan Token Fonnte kamu]`
   - Key: `DATABASE_URL` | Value: `[Masukkan URL PostgreSQL kamu]`
5. **Klik "Create Web Service"**
   Tunggu sekitar 2-5 menit sampai statusnya hijau ("Live").

## Konfigurasi Webhook di Fonnte
Setelah berhasil deploy di Render, kamu akan mendapatkan URL (misal: `https://doraemon-wa-bot.onrender.com`).
1. Buka Dashboard Fonnte.
2. Pergi ke menu **Device** -> klik ikon Pensil (Edit) pada perangkat kamu.
3. Pada kolom **Webhook URL**, masukkan:
   `https://doraemon-wa-bot.onrender.com/webhook`
4. Simpan.

Selesai! Sekarang kamu bisa mengirim pesan ke nomor WhatsApp yang terhubung di Fonnte, dan asisten Doraemon kamu akan membalas dengan cerdas dan terus mengingat percakapanmu tanpa takut lupa karena server tereset!
