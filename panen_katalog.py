#!/home/mufti/Scripts/duo-venv/bin/python
import requests
from bs4 import BeautifulSoup
import csv
import os
import time

# --- KONFIGURASI ---
nama_csv = "katalog_buku_lengkap.csv"
folder_gambar = "Katalog_Gambar"
jumlah_halaman = 3  # Kita tes 3 halaman dulu

# 1. Siapkan Folder Gambar
if not os.path.exists(folder_gambar):
    os.makedirs(folder_gambar)

# 2. Siapkan File CSV
file_csv = open(nama_csv, 'w', newline='', encoding='utf-8')
writer = csv.writer(file_csv)
# Header: Perhatikan kolom terakhir 'Nama File Gambar'
writer.writerow(['Judul Buku', 'Harga', 'Rating', 'Stok', 'Nama File Gambar'])

print(f"🚀 Memulai Misi Paket Lengkap: {jumlah_halaman} Halaman...")
print("-" * 50)

total_item = 0

for halaman in range(1, jumlah_halaman + 1):
    url = f"http://books.toscrape.com/catalogue/page-{halaman}.html"
    print(f"⏳ Sedang mengerjakan Halaman {halaman}...")
    
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        semua_buku = soup.find_all('article', class_='product_pod')
        
        for buku in semua_buku:
            # A. AMBIL DATA TEKS
            judul_raw = buku.h3.a['title']
            harga = buku.find('p', class_='price_color').text.replace('Â£', '')
            rating = buku.find('p', class_='star-rating')['class'][1]
            stok = buku.find('p', class_='instock availability').text.strip()
            
            # B. SIAPKAN NAMA FILE GAMBAR
            # Bersihkan judul agar aman jadi nama file
            judul_bersih = "".join([c for c in judul_raw if c.isalnum() or c in (' ', '_')]).rstrip()
            nama_file_gambar = judul_bersih.replace(" ", "_") + ".jpg"
            
            # C. DOWNLOAD GAMBAR
            img_src = buku.find('div', class_='image_container').a.img['src']
            url_gambar = "http://books.toscrape.com/" + img_src.replace("../", "")
            
            # Download dan simpan ke folder
            path_gambar = os.path.join(folder_gambar, nama_file_gambar)
            img_data = requests.get(url_gambar).content
            
            with open(path_gambar, 'wb') as f:
                f.write(img_data)
            
            # D. SIMPAN SEMUA KE CSV (Termasuk nama filenya)
            writer.writerow([judul_raw, harga, rating, stok, nama_file_gambar])
            
            total_item += 1
            print(f"   ✅ {judul_raw[:30]}... -> Disimpan!")

    except Exception as e:
        print(f"❌ Error: {e}")
        
    time.sleep(1)

file_csv.close()
print("-" * 50)
print(f"🎉 SELESAI! {total_item} data berhasil diamankan.")
print(f"📂 Cek file '{nama_csv}' dan folder '{folder_gambar}'")
