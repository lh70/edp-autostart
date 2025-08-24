import subprocess
import socket
import logging
import traceback
import sys

from pathlib import Path


"""
Dieses Skript testet die Verbindung zum Edp-Server und startet dann EDP.

Um komplette Konnektivität zu gewährleisten wird die TCP Verbindung auf alle nötigen Ports getestet.

Getestet wird die Verbindung auf: EDPweb, EDP-Server, und Datenbank.

Das Skript startet EDP als "detached process" also eigenständiger Prozess und beendet sich dann selber.

Zur Nutzung in folgendem Setup entworfen:
  VPN im Autostart -> sodass die Verbindung automatisch beim Windows Start hergestellt wird.
  Dieses Skript im Autostart -> sodass EDP gestartet wird nachdem die Verbindung zum Server (durch den VPN) vorhanden ist.
"""



### Configuration ###
ELP_PATH = "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
EDP_SERVER_ADDRESS = "192.168.2.163"
EDP_WEB_PORT = 80
EDP_SERVER_PORT = 2200
EDP_DB_PORT = 3050



### Logging Setup ###
file_dir = Path(__file__).parent

LOGFILE_PATH = (file_dir / 'log.txt').absolute()

# logging to logfile
logging.basicConfig(filename=LOGFILE_PATH,
                    filemode='w', # probably not the best idea to write and not append, but I want low maintenance :)
                    format='%(asctime)s,%(msecs)d %(name)s %(levelname)s %(message)s',
                    datefmt='%H:%M:%S',
                    level=logging.DEBUG)

# add pass through of log messages to console output
root = logging.getLogger()
root.setLevel(logging.DEBUG)

handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.DEBUG)
handler.setFormatter(logging.Formatter('%(message)s'))
root.addHandler(handler)



### Functions ###
def is_tcp_connection_possible(address: str, port: int):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.connect((address, port))
        s.settimeout(5)  # check for at most 5 seconds
    except (TimeoutError, ConnectionRefusedError):
        raise
    finally:  # always executes, even with return statements in the try or except
        s.close()

def start_edp(edp_path) -> None:
    subprocess.Popen([edp_path], creationflags=subprocess.DETACHED_PROCESS, shell=True)

def show_logfile() -> None:
    logging.info("Logfile wird geoeffnet")
    subprocess.Popen(["start", str(LOGFILE_PATH)], creationflags=subprocess.DETACHED_PROCESS, shell=True)

def main() -> None:
    logging.info("Dieses Skript wartet auf eine Verbindung zum EDP Server.")
    logging.info("Der VPN sollte automatisch starten und eine Verbindung herstellen.")
    print("")  # newline
    logging.info("Bitte warten Sie bis die Verbindung hergestellt ist:")

    while True:
        try:
            for port in (EDP_WEB_PORT, EDP_SERVER_PORT, EDP_DB_PORT):
                is_tcp_connection_possible(EDP_SERVER_ADDRESS, port)

            print("")
            logging.info("Verbindung zum EDP Server ist vorhanden. EDP wird gestartet.")
            start_edp(ELP_PATH)
            logging.info("EDP erfolgreich gestartet. Skript wird beendet.")
            break
        except TimeoutError:  # connection is not (yet) available
            print(".", end="")  # add one dot per check
        except ConnectionRefusedError as ex:  # target machine is available, but webservice is not running (port closed)
            print("")
            logging.warning("Server is erreichbar, aber EDP Server Applikation ist nicht gestartet")
            logging.warning(f"Aufgetretener Fehler: {ex}")
            logging.warning("Deshalb wird der EDP Client jetzt nicht gestartet. Bitte wenden Sie sich an ihren Admin des Vertrauens.")
            show_logfile()
            break


### Main Execution Encapsulated In Logging ###
try:
    main()
except KeyboardInterrupt as e:
    logging.info("User hit ctrl+c, quitting without starting edp.")
except Exception as e:
    print("")  # newline
    logging.error(f"unexpected exception happened: {e}, quitting without starting edp.")
    logging.error(f"traceback: \n{traceback.format_exc()}")
    show_logfile()
