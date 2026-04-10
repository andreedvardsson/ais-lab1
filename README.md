# Lab 1 - Centraliserad sakerhetsovervakning med AI-stodd hotdetektion

## Oversikt
Detta repo innehaller min losning for individuell labb 1 i kursen Natverks-, OT- och AI-sakerhet.

Malen i labben ar att:
- satta upp Wazuh som central SIEM-plattform
- ansluta minst en agent
- skapa egna detektionsregler
- aktivera FIM och active response
- bygga en enkel AI-stodd anomalidetektering i Python
- dokumentera arkitektur, testresultat och incidentrespons

## Repostruktur
- `docker-compose.yml` - lokal compose-fil eller anteckningar kring Wazuh-stack
- `configs/` - regler, Wazuh-konfiguration och ovriga lokala filer
- `scripts/` - Python-skript for anomalidetektering och incidentrespons
- `screenshots/` - bilder for dashboard och verifiering
- `docs/` - arkitekturdokumentation och anteckningar

## Miljo
- Plattform: WSL2 / Ubuntu
- Docker: Docker Desktop via WSL-integration
- Python: virtualenv i `~/ais-2026/venv`

## Arbetslogg

### Steg 1 - Repo och miljogrund
- Skapade privat labbrepo
- Verifierade Docker, Python, GitHub SSH och kursverktyg
- Pullade Wazuh- och Suricata-images samt byggde `openplc:v3`

### Steg 2 - Wazuh deployment
- Wazuh Docker-repot klonades i `~/labb1-siem`
- Certifikat genererades for single-node deployment
- Wazuh Manager, Indexer och Dashboard startades med Docker Compose
- Dashboard verifierades via `https://localhost`

### Steg 3 - Agent och loggflode
- Wazuh-agent installerades pa Ubuntu/WSL
- Agenten kopplades mot `127.0.0.1` eftersom Wazuh-stacken kor i Docker pa samma maskin
- Agenten enrollades mot managern
- Agenten `DESKTOP-E9LRN60` verifierades som `active`

### Steg 5 - Standardregler och larm
- Tillgangliga regelgrupper listades i `/var/ossec/ruleset/rules/`
- SSH-regler undersoktes i `0095-sshd_rules.xml`
- Aktiva larm kontrollerades i `alerts.json`
- Standardregler dokumenterades for att forsta hur Wazuhs inbyggda detektion fungerar innan egna regler skapas

### Steg 4 - Egna regler och FIM
- Ej paborjat

### Steg 5 - AI-detektering och incidentrespons
- Ej paborjat

## Del 1 - Enkelt forklarat
Syftet med Del 1 var att bygga grunden for hela labben. Innan jag kan skapa egna regler, AI-detektering eller automatisk respons maste sjalva overvakningssystemet fungera.

Del 1 var uppbyggd i fem steg:

1. Forbereda Wazuh-miljon
- Klona det officiella `wazuh-docker`-repot
- Generera certifikat sa att komponenterna kan kommunicera sakert

2. Starta SIEM-plattformen
- Starta tre huvuddelar:
  - `Wazuh Manager` som analyserar handelser
  - `Wazuh Indexer` som lagrar loggar och alerts
  - `Wazuh Dashboard` som visar allt i webbgranssnittet

3. Ansluta en agent
- Installera en Wazuh-agent pa den maskin som ska overvakas
- Agenten samlar loggar och skickar dem till managern

4. Verifiera att loggflodet fungerar
- Kontrollera att agenten syns som `active`
- Bekrafta att events faktiskt gar hela vagen in i Wazuh

5. Utforska standardregler och larm
- Titta pa Wazuhs inbyggda regler
- Se hur systemet redan kan detektera till exempel SSH-relaterade handelser

## Hur Del 1 hanger ihop
Del 1 fungerar som ett flode:

Kalla -> Agent -> Manager -> Indexer -> Dashboard

Enklare forklarat:
- min Ubuntu-maskin skapar loggar och handelser
- Wazuh-agenten samlar upp dem
- Wazuh Manager analyserar dem mot regler
- Wazuh Indexer sparar resultaten
- Wazuh Dashboard visar dem sa att jag kan arbeta med dem

Det betyder att Del 1 i praktiken bevisar att hela overvakningskedjan fungerar. Nar den delen ar klar kan jag bygga vidare med:
- egna regler i Del 2
- AI-stodd anomalidetektering i Del 3
- automatiserad incidentrespons i Del 4

## Vad jag gjorde i Del 1
I Del 1 satte jag upp grunden for hela sakerhetsovervakningssystemet. Jag klonade `wazuh-docker`, genererade certifikat och startade en single-node-installation av Wazuh med Manager, Indexer och Dashboard. Efter det installerade jag en Wazuh-agent pa min Ubuntu/WSL-miljo och kopplade den mot managern sa att den kunde skicka loggar och handelser till plattformen.

Nar agenten var registrerad verifierade jag att den syntes som `active` i Wazuh. Jag kontrollerade bade via dashboarden och via terminalen att agenten faktiskt var ansluten. Till sist undersokte jag Wazuhs inbyggda regler och senaste larm for att forsta hur standarddetektering fungerar innan jag gar vidare till egna regler, FIM och AI-detektering.

## Fem standardregler jag dokumenterade
- `5700` - Grundregel som grupperar SSHD-meddelanden. Den fungerar som bas for flera andra SSH-regler.
- `5701` - Detekterar `Bad protocol version identification`. Detta kan tyda pa scanning eller versionsinsamling mot SSH-tjansten.
- `5702` - Detekterar reverse lookup-fel i SSH-loggar. Det kan bero pa felaktig DNS-konfiguration eller misstankt anslutning.
- `5703` - Utloses nar regel `5702` hander manga ganger fran samma kall-IP inom ett tidsfonster. Tyder pa mojlig break-in eller brute force-forberedelse.
- `5704` - Detekterar timeout fore autentisering i SSH. Kan indikera avbrutna inloggningsforsok eller scanning.
- `5705` - Utloses nar manga `5704`-handelser sker inom ett tidsfonster. Tyder pa mojlig scan eller brute force-attack mot SSH.

## Inlamningsunderlag
- GitHub-repo
- README som loggbok
- Dashboard-skarmdump
- Arkitekturdokumentation
- Python-skript och testresultat
