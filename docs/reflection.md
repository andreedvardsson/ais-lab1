# Reflektion - Labb 1

I den här labben har jag lärt mig hur ett centraliserat säkerhetsövervakningsflöde
byggs upp från grunden: agent, manager, indexer, dashboard, egna regler,
AI-stödd analys och automatiserad respons. Det viktigaste jag tar med mig är att
ett SIEM inte bara handlar om att samla loggar, utan om att förstå vilka
datakällor som faktiskt finns, vilka regler som matchar dem och hur larm kan
kopplas till en åtgärd.

En tydlig utmaning var WSL2/Docker-miljön. Wazuh fungerade bra i containers, men
nätverk och `iptables` beter sig inte exakt som på en vanlig Linux-server. Det
gjorde active response-delen extra lärorik: konfigurationen kunde verifieras och
skripten kunde testas med Wazuh 4.x JSON-format, men faktisk host-blockering
kräver att responsen körs där nätverksregeln ska gälla eller att containern får
rätt nätverksprivilegier.

En annan utmaning var att få rätt loggkälla och rätt regel-ID för SSH-detektion.
Den första egna brute force-regeln behövde justeras från en annan SSH-regel till
`5760`, eftersom det var den regeln som matchade Ubuntu/WSL-loggarna i min miljö.
Det visade hur viktigt det är att testa med riktiga loggar i stället för att bara
anta att dokumentationsexempel matchar lokalt.

AI-delen visade också en viktig skillnad mellan batchanalys och realtidsdetektion.
Den första anomalidetektorn hittade avvikande tidsperioder i exporterade
Wazuh-alerts, men var inte snabbare än regelbaserad detektion. För VG-spåret
byggde jag därför ett enklare near-real-time-test som analyserar SSH-fel i ett
glidande tidsfönster och kan larma tidigare än den traditionella fem-försöksregeln.
Det gjorde skillnaden mellan "AI som efteranalys" och "AI som tidig varning"
mycket tydligare.

Sammanfattningsvis har labben gett mig en mer praktisk förståelse för hur
regelbaserad detektion, anomalidetektering, korrelation och incidentrespons kan
samverka. Jag har också lärt mig att begränsningar är en viktig del av
säkerhetsarbete: om en datakälla saknas, till exempel nätverks- eller IDS-loggar,
kan systemet inte detektera den typen av händelser på ett tillförlitligt sätt.
