from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from datetime import datetime
import pymongo
import time

# ========================
# KONEKSI KE MONGODB
# ========================
client = pymongo.MongoClient("mongodb+srv://kastellamoza09_db_user:Binoza2610@cluster0.71np80e.mongodb.net/")
db = client["crawling"]
collection = db["articles"]

# ========================
# SETUP SELENIUM
# ========================
def get_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # biar gak buka browser
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    return driver

# ========================
# AMBIL LINK ARTIKEL
# ========================
def get_article_links(driver):
    url = "https://www.cnbcindonesia.com/search?query=environmental+sustainability"
    driver.get(url)
    
    # Tunggu artikel muncul
    time.sleep(3)
    
    soup = BeautifulSoup(driver.page_source, "html.parser")
    
    links = []
    for a in soup.find_all("a", attrs={"dtr-act": "artikel"}):
        href = a.get("href")
        if href and href.startswith("http"):
            links.append(href)
    
    return list(set(links))

# ========================
# AMBIL DETAIL ARTIKEL
# ========================
def get_article_detail(driver, url):
    try:
        driver.get(url)
        time.sleep(2)
        
        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        # Judul
        judul = soup.find("h1")
        judul = judul.text.strip() if judul else ""
        
        # Tanggal publish
        tanggal_el = soup.find("div", class_="text-cm text-gray")
        tanggal = tanggal_el.text.strip() if tanggal_el else ""
        
        # Author
        author_el = soup.find("div", class_="mb-1 text-base font-semibold")
        author = " ".join(author_el.text.split()) if author_el else ""

        # Isi berita
        paragraphs = soup.select("div.detail-text p")
        isi = " ".join([p.text.strip() for p in paragraphs])

        # Thumbnail
        thumbnail = soup.find("meta", property="og:image")
        thumbnail = thumbnail.get("content") if thumbnail else ""

        # Tag kategori
        tags = soup.select("div#taglist a") or soup.select("a[href*='/tag/']")
        tag_list = [t.text.strip() for t in tags]

        return {
            "url": url,
            "judul": judul,
            "tanggal_publish": tanggal,
            "author": author,
            "tag_kategori": tag_list,
            "isi_berita": isi,
            "thumbnail": thumbnail,
            "crawled_at": datetime.now()
        }

    except Exception as e:
        print(f"❌ Error: {e}")
        return None

# ========================
# SIMPAN KE MONGODB
# ========================
def save_to_mongo(article):
    existing = collection.find_one({"url": article["url"]})
    if existing:
        print(f"⚠️ Skip duplikat: {article['judul'][:50]}")
        return
    
    collection.insert_one(article)
    print(f"✅ Tersimpan: {article['judul'][:50]}")

# ========================
# MAIN
# ========================
def run_crawler():
    print(f"\n🔍 Mulai crawling... {datetime.now()}")
    
    driver = get_driver()
    
    try:
        links = get_article_links(driver)
        print(f"📄 Ditemukan {len(links)} artikel")
        
        for link in links:
            article = get_article_detail(driver, link)
            if article:
                save_to_mongo(article)
    finally:
        driver.quit()
    
    print(f"✅ Selesai! {datetime.now()}\n")

if __name__ == "__main__":
    run_crawler()