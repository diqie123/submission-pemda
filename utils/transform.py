"""
Module untuk transformasi dan cleaning data
"""
import pandas as pd
import re


def clean_price(price_str, exchange_rate=16000):
    """Konversi harga dari dollar ke rupiah"""
    try:
        if pd.isna(price_str) or price_str == "":
            return None
        price_str = str(price_str).replace('$', '').strip()
        price_usd = float(price_str)
        return price_usd * exchange_rate
    except (ValueError, AttributeError) as e:
        raise ValueError(f"Format harga tidak valid: {price_str}")


def clean_rating(rating_str):
    """Clean rating dari format string ke float"""
    try:
        if pd.isna(rating_str) or rating_str == "" or rating_str == "Invalid Rating":
            return None
        rating_str = str(rating_str).strip()
        match = re.search(r'(\d+\.?\d*)', rating_str)
        if match:
            rating = float(match.group(1))
            if 0 <= rating <= 5:
                return rating
        return None
    except (ValueError, AttributeError) as e:
        raise ValueError(f"Format rating tidak valid: {rating_str}")


def clean_colors(colors_str):
    """Clean colors untuk mengambil angka saja"""
    try:
        if pd.isna(colors_str) or colors_str == "":
            return None
        colors_str = str(colors_str).strip()
        match = re.search(r'(\d+)', colors_str)
        if match:
            return int(match.group(1))
        return None
    except (ValueError, AttributeError) as e:
        raise ValueError(f"Format colors tidak valid: {colors_str}")


def clean_size(size_str):
    """Clean size untuk menghapus prefix"""
    try:
        if pd.isna(size_str) or size_str == "":
            return None
        size_str = str(size_str).strip()
        size_cleaned = size_str.replace('Size:', '').strip()
        if size_cleaned == "" or size_cleaned.lower() == "unknown":
            return None
        return size_cleaned
    except AttributeError as e:
        raise ValueError(f"Format size tidak valid: {size_str}")


def clean_gender(gender_str):
    """Clean gender untuk menghapus prefix"""
    try:
        if pd.isna(gender_str) or gender_str == "":
            return None
        gender_str = str(gender_str).strip()
        gender_cleaned = gender_str.replace('Gender:', '').strip()
        if gender_cleaned == "" or gender_cleaned.lower() == "unknown":
            return None
        return gender_cleaned
    except AttributeError as e:
        raise ValueError(f"Format gender tidak valid: {gender_str}")


def remove_invalid_products(df):
    """Hapus produk invalid"""
    try:
        if 'Title' not in df.columns:
            raise KeyError("Kolom 'Title' tidak ditemukan")
        initial_count = len(df)
        df = df[df['Title'] != "Unknown Product"]
        df = df[df['Title'].notna()]
        df = df[df['Title'].str.strip() != ""]
        removed_count = initial_count - len(df)
        print(f"Dihapus {removed_count} produk invalid")
        return df
    except KeyError as e:
        raise KeyError(f"Error: {str(e)}")


def transform_data(raw_data):
    """Fungsi utama transformasi data"""
    try:
        print("Memulai transformasi...")
        df = pd.DataFrame(raw_data)
        print(f"Data awal: {len(df)} baris")

        # 1. Bersihkan semua kolom terlebih dahulu
        df['Price'] = df['Price'].apply(clean_price)
        df['Rating'] = df['Rating'].apply(clean_rating)
        df['Colors'] = df['Colors'].apply(clean_colors)
        df['Size'] = df['Size'].apply(clean_size)
        df['Gender'] = df['Gender'].apply(clean_gender)

        # 2. Hapus produk yang tidak valid
        df = remove_invalid_products(df)

        # 3. Hapus baris dengan nilai null
        initial_count = len(df)
        df = df.dropna()
        print(f"Dihapus {initial_count - len(df)} baris dengan null")

        # 4. Hapus duplikat berdasarkan semua atribut produk yang relevan
        initial_count = len(df)
        df.drop_duplicates(subset=['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender'], inplace=True, keep='first')
        print(f"Dihapus {initial_count - len(df)} duplikat")

        # 5. Konversi tipe data
        df['Price'] = df['Price'].astype(float)
        df['Rating'] = df['Rating'].astype(float)
        df['Colors'] = df['Colors'].astype(int)
        df['Size'] = df['Size'].astype(str)
        df['Gender'] = df['Gender'].astype(str)
        df['Title'] = df['Title'].astype(str)
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])

        df = df[['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'Timestamp']]

        print(f"Transformasi selesai: {len(df)} baris")
        return df
    except Exception as e:
        raise Exception(f"Error transformasi: {str(e)}")
