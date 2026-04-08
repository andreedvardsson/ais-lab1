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
- Ej paborjat

### Steg 3 - Agent och loggflode
- Ej paborjat

### Steg 4 - Egna regler och FIM
- Ej paborjat

### Steg 5 - AI-detektering och incidentrespons
- Ej paborjat

## Inlamningsunderlag
- GitHub-repo
- README som loggbok
- Dashboard-skarmdump
- Arkitekturdokumentation
- Python-skript och testresultat
