# Arkitekturdokumentation - Labb 1

## Systemöversikt
Labben består av en lokal Wazuh single-node-stack i Docker och en Wazuh-agent i
Ubuntu/WSL2. Agenten samlar in systemloggar, SSH-loggar, FIM-händelser och
AI-genererade JSON-larm. Wazuh Manager analyserar händelserna med standardregler
och egna regler. Wazuh Indexer lagrar alerts och Wazuh Dashboard används för
visualisering och hotjakt.

Python-delen exporterar alerts från Wazuh Indexer, analyserar dem med Isolation
Forest och skriver prioriterade AI-larm tillbaka till en loggfil som Wazuh-agenten
övervakar. Del 4 kompletterar flödet med Wazuh active response och en egen
responsplaybook som skriver incidentrapporter.

Versionsnot: kursinstruktionen visar Wazuh `4.14.4`, medan denna labbmiljö kördes
med Wazuh `4.9.0`. Active response-skripten är ändå byggda för Wazuh 4.x-formatet
där manager skickar larmdata som JSON på stdin.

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

VG near-real-time:
auth.log -> realtime_ai_detector.py -> /var/log/ai-anomaly-detector.log
auth/FIM/AI alerts -> correlation_engine.py -> multi_source_incident -> Wazuh Agent

Responsflöde:
Wazuh Alert -> Active Response -> response_playbook.py
            -> lab1-response-playbook.jsonl -> active-responses.log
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
                       |
                       v
              Active Response -> Rapport/Blockering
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
| Regel-ID | Typ | Syfte | MITRE |
|----------|-----|-------|-------|
| 5700-5705 | Standard | SSH-gruppering, scanning och timeout-relaterade SSH-händelser | T1021.004 |
| 5760 | Standard | Misslyckad SSH-autentisering i denna Ubuntu/WSL-miljö | T1110 |
| 550 | Standard | FIM: ändrad fil/checksumma | T1565 |
| 100001 | Egen | SSH brute force efter 5 misslyckade försök inom 120 sekunder | T1110 |
| 100002 | Egen | Lyckad SSH-inloggning efter tidigare brute force | T1110 |
| 100003 | Egen | Lyckad SSH-inloggning från extern IP, platsmarkör utan GeoIP | T1078 |
| 100010 | Egen | Kritisk AI-anomali från `/var/log/ai-anomaly-detector.log` | TA0009 |
| 100011 | Egen | Hög AI-anomali från `/var/log/ai-anomaly-detector.log` | TA0009 |
| 100012 | Egen | Near-real-time AI-varning för SSH brute force efter 3 försök | T1110 |
| 100020 | Egen | Active response-playbook kördes och skrev loggrad | T1531 |
| 100030 | Egen | Korrelationslarm: SSH/AI och FIM inom samma incidentfönster | T1110, T1565 |

## Incidentrespons
Active response är konfigurerad med `firewall-drop` för regel `100001` och för
alerts med nivå 12 eller högre. I denna Docker/WSL-miljö är konfigurationen
dokumenterad och laddad i Wazuh, men faktisk host-blockering kan kräva extra
nätverksbehörigheter eftersom Wazuh Manager kör i container.

## Responsåtgärder
| Trigger | Automatiserad åtgärd | Timeout | Syfte |
|---------|----------------------|---------|-------|
| Regel `100001` | `firewall-drop` + `lab1-response-playbook` | 600 sekunder | Blockera tydlig SSH brute force och dokumentera händelsen |
| Regel `100001` | `custom-block` | 3600 sekunder | Eget active response-skript som loggar och blockerar käll-IP |
| Regel `100002` | `firewall-drop`, `host-deny` + playbook | 1800 sekunder | Eskalera möjlig kompromiss efter lyckad inloggning |
| Regel `100010` | `custom-block` | 3600 sekunder | Automatisk blockering vid kritisk AI-anomali med käll-IP |
| Regel `100010` | `lab1-response-playbook` | Ingen block-timeout | Skapa kritisk AI-incident och kräva manuell granskning |
| Regel `100011` | `lab1-response-playbook` | Ingen block-timeout | Skapa AI-undersökning för hög anomali |
| Regel `100012` | `custom-block` + playbook | 3600 sekunder | Agera tidigare än traditionell SSH-regel vid AI-varning |
| Regel `100030` | `custom-block` + playbook | 3600 sekunder | Eskalera korrelerad incident från flera datakällor |
| Nivå `12+` | `firewall-drop` | 1800 sekunder | Generisk containment för kritiska larm med käll-IP |

## Begränsningar
- Nmap gav inget tydligt larm eftersom labben saknar IDS- eller brandväggsloggar.
- AI-detektionen körs som batchanalys, inte realtid.
- Active response är konfigurerad och dokumenterad, men faktisk blockering i
  WSL/Docker-miljön kan kräva extra nätverksbehörigheter.
- Vissa AI-larm saknar käll-IP och kan därför bara rapporteras, inte blockeras.
- Full host-blockering verifierades inte live; responslogiken verifierades med
  kontrollerade Wazuh 4.x active response-payloads.

## VG-tillägg
Near-real-time AI-detektionen kompletterar batchanalysen. Den traditionella
SSH-regeln `100001` larmar efter 5 misslyckade försök inom 120 sekunder, medan
`realtime_ai_detector.py` ger en tidig varning efter 3 försök i samma fönster.
I replay-testet gav det 60 procent kortare detektionstid.

Korrelationsmotorn `correlation_engine.py` använder flera datakällor:
`auth.log`/SSH-alerts, FIM/syscheck och AI-larm. Om SSH/AI och FIM sker inom
samma tidsfönster skapas ett `multi_source_incident` som fångas av regel `100030`.
