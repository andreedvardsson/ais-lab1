# Testresultat - Labb 1

## Scenario
Testerna genomfördes i den egna labbmiljön mot Ubuntu/WSL2-host med Wazuh-agent.
Följande scenarier testades:
- SSH brute force med Hydra mot `ssh://localhost`
- Portskanning med Nmap mot `localhost`
- FIM-test genom ändring av SSH-konfiguration
- AI-stödd analys av exporterade Wazuh-alerts
- Återinmatning av AI-larm till Wazuh via JSON-logg
- Automatiserad incidentrespons med Wazuh active response och egen playbook

## Förväntat resultat
- SSH brute force skulle trigga en regelbaserad Wazuh-alert.
- FIM-testet skulle trigga filintegritetslarm.
- AI-skriptet skulle hitta avvikande tidsperioder i alertdatan.
- AI-larmen skulle skickas tillbaka till Wazuh och matcha reglerna `100010` och `100011`.
- Nmap kunde bara förväntas synas om någon loggkälla faktiskt samlade in portskanningstelemetri.
- Active response skulle kunna läsa Wazuh 4.x JSON från stdin och skapa en incidentrapport.

## Faktiskt resultat
- Hydra skapade misslyckade SSH-inloggningar i `/var/log/auth.log`.
- Efter att `auth.log` lades till som `localfile` i agenten fångades brute force live.
- Standardregel `5760` utlöstes för SSH authentication failed.
- Egen regel `100001` utlöstes efter fem misslyckade försök från samma käll-IP.
- FIM gav alert `550` för ändring i `/etc/ssh/sshd_config`.
- Nmap gav inget tydligt användbart Wazuh-larm i denna WSL-miljö.
- AI-exporten innehöll 173 alerts.
- `anomaly_detector.py` analyserade 167 tidsfönster och hittade 11 anomalier.
- `alert_manager.py` genererade 6 AI-larm.
- Wazuh-reglerna `100010` och `100011` utlöstes från `/var/log/ai-anomaly-detector.log`.
- `response_playbook.py` testades med simulerade Wazuh active response-events.
- Regel `100001` mappades till automatisk SSH-containment.
- Regel `100010` mappades till kritisk AI-incident och krav på mänsklig granskning.
- Playbooken skrev rapporter till `lab1-response-playbook.jsonl` och
  `active-responses.log`.
- `custom-block.sh` verifierades i dry-run-läge med Wazuh 4.x JSON-format.
- Full host-blockering med `iptables` verifierades inte live eftersom Wazuh
  Manager kör i Docker/WSL2 och blockering då sker i containerns nätverkskontext.

## Jämförelse
| Test | Regelbaserat | AI-stött | Kommentar |
|------|--------------|----------|-----------|
| SSH brute force | Fångades snabbt av `100001` | Fångades i efterhand som avvikande tidsperiod | Regler är snabbast för kända mönster |
| Nmap portscan | Fångades inte tydligt | Fångades inte tydligt | Saknar IDS-/brandväggstelemetri |
| FIM filändring | Fångades av `550` | Påverkade exporterad alertdata | FIM fungerar bäst regelbaserat |
| Långsam brute force | Ej testad live | Ej testad live | Kandidat för längre AI-baslinje |
| Active response | Triggades via regel-ID | Triggades via AI-regel `100010` | Playbooken dokumenterar beslut och åtgärd |
| VG SSH replay | Traditionell regeltröskel nåddes efter 10 sekunder | Near-real-time AI triggade efter 4 sekunder | 60% snabbare i kontrollerat replay-test |
| VG multi-source | Kräver manuell analys av separata SSH- och FIM-larm | `correlation_engine.py` skapade en samlad incident | Korrelerar auth.log, FIM och AI-larm |

## Reflektion
Regelbaserad detektion fungerade bäst för tydliga och kända händelser som SSH
brute force och FIM. AI-detektionen fungerade som ett stöd för att hitta avvikande
tidsperioder i exporterad data, men är inte snabbare än regler i denna implementation
eftersom analysen körs i batch. Testet visade också att ett SIEM bara kan larma på
det som faktiskt loggas och samlas in.

## VG - Near-real-time AI och multi-source-korrelation
Den ursprungliga AI-detektionen var batchbaserad och snabbare än regler endast i
efteranalys. För VG-spåret byggdes därför ett extra near-real-time-test:

- `scripts/realtime_ai_detector.py` läser SSH-fel från `auth.log` eller replay-fil.
- AI-varningen triggar efter 3 misslyckade SSH-försök i ett 120-sekundersfönster.
- Traditionell regel `100001` kräver 5 misslyckade försök i samma tidsfönster.
- Replayfilen `ai-detection/realtime_ssh_replay.log` når AI-tröskeln efter 4
  sekunder och regeltröskeln efter 10 sekunder.
- Förbättring: `(10 - 4) / 10 * 100 = 60%`.
- Reglerna `100012` och `100030` verifierades både med `wazuh-logtest` och som
  riktiga Wazuh-alerts från `/var/log/ai-anomaly-detector.log`.

För korrelation byggdes `scripts/correlation_engine.py`. Den analyserar Wazuh-alerts
och skapar en ny incident om SSH/AI och FIM sker inom samma incidentfönster.
Exemplet `ai-detection/multi_source_sample_alerts.json` ger ett korrelerat
`multi_source_incident` som matchar Wazuh-regel `100030`.

## Del 4 - Responsverifiering
Den automatiserade responsen verifierades med kontrollerade JSON-events i Wazuh
4.x-format. Testet bekräftade att skriptet kan användas av Wazuh active response
utan positionsargument och att det skapar en spårbar incidentrapport.
Detektion, AI-analys och återinmatning till Wazuh testades med riktiga labblarm,
medan själva active response-körningen isolerades till simulerade payloads.

Exempel på verifierad respons:
- `100001` -> `block_source_ip_with_firewall_drop`, timeout 600 sekunder
- `100002` -> `block_source_ip_and_escalate_incident`, timeout 1800 sekunder
- `100010` -> `create_critical_ai_incident`, human review krävs
- `100011` -> `create_high_ai_investigation`
- `custom-block.sh` -> skriver block-/unblock-beslut och kan blockera via `iptables`
