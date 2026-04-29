# Active Response Notes

## Konfiguration som används i Del 2 och Del 4

```xml
<active-response>
  <command>firewall-drop</command>
  <location>local</location>
  <rules_id>100001</rules_id>
  <timeout>600</timeout>
</active-response>

<active-response>
  <command>firewall-drop</command>
  <location>local</location>
  <level>12</level>
  <timeout>1800</timeout>
</active-response>

<command>
  <name>lab1-response-playbook</name>
  <executable>response_playbook.py</executable>
</command>

<active-response>
  <command>lab1-response-playbook</command>
  <location>server</location>
  <rules_id>100001</rules_id>
</active-response>

<active-response>
  <command>lab1-response-playbook</command>
  <location>server</location>
  <rules_id>100002</rules_id>
</active-response>

<active-response>
  <command>lab1-response-playbook</command>
  <location>server</location>
  <rules_id>100010</rules_id>
</active-response>

<active-response>
  <command>lab1-response-playbook</command>
  <location>server</location>
  <rules_id>100011</rules_id>
</active-response>

<active-response>
  <command>host-deny</command>
  <location>local</location>
  <rules_id>100002</rules_id>
  <timeout>1800</timeout>
</active-response>
```

## Vad den gör

- Regel `100001` ska trigga automatisk blockering i 10 minuter.
- Alla alerts med `level 12` eller hogre ska trigga blockering i 30 minuter.
- `lab1-response-playbook` triggas av regel `100001`, `100002`, `100010` och
  `100011` och dokumenterar stegen detektera, analysera, agera och rapportera.
- Regel `100002` triggar dessutom `host-deny` i 30 minuter eftersom den beskriver
  en lyckad SSH-inloggning efter tidigare brute force-forsok.

## Playbook-loggar

Skriptet `scripts/response_playbook.py` laser Wazuh 4.x active response-JSON fran
stdin och skriver:

- en strukturerad JSONL-rapport till `/var/ossec/logs/lab1-response-playbook.jsonl`
- en sammanfattning till `/var/ossec/logs/active-responses.log`

## Viktig anteckning for Docker/WSL

I den har labbmiljon kor Wazuh Manager i Docker. Det betyder att `firewall-drop`
konfigureras korrekt i Wazuh, men att en faktisk host-blockering kan krava extra
behorigheter eller en annan placering av active response-logiken om man vill blockera
trafik pa Ubuntu/WSL-varden i stallet for inne i containern.
