# edp-autostart
Dieses Repo enthält ein Skript welches auf Konnektivität zum EDP Server wartet und dann ELP startet.

#### Für folgendes Scenario wurde dieses Skript entwickelt
Ein ELW Rechner hat OpenVPN eingerichtet, welches automatisch mit Windows startet und sich verbindet.

ELP muss folglich nach dem VPN gestartet werden, da wir die Fehlermeldung und lange Wartezeit bis zum Retry
bei "keine Verbindung zum Server möglich" verhindern wollen.

#### Folgende Probleme werden hiermit umgangen
Fehler "keine Verbindung zum Server möglich" beim ELP Start. (durch Warten auf Konnektivität)

Netzwerk-Cache Fehler, sodass ELP trotz vorhandener Konnektivität den Server nicht findet. 
(durch Testen/Öffnen der nötigen TCP Verbindungen mit diesem Skript)

#### Setup
Konfiguriere den ELP Pfad und die drei Ports.

Installiere eine aktuelle Python 3 Version.

Erstelle eine Autostart-Verknüpfung für das Skript.
