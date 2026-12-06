import json
import urllib.request
import urllib.parse
import time
from datetime import datetime

# Vi börjar med ett mindre antal kärn-TLDs för att säkerställa att det fungerar
TLDS = ['.se', '.no', '.dk', '.fi', '.de', '.ch', '.at', '.com', '.net']

COUNTRY_MAP = {
    '.se': {'code': 'SE', 'name': 'Sverige'},
    '.no': {'code': 'NO', 'name': 'Norge'},
    '.dk': {'code': 'DK', 'name': 'Danmark'},
    '.fi': {'code': 'FI', 'name': 'Finland'},
    '.de': {'code': 'DE', 'name': 'Tyskland'},
    '.ch': {'code': 'CH', 'name': 'Schweiz'},
    '.at': {'code': 'AT', 'name': 'Österrike'},
    '.com': {'code': 'GLOBAL', 'name': 'Global (.com)'},
    '.net': {'code': 'GLOBAL', 'name': 'Global (.net)'}
}

def fetch_domains_for_tld(tld, limit=5):
    query = f"%{tld}"
    url = f"https://crt.sh/?q={urllib.parse.quote(query)}&output=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    domains = []
    
    try:
        # Ökar timeout till 25 sekunder
        with urllib.request.urlopen(req, timeout=25) as response:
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
    print("Startar stabil insamling av domäner...")
    all_domains = []
    
    for tld in TLDS:
        print(f"Hämtar {tld}...")
        res = fetch_domains_for_tld(tld, limit=3)
        all_domains.extend(res)
        # Pausa 3 sekunder mellan varje anrop för att inte överbelasta crt.sh
        time.sleep(3)

    output_data = {
        "updated_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "total_count": len(all_domains),
        "domains": all_domains
    }

    with open("domaner.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=4)
    print(f"Klar! Sparade {len(all_domains)} domäner.")

if __name__ == "__main__":
    generate_json()
