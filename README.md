# Lab 1 - Centraliserad säkerhetsövervakning med AI-stödd hotdetektion

## Översikt
Detta repo innehåller min lösning för individuell labb 1 i kursen Nätverks-, OT- och AI-säkerhet. Målet med labben är att bygga upp ett fungerande säkerhetsövervakningssystem i Wazuh, utöka det med egna regler och File Integrity Monitoring, och senare komplettera lösningen med AI-stödd anomalidetektering samt automatiserad incidentrespons.

## Mål med labben
- Sätta upp Wazuh som central SIEM-plattform
- Ansluta minst en agent
- Skapa egna detektionsregler
- Aktivera FIM och active response
- Bygga en enkel AI-stödd anomalidetektering i Python
- Dokumentera arkitektur, testresultat och incidentrespons

## Koppling till lärandemål
- `LM3` - Container- och supply-chain-risker hanteras genom att Wazuh körs i
  Docker, versionen dokumenteras, deploymenten baseras på officiellt Wazuh-repo
  och labben begränsas till en isolerad lokal miljö.
- `LM5` - Centraliserad säkerhetsövervakning visas genom flödet agent, manager,
  indexer och dashboard.
- `LM6` - Hotjakt med AI-stöd visas genom export av Wazuh-alerts, Isolation
  Forest-baserad anomalidetektering och prioriterade AI-larm.
- `LM10` - Automatiserad incidentrespons visas genom Wazuh active response,
  `firewall-drop`, `host-deny` och den egna responsplaybooken.

## Miljö
- Plattform: WSL2 / Ubuntu 24.04.4 LTS
- Docker: Docker Desktop via WSL-integration
- Python: virtualenv i `~/ais-2026/venv`
- Wazuh-version: `4.9.0`

Versionsnot: labbinstruktionen använder Wazuh `4.14.4`, men denna miljö kördes
med en befintlig lokal Wazuh `4.9.0`-stack. Active response-delen använder ändå
Wazuh 4.x-formatet där larmdata skickas som JSON på stdin.

## Repostruktur
- `docker-compose.yml` - lokal compose-fil eller anteckningar kring Wazuh-stack
- `configs/` - regler, Wazuh-konfiguration och övriga lokala filer
- `scripts/` - Python-skript för anomalidetektering och incidentrespons
- `screenshots/` - bilder för dashboard och verifiering
- `docs/` - arkitekturdokumentation och anteckningar
- `requirements.txt` - Python-beroenden för AI- och responsdelarna

## Python-miljö
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Status
- Steg 1-5: klara
- Steg 6-9: klara
- Steg 10: testad och dokumenterad
- Steg 11-15: klara och verifierade
- Del 4 / Steg 16-19: klara och verifierade

## Flöde
Labben bygger på följande övervakningskedja:

`Källa -> Agent -> Manager -> Indexer -> Dashboard`

Enklare förklarat:
- Ubuntu-maskinen skapar loggar och säkerhetshändelser.
- Wazuh-agenten samlar upp dem.
- Wazuh Manager analyserar dem mot regler.
- Wazuh Indexer lagrar resultaten.
- Wazuh Dashboard visar resultatet i webbgränssnittet.

## Arbetslogg

### Steg 1 - Repo och miljögrund
- Skapade privat labbrepo
- Verifierade Docker, Python, GitHub SSH och kursverktyg
- Pullade Wazuh- och Suricata-images samt byggde `openplc:v3`

### Steg 2 - Wazuh deployment
- Wazuh Docker-repot klonades i `~/labb1-siem`
- Certifikat genererades för single-node deployment
- Wazuh Manager, Indexer och Dashboard startades med Docker Compose
- Dashboard verifierades via `https://localhost`

### Steg 3 - Installera och registrera Wazuh-agent
- Wazuh-agent installerades på Ubuntu/WSL
- Agenten kopplades mot `127.0.0.1` eftersom port-forwarding fungerade i denna
  lokala Docker Desktop/WSL2-miljö
- Agenten enrollades mot managern

### Steg 4 - Verifiera agentanslutning och loggflöde
- Agenten `DESKTOP-E9LRN60` verifierades som `active`
- Loggflödet kontrollerades via Wazuh Dashboard, `agent_control` och
  `alerts.json`
- Hela kedjan agent, manager, indexer och dashboard verifierades innan egna
  regler lades till

### Steg 5 - Utforska standardregler och larm
- Tillgängliga regelgrupper listades i `/var/ossec/ruleset/rules/`
- SSH-regler undersöktes i `0095-sshd_rules.xml`
- Aktiva larm kontrollerades i `alerts.json`
- Standardregler dokumenterades för att förstå hur Wazuhs inbyggda detektion fungerar innan egna regler skapas

