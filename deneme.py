#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IPTV Tarayıcı - SOCKS5 Proxy Destekli
"""

import requests
import sys
import threading
import time
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
from colorama import init, Fore, Style

try:
    import socks
    import requests.sessions
    SOCKS_AVAILABLE = True
except ImportError:
    SOCKS_AVAILABLE = False
    print(Fore.YELLOW + "[!] SOCKS5 desteği için 'pip install requests[socks]' yapın")

init(autoreset=True)

TIMEOUT = 8
THREAD_COUNT = 10
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/537.36"
]

def load_proxies(proxy_file=None):
    proxies = []
    if proxy_file:
        try:
            with open(proxy_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        proxies.append(line)
            print(Fore.GREEN + f"[+] {len(proxies)} proxy yüklendi")
            for i, p in enumerate(proxies[:5]):  # ilk 5'ini göster
                print(Fore.CYAN + f"    {i+1}. {p[:50]}...")
        except Exception as e:
            print(Fore.RED + f"[-] Proxy dosyası okunamadı: {e}")
    return proxies

def get_random_proxy(proxies):
    if proxies:
        import random
        proxy_str = random.choice(proxies)
        if proxy_str.startswith('socks5://'):
            return {
                'http': proxy_str,
                'https': proxy_str
            }
        else:
            return {"http": proxy_str, "https": proxy_str}
    return None

def check_url(url, proxies):
    if not url.startswith(('http://', 'https://')):
        return False, "Geçersiz URL"
    
    url = url.split('|')[0].strip()
    
    try:
        headers = {'User-Agent': USER_AGENTS[hash(url) % len(USER_AGENTS)]}
        proxy_dict = get_random_proxy(proxies) if proxies else None

        response = requests.head(url, headers=headers, proxies=proxy_dict, timeout=TIMEOUT, allow_redirects=True)
        
        if response.status_code == 200:
            return True, f"200 OK"
        elif response.status_code in [401, 403]:
            response = requests.get(url, headers=headers, proxies=proxy_dict, timeout=TIMEOUT, stream=True)
            if response.status_code == 200:
                response.close()
                return True, f"200 OK (GET)"
        return False, f"HTTP {response.status_code}"
        
    except requests.exceptions.Timeout:
        return False, "Timeout"
    except requests.exceptions.ConnectionError as e:
        if 'SOCKS' in str(e):
            return False, "SOCKS hatası"
        return False, "Bağlantı hatası"
    except socket.error:
        return False, "Socket hatası"
    except Exception as e:
        return False, f"Hata: {str(e)[:30]}"

def parse_m3u(content):
    channels = []
    lines = content.split('\n')
    current_channel = {}
    
    for i, line in enumerate(lines):
        line = line.strip()
        if line.startswith('#EXTINF:'):
            match = re.search(r'#EXTINF:\d+\s*,\s*(.+)', line)
            name = match.group(1) if match else "Bilinmeyen"
            
            group_match = re.search(r'group-title="([^"]+)"', line)
            group = group_match.group(1) if group_match else "Genel"
            
            current_channel = {'name': name, 'group': group, 'url': None}
            
            if i+1 < len(lines):
                url_line = lines[i+1].strip()
                if url_line and not url_line.startswith('#'):
                    current_channel['url'] = url_line
                    channels.append(current_channel)
                    current_channel = {}
    
    return channels

def scan_channels(channels, proxies):
    results = {'live': [], 'dead': []}
    total = len(channels)
    completed = 0
    lock = threading.Lock()
    
    print(Fore.CYAN + f"\n[+] Tarama başlıyor... Toplam {total} kanal")
    if proxies:
        print(Fore.CYAN + f"[+] Proxy havuzu: {len(proxies)} adet\n")
    else:
        print(Fore.YELLOW + "[!] Proxy kullanılmıyor (kendi IP'nizle tarama yapılıyor)\n")
    
    start_time = time.time()
    
    def scan_one(channel):
        nonlocal completed
        url = channel['url']
        if not url:
            return
        
        status, msg = check_url(url, proxies)
        
        with lock:
            completed += 1
            percent = (completed / total) * 100
            bar_length = 30
            filled = int(bar_length * percent / 100)
            bar = '█' * filled + '░' * (bar_length - filled)
            
            if status:
                results['live'].append(channel)
                print(f"{Fore.GREEN}[CANLI] {Fore.WHITE}{channel['name'][:35]:35} {Fore.YELLOW}{msg}")
            else:
                results['dead'].append(channel)
                print(f"{Fore.RED}[ÖLÜ]  {Fore.WHITE}{channel['name'][:35]:35} {Fore.RED}{msg}")

            sys.stdout.write(f"\r{Fore.CYAN}İlerleme: [{bar}] %{percent:.1f} ({completed}/{total})")
            sys.stdout.flush()
    
    with ThreadPoolExecutor(max_workers=THREAD_COUNT) as executor:
        futures = [executor.submit(scan_one, ch) for ch in channels if ch['url']]
        for future in as_completed(futures):
            pass
    
    print()
    elapsed = time.time() - start_time
    return results, elapsed

def save_results(results, output_file="canli_listesi.m3u"):
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("#EXTM3U\n")
        for ch in results['live']:
            f.write(f'#EXTINF:-1 group-title="{ch["group"]}",{ch["name"]}\n')
            f.write(f'{ch["url"]}\n')
    
    with open("olu_linkler.txt", 'w', encoding='utf-8') as f:
        for ch in results['dead']:
            f.write(f"{ch['name']} | {ch['url']}\n")
    
    return output_file

def main():
    print(Fore.CYAN + """
    ╔══════════════════════════════════════════════╗
    ║     IPTV Tarayıcı v2.0 - SOCKS5 Destekli    ║
    ║            Proxy Destekli | Bant Yemez       ║
    ╚══════════════════════════════════════════════╝
    """)

    if len(sys.argv) > 1:
        m3u_url = sys.argv[1]
    else:
        m3u_url = input(Fore.YELLOW + "[?] M3U liste adresini girin: ").strip()
    
    if not m3u_url:
        print(Fore.RED + "[-] M3U adresi girmediniz!")
        return

    proxy_file = None
    if len(sys.argv) > 2:
        proxy_file = sys.argv[2]
    else:
        use_proxy = input(Fore.YELLOW + "[?] Proxy kullanmak ister misiniz? (e/h): ").strip().lower()
        if use_proxy == 'e':
            proxy_file = input(Fore.YELLOW + "[?] Proxy dosya yolunu girin (örn: proxies.txt): ").strip()
    
    proxies = load_proxies(proxy_file) if proxy_file else []
 
    print(Fore.CYAN + f"\n[+] M3U listesi indiriliyor: {m3u_url}")
    try:
        headers = {'User-Agent': USER_AGENTS[0]}
        response = requests.get(m3u_url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(Fore.RED + f"[-] Liste indirilemedi! HTTP {response.status_code}")
            return
        content = response.text
        print(Fore.GREEN + f"[+] Liste indirildi ({len(content)} byte)")
    except Exception as e:
        print(Fore.RED + f"[-] İndirme hatası: {e}")
        return

    print(Fore.CYAN + "[+] M3U ayrıştırılıyor...")
    channels = parse_m3u(content)
    print(Fore.GREEN + f"[+] {len(channels)} kanal bulundu.")
    
    if not channels:
        print(Fore.RED + "[-] Hiç kanal bulunamadı! M3U formatını kontrol edin.")
        return

    results, elapsed = scan_channels(channels, proxies)

    print("\n" + Fore.CYAN + "="*55)
    print(Fore.GREEN + f"✅ CANLI: {len(results['live'])} kanal")
    print(Fore.RED + f"❌ ÖLÜ:   {len(results['dead'])} kanal")
    print(Fore.YELLOW + f"⏱️  Süre: {elapsed:.1f} saniye")
    print(Fore.CYAN + "="*55)

    if results['live']:
        output = save_results(results)
        print(Fore.GREEN + f"\n[+] Canlı kanallar '{output}' dosyasına kaydedildi")
        print(Fore.GREEN + f"[+] Ölü linkler 'olu_linkler.txt' dosyasına kaydedildi")
    else:
        print(Fore.RED + "\n[-] Hiç canlı kanal bulunamadı!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(Fore.YELLOW + "\n\n[!] Kullanıcı tarafından durduruldu.")