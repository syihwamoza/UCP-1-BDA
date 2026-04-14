import schedule
import time
from crawler import run_crawler

# Jalankan setiap hari jam 07.00
schedule.every().day.at("07:00").do(run_crawler)

print("⏰ Scheduler aktif! Crawling otomatis setiap hari jam 07:00")
print("Tekan Ctrl+C untuk berhenti\n")

while True:
    schedule.run_pending()
    time.sleep(60)