import requests
import sys
import threading
import time
import socket
import json
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import re

TIMEOUT = 6
THREADS = 15
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/537.36"
]

results = {"live": [], "dead": []}
stats = {"total": 0, "completed": 0, "live": 0, "dead": 0, "start": 0}
lock = threading.Lock()

def check_url(url):
    if not url or not url.startswith(('http://', 'https://')):
        return False
    url = url.split('|')[0].strip()
    try:
        headers = {'User-Agent': USER_AGENTS[hash(url) % 3]}
        r = requests.head(url, headers=headers, timeout=TIMEOUT, allow_redirects=True)
        if r.status_code == 200:
            return True
        if r.status_code in [401, 403, 405]:
            r = requests.get(url, headers=headers, timeout=TIMEOUT, stream=True)
            if r.status_code == 200:
                r.close()
                return True
        return False
    except:
        return False

def parse_m3u(content):
    channels = []
    lines = content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('#EXTINF:'):
            name = "Bilinmeyen"
            group = "Genel"
            name_match = re.search(r'#EXTINF:[^,]*,(.+)', line)
            if name_match:
                name = name_match.group(1).strip()
            group_match = re.search(r'group-title="([^"]+)"', line)
            if group_match:
                group = group_match.group(1)
            if i + 1 < len(lines):
                url_line = lines[i + 1].strip()
                if url_line and not url_line.startswith('#'):
                    channels.append({'name': name, 'group': group, 'url': url_line})
                    i += 1
        i += 1
    return channels

def scan_channels(channels):
    global stats
    stats["total"] = len(channels)
    stats["start"] = time.time()
    
    print("\n" + "="*50)
    print("TARAMA BASLADI")
    print("="*50)
    print(f"Toplam Kanal: {stats['total']}")
    print(f"Thread Sayisi: {THREADS}")
    print("="*50 + "\n")
    
    def scan_one(ch):
        status = check_url(ch['url'])
        with lock:
            stats["completed"] += 1
            if status:
                stats["live"] += 1
                results["live"].append(ch)
                durum = "CANLI"
                renk = "G"
            else:
                stats["dead"] += 1
                results["dead"].append(ch)
                durum = "OLU"
                renk = "R"
            percent = (stats["completed"] / stats["total"]) * 100
            bar = "█" * int(percent/2) + "░" * (50 - int(percent/2))
            sys.stdout.write(f"\r[{bar}] %{percent:.1f} ({stats['completed']}/{stats['total']}) | {durum}: {ch['name'][:35]}")
            sys.stdout.flush()
    
    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        futures = [ex.submit(scan_one, ch) for ch in channels if ch['url']]
        for f in as_completed(futures):
            pass
    print("\n")

def save_m3u():
    if not results["live"]:
        return False
    with open("canli_listesi.m3u", "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for ch in results["live"]:
            f.write(f'#EXTINF:-1 group-title="{ch["group"]}",{ch["name"]}\n')
            f.write(f'{ch["url"]}\n')
    return True

def save_json():
    data = {
        "tarih": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "toplam": stats["total"],
        "canli": stats["live"],
        "olu": stats["dead"],
        "sure": round(time.time() - stats["start"], 2),
        "canli_listesi": results["live"],
        "olu_listesi": results["dead"]
    }
    with open("sonuclar.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return True

def save_txt():
    with open("tarama_raporu.txt", "w", encoding="utf-8") as f:
        f.write("="*50 + "\n")
        f.write("M3U TARAMA RAPORU\n")
        f.write("="*50 + "\n")
        f.write(f"Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
        f.write(f"Süre: {time.time() - stats['start']:.2f} saniye\n\n")
        f.write(f"Toplam Taranan: {stats['total']}\n")
        f.write(f"Canli Kanal: {stats['live']}\n")
        f.write(f"Olu Kanal: {stats['dead']}\n")
        f.write(f"Canli Orani: %{(stats['live']/stats['total']*100):.1f}\n\n")
        f.write("CANLI KANALLAR\n")
        f.write("-"*50 + "\n")
        for i, ch in enumerate(results["live"], 1):
            f.write(f"{i}. {ch['name']}\n")
            f.write(f"   Grup: {ch['group']}\n")
            f.write(f"   URL: {ch['url']}\n\n")
    return True

def main():
    print("""
    ================================================
        M3U STREAM CHECKER PRO - PC/MOBIL UYUMLU
    ================================================
    """)
    
    if len(sys.argv) > 1:
        m3u_url = sys.argv[1]
    else:
        print("Ornek M3U listeleri:")
        print("1. Turkiye: https://iptv-org.github.io/iptv/countries/tr.m3u")
        print("2. Dunya: https://iptv-org.github.io/iptv/index.m3u")
        m3u_url = input("\nM3U adresi: ").strip()
    
    if not m3u_url:
        print("Hata: M3U adresi girmediniz!")
        return
    
    print(f"\nM3U indiriliyor: {m3u_url}")
    try:
        r = requests.get(m3u_url, headers={'User-Agent': USER_AGENTS[0]}, timeout=15)
        if r.status_code != 200:
            print(f"Indirme hatasi! HTTP {r.status_code}")
            return
        content = r.text
        print(f"Indirildi: {len(content)} byte")
    except Exception as e:
        print(f"Hata: {e}")
        return
    
    print("M3U ayristiriliyor...")
    channels = parse_m3u(content)
    print(f"{len(channels)} kanal bulundu")
    
    if not channels:
        print("Kanal bulunamadi!")
        return
    
    scan_channels(channels)
    
    print("="*50)
    print(f"CANLI KANAL: {stats['live']}")
    print(f"OLU KANAL: {stats['dead']}")
    print(f"CANLI ORANI: %{(stats['live']/stats['total']*100):.1f}")
    print(f"GECEN SURE: {time.time() - stats['start']:.2f} saniye")
    print("="*50)
    
    if results["live"]:
        save_m3u()
        save_json()
        save_txt()
        print("\nKaydedilen dosyalar:")
        print("- canli_listesi.m3u")
        print("- sonuclar.json")
        print("- tarama_raporu.txt")
    
    if results["dead"]:
        with open("olu_linkler.txt", "w", encoding="utf-8") as f:
            for ch in results["dead"]:
                f.write(f"{ch['name']} | {ch['group']} | {ch['url']}\n")
        print("- olu_linkler.txt")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDurduruldu!")