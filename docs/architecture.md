# Arkitekturdokumentation - Labb 1

## Systemoversikt
Beskriv hela overvakningslosningen pa en hog niva.

## Natverksdiagram
Lagg in diagram eller ASCII-skiss har.

## Dataflode
Kalla -> Agent -> Manager -> Indexer -> AI-modul -> Larm -> Respons

## Komponenter
| Komponent | Version | Roll | Port |
|-----------|---------|------|------|
| Wazuh Manager | 4.9.0 | Regelmotor och SIEM | 1514, 1515, 55000 |
| Wazuh Indexer | 4.9.0 | Lagring och sok | 9200 |
| Wazuh Dashboard | 4.9.0 | Webbgranssnitt | 443 |
| Wazuh Agent | 4.9.0 | Insamling av loggar | - |
| AI-modul | Egna skript | Anomalidetektering | - |

## Detektionsregler
Dokumentera standardregler och egna regler med regel-ID, syfte och MITRE ATT&CK.

## Incidentrespons
Beskriv vilka larm som utloser vilka atgarder.
