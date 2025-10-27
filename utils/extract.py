"""
Module untuk ekstraksi data dari website fashion-studio.dicoding.dev
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import re


def scrape_page(session, page_number):
    """
    Scrape data dari satu halaman website
    
    Args:
        session (requests.Session): Objek session untuk request
        page_number (int): Nomor halaman yang akan di-scrape
        
    Returns:
        list: List of dictionaries berisi data produk
        
    Raises:
        requests.RequestException: Jika terjadi error saat request
        Exception: Untuk error umum lainnya
    """
    try:
        if page_number == 1:
            url = "https://fashion-studio.dicoding.dev/"
        else:
            url = f"https://fashion-studio.dicoding.dev/page{page_number}"
            
        response = session.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        products = []
        
        # Cari semua produk di halaman
        product_cards = soup.find_all('div', class_='collection-card')
        
        if not product_cards:
            raise ValueError(f"Tidak ada produk ditemukan di halaman {page_number}")
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        for card in product_cards:
            try:
                # Extract title
                title_elem = card.find('h3', class_='product-title')
                title = title_elem.text.strip() if title_elem else "Unknown Product"
                
                # Extract price
                price_elem = card.find('span', class_='price')
                price = price_elem.text.strip() if price_elem else "$0"
                
                # Extract rating
                rating_elem = card.find('p', string=lambda x: x and 'Rating' in x)
                rating = rating_elem.text.strip() if rating_elem else "Invalid Rating"
                
                # Extract colors
                colors_elem = card.find('p', string=lambda x: x and 'Colors' in x)
                colors = colors_elem.text.strip() if colors_elem else "0 Colors"
                
                # Extract size
                size_elem = card.find('p', string=lambda x: x and 'Size:' in x)
                size = size_elem.text.strip() if size_elem else "Size: Unknown"
                
                # Extract gender
                gender_elem = card.find('p', string=lambda x: x and 'Gender:' in x)
                gender = gender_elem.text.strip() if gender_elem else "Gender: Unknown"
                
                product = {
                    'Title': title,
                    'Price': price,
                    'Rating': rating,
                    'Colors': colors,
                    'Size': size,
                    'Gender': gender,
                    'Timestamp': timestamp
                }
                
                products.append(product)
                
            except Exception as e:
                print(f"Error saat extract produk di halaman {page_number}: {str(e)}")
                continue
        
        return products
        
    except requests.RequestException as e:
        raise requests.RequestException(f"Error saat request halaman {page_number}: {str(e)}")
    except Exception as e:
        raise Exception(f"Error tidak terduga di halaman {page_number}: {str(e)}")


def get_total_pages(session):
    """
    Mengambil jumlah total halaman dari website
    
    Args:
        session (requests.Session): Objek session untuk request
        
    Returns:
        int: Jumlah total halaman
        
    Raises:
        Exception: Jika gagal mengambil jumlah halaman
    """
    try:
        url = "https://fashion-studio.dicoding.dev/"
        response = session.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Cari elemen paginasi dan ambil nomor halaman terakhir
        pagination = soup.find('ul', class_='pagination')
        if not pagination:
            return 1 # Jika tidak ada paginasi, asumsikan hanya 1 halaman
            
        # Temukan elemen yang berisi teks seperti '1 of 50'
        page_info_elem = pagination.find('li', class_='page-item current')
        if not page_info_elem:
            raise Exception("Elemen info halaman tidak ditemukan dalam paginasi")

        page_info_text = page_info_elem.text.strip() # e.g., "1 of 50"
        
        # Gunakan regex untuk mengekstrak nomor halaman terakhir
        match = re.search(r'of\s+(\d+)', page_info_text)
        if not match:
            raise Exception(f"Tidak dapat mengekstrak total halaman dari teks: {page_info_text}")
            
        total_pages = int(match.group(1))
        
        print(f"Jumlah total halaman ditemukan: {total_pages}")
        return total_pages
        
    except Exception as e:
        raise Exception(f"Gagal mengambil jumlah total halaman: {str(e)}")


def scrape_all_pages(delay=0.5, max_retries=3):
    """
    Scrape data dari semua halaman website menggunakan session
    
    Args:
        delay (float): Delay antar request dalam detik
        max_retries (int): Jumlah percobaan ulang jika gagal
        
    Returns:
        list: List of dictionaries berisi semua data produk
        
    Raises:
        Exception: Jika terjadi error kritis
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
    }
    
    try:
        with requests.Session() as session:
            session.headers.update(headers)
            total_pages = get_total_pages(session)
            
            all_products = []
            failed_pages = []
            
            for page in range(1, total_pages + 1):
                retries = 0
                success = False
                while not success and retries < max_retries:
                    try:
                        print(f"Scraping halaman {page} (percobaan {retries + 1})...")
                        products = scrape_page(session, page)
                        all_products.extend(products)
                        print(f"Berhasil scrape {len(products)} produk dari halaman {page}")
                        success = True
                        time.sleep(delay)  # Delay untuk menghindari rate limiting
                    
                    except Exception as e:
                        retries += 1
                        print(f"Gagal scrape halaman {page} (percobaan {retries}): {str(e)}")
                        if retries < max_retries:
                            print("Mencoba lagi...")
                            time.sleep(delay * 2) # Longer delay for retry
                        else:
                            print(f"Gagal total scrape halaman {page} setelah {max_retries} percobaan.")
                            failed_pages.append(page)

            if failed_pages:
                print(f"Halaman yang gagal: {failed_pages}")
            
            print(f"Total produk berhasil di-scrape: {len(all_products)}")
            
            if len(all_products) == 0:
                raise Exception("Tidak ada data yang berhasil di-scrape")
            
            return all_products
        
    except Exception as e:
        raise Exception(f"Error saat scraping semua halaman: {str(e)}")


def extract_data():
    """
    Fungsi utama untuk ekstraksi data
    
    Returns:
        list: List of dictionaries berisi data produk
    """
    try:
        print("Memulai proses ekstraksi data...")
        data = scrape_all_pages(delay=0.5)
        print(f"Ekstraksi selesai. Total data: {len(data)}")
        return data
    except Exception as e:
        raise Exception(f"Error pada proses ekstraksi: {str(e)}")
