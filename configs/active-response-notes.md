# Active Response Notes

## Konfiguration som används i Del 2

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
```

## Vad den gör

- Regel `100001` ska trigga automatisk blockering i 10 minuter.
- Alla alerts med `level 12` eller hogre ska trigga blockering i 30 minuter.

## Viktig anteckning for Docker/WSL

I den har labbmiljon kor Wazuh Manager i Docker. Det betyder att `firewall-drop`
konfigureras korrekt i Wazuh, men att en faktisk host-blockering kan krava extra
behorigheter eller en annan placering av active response-logiken om man vill blockera
trafik pa Ubuntu/WSL-varden i stallet for inne i containern.
