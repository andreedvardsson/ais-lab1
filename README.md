# Lab 1 - Centraliserad säkerhetsövervakning med AI-stödd hotdetektion

## Oversikt
Detta repo innehåller min lösning för individuell labb 1 i kursen Nätverks-, OT- och AI-säkerhet.

Målen i labben är att:
- sätta upp Wazuh som central SIEM-plattform
- ansluta minst en agent
- skapa egna detektionsregler
- aktivera FIM och active response
- bygga en enkel AI-stödd anomalidetektering i Python
- dokumentera arkitektur, testresultat och incidentrespons

## Repostruktur
- `docker-compose.yml` - lokal compose-fil eller anteckningar kring Wazuh-stack
- `configs/` - regler, Wazuh-konfiguration och övriga lokala filer
- `scripts/` - Python-skript för anomalidetektering och incidentrespons
- `screenshots/` - bilder för dashboard och verifiering
- `docs/` - arkitekturdokumentation och anteckningar

## Miljö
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
- Certifikat genererades för single-node deployment
- Wazuh Manager, Indexer och Dashboard startades med Docker Compose
- Dashboard verifierades via `https://localhost`

### Steg 3 - Agent och loggflöde
- Wazuh-agent installerades pa Ubuntu/WSL
- Agenten kopplades mot `127.0.0.1` eftersom Wazuh-stacken kör i Docker på samma maskin
- Agenten enrollades mot managern
- Agenten `DESKTOP-E9LRN60` verifierades som `active`

### Steg 5 - Standardregler och larm
- Tillgängliga regelgrupper listades i `/var/ossec/ruleset/rules/`
- SSH-regler undersöktes i `0095-sshd_rules.xml`
- Aktiva larm kontrollerades i `alerts.json`
- Standardregler dokumenterades för att förstå hur Wazuhs inbyggda detektion fungerar innan egna regler skapas

### Steg 4 - Egna regler och FIM
- Ej påbörjat

### Steg 6 - AI-detektering och incidentrespons
- Ej påbörjat

## Del 1 - Enkelt förklarat
Syftet med Del 1 var att bygga grunden för hela labben. Innan jag kan skapa egna regler, AI-detektering eller automatisk respons måste själva övervakningssystemet fungera.

Del 1 var uppbyggd i fem steg:

1. Förbereda Wazuh-miljön
- Klona det officiella `wazuh-docker`-repot
- Generera certifikat så att komponenterna kan kommunicera säkert

2. Starta SIEM-plattformen
- Starta tre huvuddelar:
  - `Wazuh Manager` som analyserar händelser
  - `Wazuh Indexer` som lagrar loggar och alerts
  - `Wazuh Dashboard` som visar allt i webbgränssnittet

3. Ansluta en agent
- Installera en Wazuh-agent på den maskin som ska övervakas
- Agenten samlar loggar och skickar dem till managern

4. Verifiera att loggflödet fungerar
- Kontrollera att agenten syns som `active`
- Bekräfta att events faktiskt går hela vägen in i Wazuh

5. Utforska standardregler och larm
- Titta på Wazuhs inbyggda regler
- Se hur systemet redan kan detektera till exempel SSH-relaterade händelser

## Hur Del 1 hänger ihop
Del 1 fungerar som ett flöde:

Kalla -> Agent -> Manager -> Indexer -> Dashboard

Enklare förklarat:
- min Ubuntu-maskin skapar loggar och händelser
- Wazuh-agenten samlar upp dem
- Wazuh Manager analyserar dem mot regler
- Wazuh Indexer sparar resultaten
- Wazuh Dashboard visar dem så att jag kan arbeta med dem

Det betyder att Del 1 i praktiken bevisar att hela övervakningskedjan fungerar. När den delen är klar kan jag bygga vidare med:
- egna regler i Del 2
- AI-stödd anomalidetektering i Del 3
- automatiserad incidentrespons i Del 4

## Vad jag gjorde i Del 1
I Del 1 satte jag upp grunden för hela säkerhetsövervakningssystemet. Jag klonade `wazuh-docker`, genererade certifikat och startade en single-node-installation av Wazuh med Manager, Indexer och Dashboard. Efter det installerade jag en Wazuh-agent på min Ubuntu/WSL-miljö och kopplade den mot managern så att den kunde skicka loggar och händelser till plattformen.

När agenten var registrerad verifierade jag att den syntes som `active` i Wazuh. Jag kontrollerade både via dashboarden och via terminalen att agenten faktiskt var ansluten. Till sist undersökte jag Wazuhs inbyggda regler och senaste larm för att förstå hur standarddetektering fungerar innan jag går vidare till egna regler, FIM och AI-detektering.

## Fem standardregler jag dokumenterade
- `5700` - Grundregel som grupperar SSHD-meddelanden. Den fungerar som bas för flera andra SSH-regler.
- `5701` - Detekterar `Bad protocol version identification`. Detta kan tyda på scanning eller versionsinsamling mot SSH-tjänsten.
- `5702` - Detekterar reverse lookup-fel i SSH-loggar. Det kan bero på felaktig DNS-konfiguration eller misstänkt anslutning.
- `5703` - Utlöses när regel `5702` händer många gånger från samma käll-IP inom ett tidsfönster. Tyder på möjlig break-in eller brute force-förberedelse.
- `5704` - Detekterar timeout före autentisering i SSH. Kan indikera avbrutna inloggningsförsök eller scanning.
- `5705` - Utlöses när många `5704`-händelser sker inom ett tidsfönster. Tyder på möjlig scan eller brute force-attack mot SSH.

## Inlämningsunderlag
- GitHub-repo
- README som loggbok
- Dashboard-skärmdump
- Arkitekturdokumentation
- Python-skript och testresultat
