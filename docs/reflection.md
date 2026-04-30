# Reflektion - Labb 1

I den här labben har jag lärt mig hur ett centraliserat säkerhetsövervakningsflöde
byggs upp från grunden: agent, manager, indexer, dashboard, egna regler,
AI-stödd analys och automatiserad respons. Det viktigaste jag tar med mig är att
ett SIEM inte bara handlar om att samla loggar, utan om att förstå vilka
datakällor som faktiskt finns, vilka regler som matchar dem och hur larm kan
kopplas till en åtgärd.

Det som tog mest tid var WSL2/Docker-miljön. Wazuh kunde fungera i dashboarden,
men Docker-integrationen i WSL strulade ibland och gjorde felsökningen lite
förvirrande. Jag märkte också att nätverk och `iptables` inte beter sig exakt som
på en vanlig Linux-server när Wazuh Manager kör i en container. Därför blev
active response-delen lärorik på riktigt: konfigurationen kunde verifieras och
skripten kunde testas med Wazuh 4.x JSON-format, men full host-blockering kräver
att responsen körs där nätverksregeln faktiskt ska gälla eller att containern får
rätt nätverksprivilegier.

Jag fastnade också först på SSH-detektionen. Hydra skapade misslyckade
inloggningar, men de syntes inte som jag förväntade mig i Wazuh. Först behövde
`/var/log/auth.log` läggas till som loggkälla, och sedan behövde min egen brute
force-regel justeras till `5760`, eftersom det var den standardregeln som
matchade Ubuntu/WSL-loggarna i min miljö. Det blev en bra påminnelse om att man
inte kan anta att exempel från dokumentation passar exakt i den egna miljön.

AI-delen visade också en viktig skillnad mellan batchanalys och realtidsdetektion.
Den första anomalidetektorn hittade avvikande tidsperioder i exporterade
Wazuh-alerts, men var inte snabbare än regelbaserad detektion. För VG-spåret
byggde jag därför ett enklare near-real-time-test som analyserar SSH-fel i ett
glidande tidsfönster och kan larma tidigare än den traditionella fem-försöksregeln.
Det gjorde skillnaden mellan "AI som efteranalys" och "AI som tidig varning"
mycket tydligare.

Sammanfattningsvis har labben gjort SIEM-arbete mer konkret för mig. Det blev
tydligt hur mycket som handlar om att koppla ihop små delar: rätt loggkälla, rätt
regel, rätt alert och rätt åtgärd. Jag tar också med mig att begränsningar måste
dokumenteras ärligt. Till exempel gav Nmap inget tydligt larm i min miljö,
eftersom jag inte samlade in rätt typ av nätverks- eller IDS-loggar. Systemet kan
bara detektera det som faktiskt mäts.
