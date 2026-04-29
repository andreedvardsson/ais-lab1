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

<command>
  <name>custom-block</name>
  <executable>custom-block.sh</executable>
  <timeout_allowed>yes</timeout_allowed>
</command>

<active-response>
  <command>custom-block</command>
  <location>local</location>
  <rules_id>100001</rules_id>
  <timeout>3600</timeout>
</active-response>

<active-response>
  <command>custom-block</command>
  <location>local</location>
  <rules_id>100010</rules_id>
  <timeout>3600</timeout>
</active-response>

<active-response>
  <command>custom-block</command>
  <location>local</location>
  <rules_id>100012</rules_id>
  <timeout>3600</timeout>
</active-response>

<active-response>
  <command>custom-block</command>
  <location>local</location>
  <rules_id>100030</rules_id>
  <timeout>3600</timeout>
</active-response>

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
  <command>lab1-response-playbook</command>
  <location>server</location>
  <rules_id>100012</rules_id>
</active-response>

<active-response>
  <command>lab1-response-playbook</command>
  <location>server</location>
  <rules_id>100030</rules_id>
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
- `custom-block` triggas av regel `100001` och `100010`, laser Wazuh 4.x JSON
  fran stdin, loggar beslutet och forsoker blockera kall-IP med `iptables`.
- `lab1-response-playbook` triggas av regel `100001`, `100002`, `100010` och
  `100011` och dokumenterar stegen detektera, analysera, agera och rapportera.
- VG-tilläggen `100012` och `100030` triggar också playbooken och `custom-block`
  för tidig AI-varning respektive multi-source-korrelation.
- Regel `100002` triggar dessutom `host-deny` i 30 minuter eftersom den beskriver
  en lyckad SSH-inloggning efter tidigare brute force-forsok.

## Playbook-loggar

Skriptet `scripts/response_playbook.py` laser Wazuh 4.x active response-JSON fran
stdin och skriver:

- en strukturerad JSONL-rapport till `/var/ossec/logs/lab1-response-playbook.jsonl`
- en sammanfattning till `/var/ossec/logs/active-responses.log`

Skriptet `scripts/custom-block.sh` skriver dessutom blockeringar till:

- `/var/ossec/logs/active-responses.log`
- `/var/ossec/logs/blocked_ips.json`

## Deployment av egna active response-skript

Skripten ska ligga i Wazuh Managers active response-katalog:

```bash
docker cp scripts/custom-block.sh single-node-wazuh.manager-1:/var/ossec/active-response/bin/custom-block.sh
docker cp scripts/response_playbook.py single-node-wazuh.manager-1:/var/ossec/active-response/bin/response_playbook.py

docker exec -it single-node-wazuh.manager-1 bash -c '
chmod 750 /var/ossec/active-response/bin/custom-block.sh
chmod 750 /var/ossec/active-response/bin/response_playbook.py
chown root:wazuh /var/ossec/active-response/bin/custom-block.sh
chown root:wazuh /var/ossec/active-response/bin/response_playbook.py
/var/ossec/bin/wazuh-control restart
'
```

## Viktig anteckning for Docker/WSL

I den har labbmiljon kor Wazuh Manager i Docker. Det betyder att `firewall-drop`
konfigureras korrekt i Wazuh, men att en faktisk host-blockering kan krava extra
behorigheter eller en annan placering av active response-logiken om man vill blockera
trafik pa Ubuntu/WSL-varden i stallet for inne i containern.
