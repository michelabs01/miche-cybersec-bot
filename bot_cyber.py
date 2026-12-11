import os, json, time, random, hashlib, html, feedparser, requests

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
CHANNEL_ID = "-1006053683714"
SEEN_FILE, FEEDS_FILE = "seen_cyber.json", "feeds.json"

def load_seen():
    return json.load(open(SEEN_FILE, encoding="utf-8")) if os.path.exists(SEEN_FILE) else []

def save_seen(lst):
    json.dump(lst[-2000:], open(SEEN_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

def aid_hash(title, link):
    return hashlib.sha256(f"{title.strip()}|{link.strip()}".encode("utf-8")).hexdigest()[:16]

def clean_txt(t):
    return " ".join(html.unescape(t or "").split())

def fetch_cisa_kev(seen_set):
    out = []
    p = "https:" + "//"
    u = p + "www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    try:
        r = requests.get(u, timeout=12)
        if r.status_code == 200:
            for v in r.json().get("vulnerabilities", [])[-10:]:
                cve = v.get("cveID", "")
                prod = f"{v.get('vendorProject', '')} {v.get('product', '')}".strip()
                title = f"{cve} - {prod}: {v.get('vulnerabilityName', '')}"
                lk = p + f"nvd.nist.gov/vuln/detail/{cve}"
                aid = aid_hash(cve, lk)
                if cve and aid not in seen_set:
                    out.append({"id": aid, "cat": "CVE", "source": "CISA KEV (Exploited)", "title": clean_txt(title), "link": lk})
    except Exception:
        pass
    return out

def fetch_all(seen_set):
    h = {"User-Agent": "Mozilla/5.0 Chrome/131.0.0.0"}
    cves, news = fetch_cisa_kev(seen_set), []
    for f in json.load(open(FEEDS_FILE, encoding="utf-8")):
        try:
            r = requests.get(f["url"], headers=h, timeout=10)
            if r.status_code == 200:
                entries = feedparser.parse(r.content).entries
                print(f"[FEED] {f['name']}: {len(entries)} letti")
                for e in entries[:4]:
                    t, lk = clean_txt(e.get("title", "")), e.get("link", "").strip()
                    aid = aid_hash(t, lk)
                    if t and lk and aid not in seen_set:
                        item = {"id": aid, "cat": f["cat"], "source": f["name"], "title": t, "link": lk}
                        (cves if f["cat"] == "CVE" else news).append(item)
        except Exception:
            pass
    random.shuffle(cves); random.shuffle(news)
    sel = cves[:4] + news[:4]
    random.shuffle(sel)
    return sel

def main():
    if not TELEGRAM_TOKEN:
        return
    seen = load_seen()
    base_tg = "https:" + "//" + "api.telegram.org/bot"
    for a in fetch_all(set(seen)):
        tag = "🚨 <b>#CVE</b>" if a["cat"] == "CVE" else "🛡️ <b>#CYBERNEWS</b>"
        msg = f"{tag} | <b>{html.escape(a['source'])}</b>\n<b>{html.escape(a['title'])}</b>\n\n🔗 <a href=\"{a['link']}\">Dettagli / Bollettino</a>"
        r = requests.post(f"{base_tg}{TELEGRAM_TOKEN}/sendMessage", json={"chat_id": CHANNEL_ID, "text": msg, "parse_mode": "HTML", "disable_web_page_preview": True}, timeout=10)
        if r.status_code == 200:
            seen.append(a["id"])
            print(f"[OK] {a['source']}: {a['title'][:40]}...")
            time.sleep(1.5)
        else:
            print(f"[ERR TG] {r.status_code} {r.text}")
    save_seen(seen)

if __name__ == "__main__":
    main()
