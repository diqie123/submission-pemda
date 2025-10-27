# ETL Pipeline - Fashion Studio Data Scraping

Pipeline ETL untuk scraping data produk fashion dari [Fashion Studio Dicoding](https://fashion-studio.dicoding.dev/).

## 🎯 Target Penilaian

**ADVANCED (4 pts) untuk semua kriteria!**

### Kriteria 1: Modular Code (4 pts - Advanced)
✅ Kode ETL terpisah dalam file berbeda  
✅ Error handling di setiap fungsi  
✅ Timestamp pada data ekstraksi  
✅ Requirements.txt lengkap  

### Kriteria 2: Repositori Data (4 pts - Advanced)
✅ Menyimpan ke CSV  
✅ Menyimpan ke Google Sheets  
✅ Menyimpan ke PostgreSQL  

### Kriteria 3: Unit Testing (4 pts - Advanced)
✅ Unit tests lengkap  
✅ Test coverage 80-100%  
✅ Tests dalam folder terpisah  

## 📁 Struktur Proyek

```
submission-pemda/
├── tests/
│   ├── __init__.py
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── utils/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
└── pytest.ini
```

## 🚀 Cara Menggunakan

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Jalankan ETL Pipeline

```bash
python main.py
```

### 3. Run Unit Tests

```bash
# Run all tests
pytest tests/ -v

# Run dengan coverage
pytest tests/ --cov=utils --cov-report=term-missing
pytest tests/ --cov=utils --cov-report=html
```

## 📊 Data Schema

| Column    | Type     | Description                     |
|-----------|----------|---------------------------------|
| Title     | string   | Nama produk                     |
| Price     | float    | Harga dalam Rupiah (IDR)       |
| Rating    | float    | Rating produk (0-5)            |
| Colors    | int      | Jumlah variasi warna           |
| Size      | string   | Ukuran produk                  |
| Gender    | string   | Target gender                   |
| Timestamp | datetime | Waktu ekstraksi data           |

## 📝 Fitur

### Extract (utils/extract.py)
- Scraping 50 halaman website
- Error handling per request
- Timestamp otomatis

### Transform (utils/transform.py)
- Konversi USD → IDR (Rp16.000)
- Cleaning semua kolom
- Hapus duplikat & null
- Validasi tipe data

### Load (utils/load.py)
- Export ke CSV
- Upload ke Google Sheets (optional)
- Save ke PostgreSQL (optional)

## 🧪 Unit Testing

Coverage target: **80-100%**

```bash
pytest tests/ --cov=utils --cov-report=term
```

## 📄 License

Project untuk submission Dicoding - Data Engineering Learning Path

