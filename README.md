# 🛡️ Miche Cybersec & CVE Bot

Bollettino Telegram automatizzato tramite **GitHub Actions** che pubblica ogni **2 ore** (`30 */2 * * *`) **8 aggiornamenti** suddivisi tra vulnerabilità critiche e notizie di sicurezza:
- **4 post 🚨 `#CVE`**: bollettini ufficiali e vulnerabilità sfruttate attivamente.
- **4 post 🛡️ `#CYBERNEWS`**: campagne ransomware, data breach, 0-day e threat intelligence.

## 🚨 Fonti CVE & Bollettini Ufficiali
- CISA KEV (Known Exploited Vulnerabilities - API JSON)
- CSIRT Italia (ACN)
- CISA Advisories
- Packet Storm Exploits

## 🛡️ Fonti CyberNews & Threat Intelligence
- Red Hot Cyber
- Security Affairs
- The Hacker News
- BleepingComputer

## ⚙️ File principali
- `bot_cyber.py`: raccoglie feed RSS + CISA KEV, filtra i duplicati su `seen_cyber.json` e invia i post al canale Telegram.
- `feeds.json`: elenco delle fonti RSS divise per categoria (`CVE` e `NEWS`).
- `.github/workflows/cyber-bot.yml`: workflow automatico ogni 2 ore al minuto `:30`.

## 🛠️ Comandi rapidi da CLI (Ubuntu)
```bash
cd ~/miche-cybersec-bot
nano feeds.json
python3 -m json.tool feeds.json > /dev/null && echo "JSON OK"
git pull --rebase && git add feeds.json && git commit -m "Aggiorna fonti cybersec" && git push
```
