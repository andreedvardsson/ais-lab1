# Arkitekturdokumentation - Labb 1

## Systemöversikt
Labben består av en lokal Wazuh single-node-stack i Docker och en Wazuh-agent i
Ubuntu/WSL2. Agenten samlar in systemloggar, SSH-loggar, FIM-händelser och
AI-genererade JSON-larm. Wazuh Manager analyserar händelserna med standardregler
och egna regler. Wazuh Indexer lagrar alerts och Wazuh Dashboard används för
visualisering och hotjakt.

Python-delen exporterar alerts från Wazuh Indexer, analyserar dem med Isolation
Forest och skriver prioriterade AI-larm tillbaka till en loggfil som Wazuh-agenten
övervakar.

## Nätverksdiagram
```text
Ubuntu/WSL2 host
  |
  |  systemloggar, auth.log, FIM, ai-anomaly-detector.log
  v
Wazuh Agent 4.9.0
  |
  |  1514/tcp
  v
Wazuh Manager 4.9.0  <->  Wazuh Indexer 4.9.0
  |                         |
  |                         |  9200/tcp
  v                         v
Wazuh Dashboard 4.9.0  <--- alertdata
  |
  v
Browser: https://localhost

AI-flöde:
Wazuh Indexer -> baseline_alerts.json -> anomaly_detector.py
              -> alert_manager.py -> active_alerts.json
              -> /var/log/ai-anomaly-detector.log -> Wazuh Agent
```

## Dataflöde
```text
Källa -> Agent -> Manager -> Indexer -> Dashboard
                       |
                       v
                AI-export och analys
                       |
                       v
         AI-larm -> Agent -> Manager -> Dashboard
```

## Komponenter
| Komponent | Version | Roll | Port |
|-----------|---------|------|------|
| Wazuh Manager | 4.9.0 | Regelmotor, agentmottagning och SIEM-logik | 1514, 1515, 55000 |
| Wazuh Indexer | 4.9.0 | Lagring och sökning av alerts | 9200 |
| Wazuh Dashboard | 4.9.0 | Webbgränssnitt och visualisering | 443 |
| Wazuh Agent | 4.9.0 | Insamling av loggar och FIM-data | - |
| AI-modul | Egna Python-skript | Anomalidetektering och AI-larm | - |

## Detektionsregler
| Regel-ID | Typ | Syfte |
|----------|-----|-------|
| 5700-5705 | Standard | SSH-gruppering, scanning och timeout-relaterade SSH-händelser |
| 5760 | Standard | Misslyckad SSH-autentisering i denna Ubuntu/WSL-miljö |
| 550 | Standard | FIM: ändrad fil/checksumma |
| 100001 | Egen | SSH brute force efter 5 misslyckade försök inom 120 sekunder |
| 100002 | Egen | Lyckad SSH-inloggning efter tidigare brute force |
| 100003 | Egen | Lyckad SSH-inloggning från extern IP, platsmarkör utan GeoIP |
| 100010 | Egen | Kritisk AI-anomali från `/var/log/ai-anomaly-detector.log` |
| 100011 | Egen | Hög AI-anomali från `/var/log/ai-anomaly-detector.log` |

## Incidentrespons
Active response är konfigurerad med `firewall-drop` för regel `100001` och för
alerts med nivå 12 eller högre. I denna Docker/WSL-miljö är konfigurationen
dokumenterad och laddad i Wazuh, men faktisk host-blockering kan kräva extra
nätverksbehörigheter eftersom Wazuh Manager kör i container.

## Begränsningar
- Nmap gav inget tydligt larm eftersom labben saknar IDS- eller brandväggsloggar.
- AI-detektionen körs som batchanalys, inte realtid.
- Active response är konfigurerad och dokumenterad, men faktisk blockering i
  WSL/Docker-miljön kan kräva extra nätverksbehörigheter.
- Del 4 med utökade active response-regler, responsplaybook, helhetstest och
  komplett övervakningsarkitektur ska göras senare.
