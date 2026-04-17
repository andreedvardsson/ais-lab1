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

## Miljö
- Plattform: WSL2 / Ubuntu 24.04.4 LTS
- Docker: Docker Desktop via WSL-integration
- Python: virtualenv i `~/ais-2026/venv`
- Wazuh-version: `4.9.0`

## Repostruktur
- `docker-compose.yml` - lokal compose-fil eller anteckningar kring Wazuh-stack
- `configs/` - regler, Wazuh-konfiguration och övriga lokala filer
- `scripts/` - Python-skript för anomalidetektering och incidentrespons
- `screenshots/` - bilder för dashboard och verifiering
- `docs/` - arkitekturdokumentation och anteckningar

## Status
- Steg 1-5: klara
- Steg 6-9: klara
- Steg 10: testad och dokumenterad
- Steg 11 och framåt: ej påbörjade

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

### Steg 3 - Agent och loggflöde
- Wazuh-agent installerades på Ubuntu/WSL
- Agenten kopplades mot `127.0.0.1` eftersom Wazuh-stacken kör i Docker på samma maskin
- Agenten enrollades mot managern
- Agenten `DESKTOP-E9LRN60` verifierades som `active`

### Steg 4 - Standardregler och larm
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

### Steg 5 - Sammanfattning av grundmiljön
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

## Inlämningsunderlag
- GitHub-repo
- README som loggbok
- Dashboard-skärmdump
- Arkitekturdokumentation
- Python-skript och testresultat
