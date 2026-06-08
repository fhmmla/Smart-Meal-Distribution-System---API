# Smart Meal Distribution System - Mock API

API ini adalah implementasi mock backend untuk LKS ITSSFB SMK Jabar 2026. Aplikasi menggunakan FastAPI untuk menyediakan endpoint dummy dengan autentikasi Bearer Token, daftar pesanan, detail pesanan, dan update status pesanan.

## Fitur

- Login dengan username/password dummy
- Proteksi endpoint menggunakan Bearer Token
- Endpoint daftar pesanan (`GET /orders`)
- Endpoint detail pesanan (`GET /orders/{order_id}`)
- Endpoint update status pesanan (`PUT /orders/{order_id}/status`)
- Dokumentasi OpenAPI tersedia di `/docs` dan `/redoc`

## Teknologi

- Python 3.11
- FastAPI
- Uvicorn
- Pydantic

## Dependensi

Dependensi berada di `requirements.txt`:

- `fastapi==0.104.1`
- `uvicorn[standard]==0.24.0`
- `pydantic==2.5.0`
- `python-multipart==0.0.6`

## Menjalankan lokal

1. Pastikan Python 3.11 sudah terpasang.
2. Buat virtual environment dan aktifkan:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

3. Install dependensi:

```bash
pip install -r requirements.txt
```

4. Jalankan aplikasi:

```bash
uvicorn main:app --host 0.0.0.0 --port 7000 --reload
```

5. Buka browser:

- Swagger UI: `http://localhost:7000/docs`
- ReDoc: `http://localhost:7000/redoc`
- OpenAPI spec: `http://localhost:7000/openapi.json`

## Menjalankan dengan Docker

Gunakan Docker Compose untuk menjalankan aplikasi:

```bash
docker compose up -d --build
```

Lalu buka:

- `http://localhost:7000/docs`
- `http://localhost:7000/redoc`

## Struktur Docker

File `docker-compose.yml` menjalankan service `api` dengan port `7000` yang dipetakan ke host.

## Endpoint Utama

### `POST /auth/login`

Body request:

```json
{
  "username": "admin_supplier",
  "password": "password123"
}
```

### `GET /orders`

Membutuhkan header `Authorization: Bearer <token>`.

### `GET /orders/{order_id}`

Membutuhkan header `Authorization: Bearer <token>`.

### `PUT /orders/{order_id}/status`

Membutuhkan header `Authorization: Bearer <token>` dan body JSON:

```json
{
  "status": "Diproses"
}
```

## Catatan Open Source

- Pastikan menambahkan file `LICENSE` jika ingin merilis secara open source.
- Dokumentasi API dapat dilihat melalui endpoint bawaan FastAPI.

## Kontribusi

Jika Anda ingin mengembangkan proyek ini, silakan fork repository dan buat pull request.