Fem standardregler som dokumenterades:
- `5700` - Grundregel som grupperar SSHD-meddelanden. Den fungerar som bas för flera andra SSH-regler.
- `5701` - Detekterar `Bad protocol version identification`. Detta kan tyda på scanning eller versionsinsamling mot SSH-tjänsten.
- `5702` - Detekterar reverse lookup-fel i SSH-loggar. Det kan bero på felaktig DNS-konfiguration eller misstänkt anslutning.
- `5703` - Utlöses när regel `5702` händer många gånger från samma käll-IP inom ett tidsfönster. Tyder på möjlig break-in eller brute force-förberedelse.
- `5704` - Detekterar timeout före autentisering i SSH. Kan indikera avbrutna inloggningsförsök eller scanning.
- `5705` - Utlöses när många `5704`-händelser sker inom ett tidsfönster. Tyder på möjlig scan eller brute force-attack mot SSH.

### Sammanfattning av Del 1
- Wazuh Manager, Indexer och Dashboard fungerar tillsammans
- Agenten skickar data till managern
- Hela övervakningskedjan verifierades innan arbetet med egna regler påbörjades

### Steg 6 - Egna regler för SSH brute force
- Tre egna SSH-regler för brute force och misstänkt kompromiss lades in i `local_rules.xml`
- Regel `100001` verifierades i `wazuh-logtest` efter fem misslyckade SSH-forsok fran samma IP.
- Regel `100002` verifierades i `wazuh-logtest` med en lyckad SSH-inloggning efter tidigare brute force-forsok.
- Regel `100003` verifierades i `wazuh-logtest` med en separat lyckad SSH-inloggning fran en annan extern IP.

### Steg 7 - File Integrity Monitoring
- FIM-konfiguration togs fram för kritiska filer, `apache2`, `crontab` och en separat testfil
- FIM verifierades med en riktig alert i `alerts.json` for filen `/etc/labb1-fim-test.conf`.

### Steg 8 - Active response
- `active-response` med `firewall-drop` lades in i manager-konfigurationen
- Manager-konfigurationen laddar `active-response`-blocken vid containerstart

### Steg 9 - Dashboard-visualiseringar
I Wazuh Dashboard skapades en egen dashboard med namnet `Labb1 - Säkerhetsöversikt`. Dashboarden innehåller ett linjediagram över antal säkerhetshändelser per timme, ett cirkeldiagram över fördelning av händelser per regelgrupp, en heatmap över händelser per timme och regelkategori samt en tabell för topp 10 käll-IP-adresser med högst antal larm.

![Skärmdump av dashboarden Labb1 - Säkerhetsöversikt](screenshots/lab1%20dashboard.png)

### Steg 10 - Test med simulerade attacker
Tre tester genomfördes för att verifiera regler, FIM och loggflöde i miljön.

- `Hydra` användes mot `ssh://localhost` med en enkel ordlista. Testet gav flera riktiga misslyckade SSH-inloggningar i Ubuntu. Efter att `/var/log/auth.log` lades till som `localfile` i agentens `ossec.conf` började dessa händelser även nå Wazuh.
- `nmap -sS -sV localhost` krävde `sudo`, vilket först gav ett fel. När scanningen sedan kördes med rätt behörighet blev den långsam i WSL-miljön och gav inget användbart Wazuh-larm under testfönstret.
- FIM-testet genomfördes genom att ändra `/etc/ssh/sshd_config`. Detta gav riktiga Wazuh-alerts med regel `550` (`Integrity checksum changed`), vilket visar att FIM fungerade som förväntat.

Resultat från testerna:
- FIM fungerade och gav tydliga alerts i Wazuh.
- Hydra fungerade som attacksimulering och skapade både standardalerts och en egen custom alert i Wazuh.
- Standardregel `5760` utlöstes för `sshd: authentication failed`.
- Egen regel `100001` utlöstes efter fem misslyckade försök från samma käll-IP och markerade brute force-försöket korrekt.

Viktig justering under testet:
- Den ursprungliga custom regeln `100001` pekade på standardregel `5710`, men de faktiska Ubuntu/WSL-loggarna matchade i denna miljö standardregel `5760`.
- Regeln uppdaterades därför till att korrelera på `5760`, vilket gjorde att brute force-detektionen fungerade live.

Sammanfattning av Steg 10:
- Attacksimuleringen visade att FIM-delen fungerar korrekt.
- SSH brute force kunde reproduceras live och fångades av både Wazuhs standardregel och en egen custom regel.
- Testet visade också att loggkälla och rätt standardregel-ID är avgörande för att custom regler ska fungera i praktiken.

