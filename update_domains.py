import json
import urllib.request
import urllib.parse
import time
from datetime import datetime

# Alla 26 efterfrågade toppdomäner
TLDS = [
    '.se', '.no', '.dk', '.fi', '.de', '.ch', '.at', '.li', 
    '.uk', '.fr', '.nl', '.be', '.lu', '.it', '.es', '.gr', 
    '.pl', '.lt', '.ee', '.si', '.sk', '.us', '.ca', '.com', '.net', '.org'
]

COUNTRY_MAP = {
    '.se': {'code': 'SE', 'name': 'Sverige'},
    '.no': {'code': 'NO', 'name': 'Norge'},
    '.dk': {'code': 'DK', 'name': 'Danmark'},
    '.fi': {'code': 'FI', 'name': 'Finland'},
    '.de': {'code': 'DE', 'name': 'Tyskland'},
    '.ch': {'code': 'CH', 'name': 'Schweiz'},
    '.at': {'code': 'AT', 'name': 'Österrike'},
    '.li': {'code': 'LI', 'name': 'Liechtenstein'},
    '.uk': {'code': 'GB', 'name': 'Storbritannien'},
    '.fr': {'code': 'FR', 'name': 'Frankrike'},
    '.nl': {'code': 'NL', 'name': 'Nederländerna'},
    '.be': {'code': 'BE', 'name': 'Belgien'},
    '.lu': {'code': 'LU', 'name': 'Luxemburg'},
    '.it': {'code': 'IT', 'name': 'Italien'},
    '.es': {'code': 'ES', 'name': 'Spanien'},
    '.gr': {'code': 'GR', 'name': 'Grekland'},
    '.pl': {'code': 'PL', 'name': 'Polen'},
    '.lt': {'code': 'LT', 'name': 'Litauen'},
    '.ee': {'code': 'EE', 'name': 'Estland'},
    '.si': {'code': 'SI', 'name': 'Slovenien'},
    '.sk': {'code': 'SK', 'name': 'Slovakien'},
    '.us': {'code': 'US', 'name': 'USA'},
    '.ca': {'code': 'CA', 'name': 'Kanada'},
    '.com': {'code': 'GLOBAL', 'name': 'Global (.com)'},
    '.net': {'code': 'GLOBAL', 'name': 'Global (.net)'},
    '.org': {'code': 'GLOBAL', 'name': 'Global (.org)'}
}

def fetch_domains_for_tld(tld, limit=3):
    query = f"%{tld}"
    url = f"https://crt.sh/?q={urllib.parse.quote(query)}&output=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    domains = []
    
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            if response.status == 200:
                raw_data = response.read().decode('utf-8')
                if raw_data.strip():
                    data = json.loads(raw_data)
                    seen = set()
                    for item in data:
                        name_value = item.get('name_value') or item.get('common_name')
                        if name_value and '*' not in name_value:
                            for domain in name_value.split('\n'):
                                domain = domain.strip().lower()
                                if domain.endswith(tld) and domain not in seen:
                                    seen.add(domain)
                                    entry_date = item.get('entry_timestamp', '')
                                    date_str = entry_date.split('T')[0] if entry_date else datetime.now().strftime('%Y-%m-%d')
                                    info = COUNTRY_MAP.get(tld, {'code': 'INT', 'name': 'Internationell'})
                                    domains.append({
                                        "domain": domain,
                                        "tld": tld,
                                        "country_code": info['code'],
                                        "country_name": info['name'],
                                        "status": "Verifierad",
                                        "date": date_str
                                    })
                                    if len(domains) >= limit:
                                        return domains
    except Exception as e:
        print(f"Kunde inte hämta för {tld}: {e}")
    return domains

def generate_json():
    print("Startar insamling av alla riktiga toppdomäner...")
    all_domains = []
    
    for tld in TLDS:
        print(f"Hämtar för: {tld}")
        res = fetch_domains_for_tld(tld, limit=2) # Hämtar 2 st färska per TLD
        all_domains.extend(res)
        # Pausa 2 sekunder mellan anropen för att vara snäll mot servern
        time.sleep(2)

    output_data = {
        "updated_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "total_count": len(all_domains),
        "domains": all_domains
    }

    with open("domaner.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=4)
    
    print(f"Klar! Sparade totalt {len(all_domains)} domäner till domaner.json.")

if __name__ == "__main__":
    generate_json()