Dokumentation av resultat:
Tre tester genomfördes i labbmiljön: SSH brute force med Hydra, portskanning med Nmap och filändring för FIM. SSH brute force-testet gav flera misslyckade inloggningsförsök mot `localhost`. Efter att `/var/log/auth.log` lades till som `localfile` i agentens `ossec.conf` började dessa händelser nå Wazuh. Då utlöstes både standardregel `5760` (`sshd: authentication failed`) och den egna regeln `100001`, som identifierade attacken som en brute force-attack efter fem misslyckade försök från samma käll-IP. FIM-testet fungerade också och gav alert `550` (`Integrity checksum changed`) för ändringen i `/etc/ssh/sshd_config`.

Tidsmässigt kom SSH-relaterade alerts in inom några sekunder efter att Hydra kördes, och brute force-alerten kom när fem misslyckade försök hade registrerats inom regelns tidsfönster. FIM-alerten kom snabbt efter filändringen. Nmap-testet genomfördes men gav inget tydligt användbart Wazuh-larm under testfönstret.

Det som inte fångades i detta steg var:
- den första SSH-körningen innan `auth.log` var inkopplad i agenten
- någon tydlig alert för `nmap`-skanningen
- reglerna `100002` och `100003`, eftersom ingen lyckad SSH-inloggning eller GeoIP-baserad situation testades live

![Skärmdump av brute force-detektering i Wazuh](screenshots/bruteforce.png)

### Steg 11 - Export av baslinjedata
Larmdata exporterades från Wazuh Indexer/OpenSearch till `ai-detection/baseline_alerts.json`.
Exporten omfattade de senaste 7 dagarna och innehöll fält som tidsstämpel, regel-ID,
severity, agentnamn, käll-IP, destinationsport och regelgrupper.

Resultat:
- 173 händelser exporterades från Wazuh.
- Exportfilen används som baslinjedata för AI-stödd anomalidetektering.

### Steg 12 - AI-stödd anomalidetektering
Skriptet `scripts/anomaly_detector.py` byggdes för att läsa exporterade Wazuh-larm,
extrahera tidsbaserade features och köra `IsolationForest` för anomalidetektering.

Features som används:
- antal events per tidsfönster
- antal unika regler
- genomsnittlig och maximal severity
- antal unika käll-IP:n
- antal unika destinationsportar
- tid på dygnet
- z-score för eventvolym

Resultat:
- 167 tidsfönster analyserades.
- Isolation Forest hittade 11 anomalier.
- Statistisk z-score-baslinje hittade 2 anomalier.
- Resultat sparades i `ai-detection/anomaly_results.csv` och `ai-detection/anomaly_report.txt`.

### Steg 13 - Tröskelbaserad larmning
Skriptet `scripts/alert_manager.py` byggdes för att läsa resultatet från anomalidetektorn
och omvandla anomalipoäng till prioriterade larm.

Larmnivåer:
- `critical`
- `high`
- `medium`

Resultat:
- 6 AI-larm genererades.
- 2 larm klassades som `critical`.
- 1 larm klassades som `high`.
- 3 larm klassades som `medium`.
- Larmen sparades i `ai-detection/active_alerts.json`.

### Steg 14 - Integration av AI-larm med Wazuh
AI-larmen skrevs till `/var/log/ai-anomaly-detector.log` med hjälp av
`scripts/write_ai_alerts_to_log.py`. Agenten konfigurerades att läsa loggfilen som JSON
och skicka händelserna vidare till Wazuh.

Två egna regler lades till för AI-larm:
- `100010` - kritisk AI-anomali
- `100011` - hög AI-anomali

Verifiering:
- `wazuh-logtest` bekräftade att ett kritiskt AI-larm matchade regel `100010`.
- Wazuh genererade riktiga alerts från `/var/log/ai-anomaly-detector.log`.
- Regel `100010` utlöstes för kritiska AI-larm.
- Regel `100011` utlöstes för högt AI-larm.

![AI-larm i Wazuh Dashboard](screenshots/ai-anomaly-alerts.png)

### Steg 15 - Jämförelse av regelbaserad och AI-stödd detektion
En jämförelsefil skapades i `ai-detection/detection_comparison.json`.

Sammanfattning:
- SSH brute force fångades snabbt av regelbaserad detektion via regel `100001`.
- AI-detektionen fungerade som batchanalys efter export av Wazuh-data.
- FIM fångades direkt av Wazuh och syntes även i den exporterade datan.
- Nmap gav inget tydligt Wazuh-larm i denna WSL-miljö eftersom ingen IDS- eller brandväggstelemetri samlades in.

Slutsats:
Regelbaserad detektion var snabbast för kända beteenden som SSH brute force och FIM.
AI-detektionen var bättre som stöd för att hitta avvikande tidsperioder i efterhand,
särskilt perioder med ovanligt hög eventvolym.

### VG-tillägg - Near-real-time AI och korrelation
För att testa VG-kravet om förbättrad detektionstid byggdes även
`scripts/realtime_ai_detector.py`. Det skriptet läser SSH-fel från `auth.log` eller
ett replay-underlag, håller ett glidande tidsfönster per käll-IP och skapar ett
AI-larm redan efter 3 misslyckade SSH-försök. Den traditionella regeln `100001`
kräver 5 misslyckade försök inom 120 sekunder.

I ett kontrollerat replay-test med `ai-detection/realtime_ssh_replay.log`
triggade AI-varningen efter 4 sekunder, medan den traditionella regeltröskeln
nåddes efter 10 sekunder. Det ger 60 procent förbättrad detektionstid:
`(10 - 4) / 10 * 100 = 60`.

VG-tillägget innehåller också `scripts/correlation_engine.py`, som korrelerar
SSH-/AI-larm med FIM-händelser inom samma incidentfönster. En korrelerad incident
skrivs som JSON med `correlation_type=multi_source_incident` och matchar regel
`100030` i Wazuh.

Nya VG-regler:
- `100012` - near-real-time AI-varning för SSH brute force
- `100030` - multi-source-korrelation mellan SSH/AI och FIM

Mätdata finns i `ai-detection/vg_detection_comparison.json`.

![VG-larm för near-real-time AI och multi-source-korrelation](screenshots/vg-ai-correlation-alerts.png)

### Steg 16 - Utökad active response
Active response utökades med en egen Wazuh 4.x-kompatibel playbook:
`scripts/response_playbook.py`. Skriptet registreras som
`lab1-response-playbook` i managerns `ossec.conf` och läser active response-data
som JSON från stdin.

Responsåtgärder:
- Regel `100001` triggar `firewall-drop` i 10 minuter, `custom-block` i 60
  minuter och playbook-loggning.
- Regel `100002` triggar blockering/escalation i 30 minuter och `host-deny`.
- Regel `100010` triggar `custom-block` och kritisk AI-incident med krav på
  mänsklig granskning.
- Regel `100011` triggar hög AI-undersökning och rapportering.
- Regel `100012` triggar respons vid near-real-time AI-varning.
- Regel `100030` triggar respons vid korrelerad multi-source-incident.
- Regel `100020` gör playbook-loggen sökbar som alert i Wazuh Dashboard.

Konfigurationen dokumenteras i `configs/manager-active-response-snippet.xml` och
`configs/active-response-notes.md`. Det egna blockeringsskriptet finns i
`scripts/custom-block.sh` och läser Wazuh 4.x-JSON från stdin.

Vid deployment i Wazuh Manager ska `scripts/custom-block.sh` och
`scripts/response_playbook.py` kopieras till `/var/ossec/active-response/bin/`
och få körbara rättigheter med `chmod 750` samt ägarskap `root:wazuh`.

![Egna Wazuh-regler för AI-detektion och active response](screenshots/wazuh-custom-rules-ai-active-response.png)

### Steg 17 - Automatiserad responsplaybook
Responsplaybooken implementerar fyra steg:

| Steg | Vad playbooken gör |
|------|--------------------|
| Detektera | Läser regel-ID, nivå, beskrivning och MITRE-data från Wazuh-alerten |
| Analysera | Extraherar agent, käll-IP och larmtyp |
| Agera | Väljer åtgärd baserat på regel-ID och severity |
| Rapportera | Skriver JSONL-rapport och rad i `active-responses.log` |

Skriptet skriver strukturerade incidentrapporter till
`/var/ossec/logs/lab1-response-playbook.jsonl`.

### Steg 18 - Test av hela pipeline
Pipeline verifierades i två delar. Detektion, export, AI-analys och återinmatning
av AI-larm testades med riktiga Wazuh-alerts från labbmiljön. Active response
verifierades med simulerade Wazuh 4.x active response-events för både
regelbaserad detektion och AI-detektion, eftersom Wazuh Manager kör i container
och faktisk host-blockering med `iptables` påverkas av WSL2/Docker-nätverket.

Verifierade resultat:
- Regel `100001` gav åtgärden `block_source_ip_with_firewall_drop`.
- Regel `100010` gav åtgärden `create_critical_ai_incident`.
- Skriptet skrev både JSONL-rapport och sammanfattning i active response-loggen.
- Playbooken verifierades med Wazuh 4.x-formatet där larmdata skickas som JSON
  på stdin.

### Steg 19 - Komplett övervakningsarkitektur
Den kompletta arkitekturen finns i `docs/architecture.md` och innehåller:
nätverksdiagram, dataflöde, komponentbeskrivning, detektionsregler med MITRE,
och en tabell över automatiserade responsåtgärder.

## Inlämningsunderlag
- GitHub-repo
- README som loggbok
- Dashboard-skärmdump
- Arkitekturdokumentation
- Reflektionstext i `docs/reflection.md`
- Python-skript och testresultat
