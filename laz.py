#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LZTK — LaZagne Tool Kit
Référence des outils Kali Linux les plus utilisés.

Usage :
    python3 laz.py                 # ouvre le menu interactif (en terminal)
    python3 laz.py --list          # liste tout, par catégorie
    python3 laz.py -c recon        # filtre par catégorie
    python3 laz.py -s sql          # recherche par mot-clé (nom/desc)
    python3 laz.py --check         # coche les outils installés (Linux)
    python3 laz.py --categories    # liste les catégories disponibles
    python3 laz.py -t nmap         # détail d'un outil précis
    python3 laz.py --install       # génère le apt install des outils manquants
    python3 laz.py --install --run # ...et l'exécute (Kali/Debian, demande confirmation)
    python3 laz.py --install -c web --run -y   # installe une catégorie sans confirmation

Script de documentation / apprentissage. À n'utiliser que sur des systèmes
que tu possèdes ou que tu es explicitement autorisé à tester.
"""

__version__ = "1.0"
__toolname__ = "LZTK — LaZagne Tool Kit"

import argparse
import os
import shutil
import sys

# ---------------------------------------------------------------------------
# Catalogue : {catégorie: [(nom, description, exemple_usage), ...]}
# ---------------------------------------------------------------------------

TOOLS = {
    "recon": [
        ("nmap", "Scanner de ports et de services, détection d'OS/versions.",
         "nmap -sV -sC 10.0.0.5"),
        ("masscan", "Scanner de ports ultra-rapide à l'échelle d'Internet.",
         "masscan 10.0.0.0/24 -p80,443 --rate 1000"),
        ("dnsrecon", "Énumération DNS : transferts de zone, brute-force, SRV.",
         "dnsrecon -d exemple.com"),
        ("dnsenum", "Collecte d'infos DNS et sous-domaines.",
         "dnsenum exemple.com"),
        ("theharvester", "OSINT : emails, sous-domaines, hôtes via sources publiques.",
         "theHarvester -d exemple.com -b all"),
        ("recon-ng", "Framework de reconnaissance OSINT modulaire.",
         "recon-ng"),
        ("amass", "Cartographie de surface d'attaque / énum sous-domaines.",
         "amass enum -d exemple.com"),
        ("whatweb", "Identification des technologies web d'un site.",
         "whatweb https://exemple.com"),
    ],
    "vuln": [
        ("nikto", "Scanner de vulnérabilités de serveurs web.",
         "nikto -h http://10.0.0.5"),
        ("openvas", "Scanner de vulnérabilités complet (Greenbone).",
         "gvm-start"),
        ("wpscan", "Scanner de vulnérabilités WordPress.",
         "wpscan --url https://exemple.com"),
        ("sqlmap", "Détection et exploitation d'injections SQL.",
         "sqlmap -u 'http://cible/p?id=1' --batch"),
        ("nuclei", "Scanner basé sur des templates communautaires.",
         "nuclei -u https://exemple.com"),
    ],
    "web": [
        ("burpsuite", "Proxy d'interception web, scanner, répéteur, intruder.",
         "burpsuite"),
        ("zaproxy", "Proxy/scanner web open-source (OWASP ZAP).",
         "zaproxy"),
        ("gobuster", "Brute-force de répertoires, fichiers, sous-domaines, DNS.",
         "gobuster dir -u http://cible -w wordlist.txt"),
        ("ffuf", "Fuzzer web rapide (répertoires, paramètres, vhosts).",
         "ffuf -u http://cible/FUZZ -w wordlist.txt"),
        ("dirb", "Scanner de contenu web par dictionnaire.",
         "dirb http://cible"),
        ("wfuzz", "Fuzzer web polyvalent pour paramètres et chemins.",
         "wfuzz -w wordlist.txt http://cible/FUZZ"),
    ],
    "exploit": [
        ("metasploit", "Framework d'exploitation (msfconsole) : exploits, payloads, post.",
         "msfconsole"),
        ("searchsploit", "Recherche locale dans Exploit-DB.",
         "searchsploit apache 2.4"),
        ("msfvenom", "Génération de payloads (shellcode, exécutables, etc.).",
         "msfvenom -p linux/x64/shell_reverse_tcp LHOST=... -f elf"),
        ("setoolkit", "Social-Engineer Toolkit (phishing, payloads).",
         "setoolkit"),
    ],
    "password": [
        ("hydra", "Brute-force de services réseau (SSH, FTP, HTTP, etc.).",
         "hydra -l admin -P rockyou.txt ssh://10.0.0.5"),
        ("john", "John the Ripper : casseur de hash hors-ligne.",
         "john --wordlist=rockyou.txt hashes.txt"),
        ("hashcat", "Casseur de hash accéléré GPU.",
         "hashcat -m 0 -a 0 hashes.txt rockyou.txt"),
        ("medusa", "Brute-force parallèle de services d'authentification.",
         "medusa -h 10.0.0.5 -u admin -P rockyou.txt -M ssh"),
        ("crunch", "Générateur de wordlists personnalisées.",
         "crunch 8 8 -o wl.txt"),
        ("hashid", "Identification du type d'un hash.",
         "hashid '5f4dcc3b5aa765d61d8327deb882cf99'"),
    ],
    "wireless": [
        ("aircrack-ng", "Suite d'audit Wi-Fi (capture, crack WEP/WPA).",
         "aircrack-ng capture.cap -w rockyou.txt"),
        ("airmon-ng", "Passage des cartes Wi-Fi en mode monitor.",
         "airmon-ng start wlan0"),
        ("airodump-ng", "Capture de trames et découverte de réseaux Wi-Fi.",
         "airodump-ng wlan0mon"),
        ("reaver", "Attaque WPS (PIN brute-force).",
         "reaver -i wlan0mon -b <BSSID>"),
        ("wifite", "Automatisation d'attaques Wi-Fi.",
         "wifite"),
        ("kismet", "Détecteur/sniffer sans-fil et IDS.",
         "kismet"),
    ],
    "sniffing": [
        ("wireshark", "Analyseur de paquets réseau (GUI).",
         "wireshark"),
        ("tcpdump", "Capture de paquets en ligne de commande.",
         "tcpdump -i eth0 -w capture.pcap"),
        ("ettercap", "Attaques MITM et sniffing sur LAN.",
         "ettercap -G"),
        ("bettercap", "Framework MITM/réseau moderne et scriptable.",
         "bettercap -iface eth0"),
        ("responder", "Empoisonnement LLMNR/NBT-NS, capture de hash.",
         "responder -I eth0"),
    ],
    "post": [
        ("mimikatz", "Extraction de credentials Windows (via Windows/Wine).",
         "mimikatz.exe"),
        ("impacket", "Collection de scripts réseau Windows/AD (psexec, secretsdump...).",
         "impacket-secretsdump domaine/user@cible"),
        ("crackmapexec", "Évaluation post-exploitation de réseaux AD/SMB.",
         "crackmapexec smb 10.0.0.0/24"),
        ("bloodhound", "Cartographie des chemins d'attaque Active Directory.",
         "bloodhound"),
        ("enum4linux", "Énumération d'infos SMB/Samba.",
         "enum4linux -a 10.0.0.5"),
    ],
    "forensics": [
        ("autopsy", "Plateforme d'investigation forensique (GUI).",
         "autopsy"),
        ("volatility", "Analyse de mémoire (dumps RAM).",
         "volatility -f dump.raw imageinfo"),
        ("binwalk", "Analyse et extraction de firmware/fichiers binaires.",
         "binwalk -e firmware.bin"),
        ("foremost", "Récupération de fichiers par signatures (carving).",
         "foremost -i disk.img -o out/"),
        ("exiftool", "Lecture/écriture de métadonnées de fichiers.",
         "exiftool image.jpg"),
    ],
    "reverse": [
        ("ghidra", "Suite de rétro-ingénierie (désassembleur/décompileur).",
         "ghidraRun"),
        ("radare2", "Framework de reverse engineering en ligne de commande.",
         "r2 ./binaire"),
        ("gdb", "Débogueur (souvent avec gef/pwndbg pour l'exploit).",
         "gdb ./binaire"),
        ("strings", "Extraction des chaînes lisibles d'un binaire.",
         "strings ./binaire"),
    ],
}

# Ordre d'affichage + libellés lisibles
CATEGORY_LABELS = {
    "recon":     "Reconnaissance / OSINT",
    "vuln":      "Analyse de vulnérabilités",
    "web":       "Applications web",
    "exploit":   "Exploitation",
    "password":  "Mots de passe / brute-force",
    "wireless":  "Sans-fil (Wi-Fi)",
    "sniffing":  "Sniffing / MITM",
    "post":      "Post-exploitation / Active Directory",
    "forensics": "Forensique",
    "reverse":   "Reverse engineering",
}

# Correspondance nom d'exécutable -> nom du paquet apt, UNIQUEMENT quand ils
# diffèrent. Sinon le paquet porte le même nom que l'outil. Plusieurs outils
# peuvent pointer vers le même paquet (ex : la suite aircrack-ng).
PACKAGES = {
    "openvas": "gvm",
    "metasploit": "metasploit-framework",
    "msfvenom": "metasploit-framework",
    "searchsploit": "exploitdb",
    "setoolkit": "set",
    "airmon-ng": "aircrack-ng",
    "airodump-ng": "aircrack-ng",
    "ettercap": "ettercap-graphical",
    "impacket": "python3-impacket",
    "volatility": "volatility3",
    "exiftool": "libimage-exiftool-perl",
    "strings": "binutils",
}


def pkg_for(tool):
    """Nom du paquet apt pour un outil (par défaut : le nom de l'outil)."""
    return PACKAGES.get(tool, tool)


# Mini cheat sheet par outil : liste de (commande, courte explication).
# Sert dans la fiche du menu et dans `laz -t <outil>`.
CHEATS = {
    # --- recon ---
    "nmap": [
        ("nmap -sV -sC <ip>", "services + scripts par défaut"),
        ("nmap -p- <ip>", "tous les ports TCP"),
        ("nmap -sU --top-ports 20 <ip>", "top 20 ports UDP"),
        ("nmap -A <ip>", "OS + versions + traceroute"),
    ],
    "masscan": [
        ("masscan <cidr> -p1-65535 --rate 1000", "tous les ports"),
        ("masscan <cidr> -p80,443 --rate 10000", "ports web, rapide"),
    ],
    "dnsrecon": [
        ("dnsrecon -d <domaine>", "énumération standard"),
        ("dnsrecon -d <domaine> -t axfr", "test transfert de zone"),
        ("dnsrecon -d <domaine> -D wl.txt -t brt", "brute-force sous-domaines"),
    ],
    "dnsenum": [
        ("dnsenum <domaine>", "énumération complète"),
        ("dnsenum --noreverse <domaine>", "sans reverse DNS"),
    ],
    "theharvester": [
        ("theHarvester -d <domaine> -b all", "toutes les sources"),
        ("theHarvester -d <domaine> -b bing,duckduckgo", "sources ciblées"),
    ],
    "recon-ng": [
        ("recon-ng", "lance le framework"),
        ("marketplace install all", "(console) installe les modules"),
    ],
    "amass": [
        ("amass enum -d <domaine>", "énum passive + active"),
        ("amass enum -passive -d <domaine>", "passive uniquement"),
        ("amass intel -d <domaine>", "renseignement"),
    ],
    "whatweb": [
        ("whatweb <url>", "détection des technologies"),
        ("whatweb -a 3 <url>", "agressivité maximale"),
    ],
    # --- vuln ---
    "nikto": [
        ("nikto -h <url>", "scan de base"),
        ("nikto -h <url> -ssl", "forcer HTTPS"),
        ("nikto -h <url> -o rap.html -Format htm", "rapport HTML"),
    ],
    "openvas": [
        ("sudo gvm-start", "démarre l'interface web"),
        ("sudo gvm-check-setup", "vérifie l'installation"),
    ],
    "wpscan": [
        ("wpscan --url <url>", "scan de base"),
        ("wpscan --url <url> --enumerate u", "énumère les utilisateurs"),
        ("wpscan --url <url> --enumerate vp", "plugins vulnérables"),
    ],
    "sqlmap": [
        ("sqlmap -u '<url?id=1>' --batch", "détection automatique"),
        ("sqlmap -u '<url>' --dbs", "liste les bases"),
        ("sqlmap -u '<url>' -D base --tables", "tables d'une base"),
        ("sqlmap -r requete.txt --batch", "depuis une requête capturée"),
    ],
    "nuclei": [
        ("nuclei -u <url>", "tous les templates"),
        ("nuclei -u <url> -t cves/", "templates CVE"),
        ("nuclei -l urls.txt", "liste d'URL"),
    ],
    # --- web ---
    "burpsuite": [
        ("burpsuite", "lance l'interface"),
        ("proxy 127.0.0.1:8080", "config du navigateur"),
    ],
    "zaproxy": [
        ("zaproxy", "lance l'interface"),
        ("zap.sh -daemon -port 8090", "mode daemon / API"),
    ],
    "gobuster": [
        ("gobuster dir -u <url> -w <wl>", "répertoires / fichiers"),
        ("gobuster dns -d <domaine> -w <wl>", "sous-domaines"),
        ("gobuster vhost -u <url> -w <wl>", "vhosts"),
    ],
    "ffuf": [
        ("ffuf -u <url>/FUZZ -w <wl>", "fuzz de répertoires"),
        ("ffuf -u <url>/FUZZ -w <wl> -mc 200,301", "filtrer par code HTTP"),
        ("ffuf -u <url> -H 'Host: FUZZ.<d>' -w <wl>", "vhosts"),
    ],
    "dirb": [
        ("dirb <url>", "scan par défaut"),
        ("dirb <url> <wl>", "wordlist personnalisée"),
    ],
    "wfuzz": [
        ("wfuzz -w <wl> <url>/FUZZ", "fuzz de chemins"),
        ("wfuzz -c -z range,1-100 <url>?id=FUZZ", "fuzz d'un paramètre"),
    ],
    # --- exploit ---
    "metasploit": [
        ("msfconsole", "ouvre la console"),
        ("search <terme>", "(console) chercher un module"),
        ("use <module>; set RHOSTS <ip>; run", "workflow type"),
    ],
    "searchsploit": [
        ("searchsploit <produit> <version>", "recherche"),
        ("searchsploit -m <id>", "copie l'exploit localement"),
        ("searchsploit -x <id>", "affiche l'exploit"),
    ],
    "msfvenom": [
        ("msfvenom -l payloads", "liste des payloads"),
        ("msfvenom -p <payload> LHOST=<ip> LPORT=<p> -f <fmt>", "générer un payload"),
    ],
    "setoolkit": [
        ("sudo setoolkit", "lance Social-Engineer Toolkit"),
    ],
    # --- password ---
    "hydra": [
        ("hydra -l <user> -P <wl> ssh://<ip>", "brute-force SSH"),
        ("hydra -L users.txt -P pass.txt ftp://<ip>", "FTP multi-users"),
        ("hydra -l admin -P <wl> <ip> http-post-form '...'", "formulaire web"),
    ],
    "john": [
        ("john --wordlist=<wl> hashes.txt", "attaque par dictionnaire"),
        ("john --show hashes.txt", "montrer les mots cassés"),
        ("john --format=<fmt> hashes.txt", "forcer un format"),
    ],
    "hashcat": [
        ("hashcat -m 0 -a 0 hashes rockyou.txt", "MD5, dictionnaire"),
        ("hashcat -m 1000 -a 0 hashes <wl>", "NTLM"),
        ("hashcat -m 0 -a 3 hashes '?a?a?a?a'", "brute-force par masque"),
        ("hashcat --show hashes", "afficher les cassés"),
    ],
    "medusa": [
        ("medusa -h <ip> -u <user> -P <wl> -M ssh", "SSH"),
        ("medusa -H hosts.txt -U users -P pass -M ftp", "multi-hôtes"),
    ],
    "crunch": [
        ("crunch 6 8 -o wl.txt", "longueurs 6 à 8"),
        ("crunch 4 4 0123456789 -o pins.txt", "charset personnalisé"),
    ],
    "hashid": [
        ("hashid '<hash>'", "identifier un hash"),
        ("hashid -m '<hash>'", "avec la référence hashcat"),
    ],
    # --- wireless ---
    "aircrack-ng": [
        ("aircrack-ng capture.cap -w rockyou.txt", "crack WPA/WPA2"),
        ("aircrack-ng -b <bssid> capture.cap", "cibler un BSSID"),
    ],
    "airmon-ng": [
        ("sudo airmon-ng start wlan0", "passer en mode monitor"),
        ("sudo airmon-ng check kill", "tuer les process gênants"),
    ],
    "airodump-ng": [
        ("sudo airodump-ng wlan0mon", "scanner les réseaux"),
        ("sudo airodump-ng -c <ch> --bssid <b> -w cap wlan0mon", "capture ciblée"),
    ],
    "reaver": [
        ("sudo reaver -i wlan0mon -b <bssid> -vv", "attaque WPS (PIN)"),
    ],
    "wifite": [
        ("sudo wifite", "mode automatique"),
        ("sudo wifite --wpa", "cibler uniquement le WPA"),
    ],
    "kismet": [
        ("sudo kismet -c wlan0", "capture sur l'interface"),
    ],
    # --- sniffing ---
    "wireshark": [
        ("wireshark", "interface graphique"),
        ("wireshark -k -i eth0", "capture immédiate"),
    ],
    "tcpdump": [
        ("sudo tcpdump -i eth0", "capture live"),
        ("sudo tcpdump -i eth0 -w cap.pcap", "écrire dans un fichier"),
        ("sudo tcpdump -i eth0 port 80", "filtrer sur un port"),
    ],
    "ettercap": [
        ("sudo ettercap -G", "interface graphique"),
        ("sudo ettercap -T -M arp /// ///", "MITM ARP en CLI"),
    ],
    "bettercap": [
        ("sudo bettercap -iface eth0", "lance bettercap"),
        ("net.probe on; net.recon on", "(console) découverte réseau"),
    ],
    "responder": [
        ("sudo responder -I eth0", "écoute par défaut"),
        ("sudo responder -I eth0 -wF", "WPAD + forcer l'auth"),
    ],
    # --- post ---
    "mimikatz": [
        ("privilege::debug", "(mimikatz) obtenir le privilège"),
        ("sekurlsa::logonpasswords", "(mimikatz) dump des credentials"),
    ],
    "impacket": [
        ("impacket-secretsdump <dom>/<u>:<p>@<ip>", "dump des hashes"),
        ("impacket-psexec <dom>/<u>@<ip>", "exécution distante"),
        ("impacket-GetNPUsers <dom>/ -usersfile u.txt", "AS-REP roasting"),
    ],
    "crackmapexec": [
        ("crackmapexec smb <cidr>", "énumération SMB"),
        ("crackmapexec smb <ip> -u <u> -p <p>", "authentification"),
        ("crackmapexec smb <ip> -u <u> -p <p> --shares", "lister les partages"),
    ],
    "bloodhound": [
        ("sudo neo4j start", "démarrer la base"),
        ("bloodhound", "interface graphique"),
        ("bloodhound-python -d <dom> -u <u> -p <p> -c all", "collecte"),
    ],
    "enum4linux": [
        ("enum4linux -a <ip>", "tout énumérer"),
        ("enum4linux -U <ip>", "utilisateurs uniquement"),
    ],
    # --- forensics ---
    "autopsy": [
        ("autopsy", "lance l'interface web"),
    ],
    "volatility": [
        ("volatility -f dump.raw imageinfo", "détecter le profil"),
        ("volatility -f dump.raw --profile=<p> pslist", "liste des processus"),
        ("volatility -f dump.raw --profile=<p> netscan", "connexions réseau"),
    ],
    "binwalk": [
        ("binwalk firmware.bin", "analyser"),
        ("binwalk -e firmware.bin", "extraire"),
        ("binwalk -Me firmware.bin", "extraction récursive"),
    ],
    "foremost": [
        ("foremost -i disk.img -o out/", "récupération (carving)"),
        ("foremost -t jpg,png -i img -o out/", "types de fichiers précis"),
    ],
    "exiftool": [
        ("exiftool <fichier>", "lire les métadonnées"),
        ("exiftool -all= <fichier>", "effacer les métadonnées"),
    ],
    # --- reverse ---
    "ghidra": [
        ("ghidraRun", "lance Ghidra"),
    ],
    "radare2": [
        ("r2 <bin>", "ouvrir un binaire"),
        ("aaa; afl", "(r2) analyser + lister les fonctions"),
        ("pdf @ main", "(r2) désassembler main"),
    ],
    "gdb": [
        ("gdb ./<bin>", "déboguer"),
        ("break main; run", "(gdb) point d'arrêt + exécution"),
        ("gdb -q ./bin -ex 'disas main'", "désassembler main"),
    ],
    "strings": [
        ("strings <bin>", "extraire les chaînes"),
        ("strings -n 8 <bin>", "chaînes d'au moins 8 caractères"),
    ],
}


def cheats_for(tool):
    """Liste (cmd, note) pour un outil, ou None s'il n'a pas de cheat sheet dédié."""
    return CHEATS.get(tool)


# ---------------------------------------------------------------------------
# Couleurs ANSI (désactivées si sortie non-TTY ou Windows sans support)
# ---------------------------------------------------------------------------

class C:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    DIM = "\033[2m"
    BOLD = "\033[1m"
    END = "\033[0m"

    @classmethod
    def disable(cls):
        for attr in ("HEADER", "BLUE", "GREEN", "YELLOW", "RED", "DIM", "BOLD", "END"):
            setattr(cls, attr, "")


BANNER = r"""
 _            _____
| |      __ _ |__  /   __ _   __ _  _ __    ___
| |     / _` |  / /   / _` | / _` || '_ \  / _ \
| |___ | (_| | / /_  | (_| || (_| || | | ||  __/
|_____| \__,_|/____|  \__,_| \__, ||_| |_| \___|
                             |___/              """


def print_banner():
    print(f"{C.RED}{C.BOLD}{BANNER}{C.END}")
    print(f"{C.YELLOW}{C.BOLD}        ░▒▓ LaZagne Tool Kit ▓▒░{C.END} "
          f"{C.DIM}v{__version__}{C.END}")
    print(f"{C.BLUE}     Référence & installeur des outils Kali Linux{C.END}")
    print(f"{C.DIM}  ⚠  Usage éthique uniquement — systèmes autorisés / labs / CTF.{C.END}\n")


def setup_output():
    """Force la sortie en UTF-8 (sinon la console Windows cp1252 casse sur les
    accents et les symboles ✓/✗)."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, Exception):
        pass


def maybe_disable_colors():
    if not sys.stdout.isatty():
        C.disable()
    elif sys.platform == "win32":
        # Active le support ANSI dans les terminaux Windows récents, sinon coupe.
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            C.disable()


# ---------------------------------------------------------------------------
# Affichage
# ---------------------------------------------------------------------------

def is_installed(tool_name):
    """True si l'exécutable est trouvé dans le PATH."""
    return shutil.which(tool_name) is not None


def print_tool(name, desc, example, check=False, indent="  "):
    status = ""
    if check:
        if is_installed(name):
            status = f" {C.GREEN}[✓ installé]{C.END}"
        else:
            status = f" {C.RED}[✗ absent]{C.END}"
    print(f"{indent}{C.BOLD}{C.BLUE}{name}{C.END}{status}")
    print(f"{indent}  {desc}")
    print(f"{indent}  {C.DIM}$ {example}{C.END}")


def print_cheat(name, fallback_example, indent="  "):
    """Affiche le mini cheat sheet d'un outil (ou son exemple unique à défaut)."""
    print(f"{indent}{C.BOLD}Cheat sheet :{C.END}")
    lines = cheats_for(name)
    if lines:
        for cmd, note in lines:
            suffix = f"   {C.DIM}# {note}{C.END}" if note else ""
            print(f"{indent}  {C.DIM}$ {cmd}{C.END}{suffix}")
    else:
        print(f"{indent}  {C.DIM}$ {fallback_example}{C.END}")


def print_category(cat, tools, check=False):
    label = CATEGORY_LABELS.get(cat, cat)
    print(f"\n{C.HEADER}{C.BOLD}=== {label} ({cat}) ==={C.END}")
    for name, desc, example in tools:
        print_tool(name, desc, example, check=check)


def list_all(check=False):
    for cat in CATEGORY_LABELS:
        if cat in TOOLS:
            print_category(cat, TOOLS[cat], check=check)
    if check:
        print_summary()


def list_category(cat, check=False):
    if cat not in TOOLS:
        print(f"{C.RED}Catégorie inconnue : {cat}{C.END}")
        print("Catégories : " + ", ".join(TOOLS.keys()))
        return
    print_category(cat, TOOLS[cat], check=check)


def search(keyword, check=False):
    kw = keyword.lower()
    found = False
    for cat, tools in TOOLS.items():
        matches = [t for t in tools if kw in t[0].lower() or kw in t[1].lower()]
        if matches:
            found = True
            print_category(cat, matches, check=check)
    if not found:
        print(f"{C.YELLOW}Aucun résultat pour « {keyword} ».{C.END}")


def show_tool(name, check=False):
    name = name.lower()
    for cat, tools in TOOLS.items():
        for t in tools:
            if t[0].lower() == name:
                print(f"\n{C.HEADER}{C.BOLD}{t[0]}{C.END}  "
                      f"{C.DIM}({CATEGORY_LABELS.get(cat, cat)}){C.END}")
                print_tool(*t, check=check, indent="")
                print()
                print_cheat(t[0], t[2], indent="")
                return
    print(f"{C.YELLOW}Outil « {name} » introuvable dans le catalogue.{C.END}")


def list_categories():
    print(f"{C.BOLD}Catégories disponibles :{C.END}")
    for cat in CATEGORY_LABELS:
        if cat in TOOLS:
            n = len(TOOLS[cat])
            print(f"  {C.BLUE}{cat:<10}{C.END} {CATEGORY_LABELS[cat]} "
                  f"{C.DIM}({n} outils){C.END}")


def print_summary():
    total = sum(len(t) for t in TOOLS.values())
    installed = sum(1 for tools in TOOLS.values()
                    for name, _, _ in tools if is_installed(name))
    print(f"\n{C.BOLD}Résumé : {C.GREEN}{installed}{C.END}{C.BOLD}"
          f"/{total} outils détectés dans le PATH.{C.END}")


# ---------------------------------------------------------------------------
# Installation (génération de la commande apt + exécution optionnelle)
# ---------------------------------------------------------------------------

def missing_packages(cats=None):
    """Liste dédupliquée des paquets apt pour les outils NON installés,
    éventuellement restreinte à certaines catégories."""
    pkgs, seen = [], set()
    for cat, tools in TOOLS.items():
        if cats and cat not in cats:
            continue
        for name, _desc, _ex in tools:
            if not is_installed(name):
                p = pkg_for(name)
                if p not in seen:
                    seen.add(p)
                    pkgs.append(p)
    return pkgs


def do_install(cats=None, run=False, assume_yes=False, update=False):
    pkgs = missing_packages(cats)
    scope = f" (catégorie : {cats[0]})" if cats else ""

    if not pkgs:
        print(f"{C.GREEN}Tous les outils ciblés{scope} sont déjà installés.{C.END}")
        return

    install_cmd = ["sudo", "apt", "install", "-y"] + pkgs
    print(f"{C.BOLD}Paquets manquants{scope} ({len(pkgs)}) :{C.END}")
    print(f"  {C.YELLOW}{' '.join(pkgs)}{C.END}")
    print(f"\n{C.BOLD}Commande{' (précédée de apt update)' if update else ''} :{C.END}")
    if update:
        print(f"  {C.DIM}$ sudo apt update{C.END}")
    print(f"  {C.DIM}$ {' '.join(install_cmd)}{C.END}")

    if not run:
        print(f"\n{C.DIM}(copie/colle la commande sur ta Kali, "
              f"ou relance avec --run pour l'exécuter){C.END}")
        return

    # --- Exécution réelle ---
    if shutil.which("apt") is None:
        print(f"\n{C.RED}apt introuvable : --run ne fonctionne que sur "
              f"Debian/Kali/Ubuntu.{C.END}")
        return

    if not assume_yes:
        try:
            ans = input("\nLancer l'installation maintenant ? [o/N] ").strip().lower()
        except EOFError:
            ans = ""
        if ans not in ("o", "oui", "y", "yes"):
            print("Annulé.")
            return

    import subprocess
    try:
        if update:
            print(f"{C.BLUE}Mise à jour de l'index des paquets (apt update)…{C.END}")
            subprocess.run(["sudo", "apt", "update"])
        print(f"{C.BLUE}Installation via apt…{C.END}")
        result = subprocess.run(install_cmd)
        if result.returncode == 0:
            print(f"{C.GREEN}Terminé.{C.END}")
        else:
            print(f"{C.RED}apt a retourné le code {result.returncode}.{C.END}")
    except FileNotFoundError:
        print(f"{C.RED}Impossible de lancer sudo/apt.{C.END}")
    except Exception as e:  # noqa: BLE001
        print(f"{C.RED}Erreur : {e}{C.END}")


# ---------------------------------------------------------------------------
# Menu interactif (panneau numéroté)
# ---------------------------------------------------------------------------

CAT_KEYS = [c for c in CATEGORY_LABELS if c in TOOLS]


class _Quit(Exception):
    """Signal interne pour quitter le menu depuis n'importe quel sous-menu."""


def _clear():
    """Efface l'écran pour l'effet « panneau » (uniquement en interactif)."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")
    else:
        print("\n" + "-" * 60)


def _ask(prompt_text):
    try:
        return input(prompt_text).strip()
    except (EOFError, KeyboardInterrupt):
        raise _Quit


def _pause():
    _ask(f"\n{C.DIM}[Entrée] pour continuer…{C.END}")


def _header():
    _clear()
    print_banner()


def install_single(name):
    """Propose d'installer un seul outil."""
    if is_installed(name):
        print(f"{C.GREEN}{name} est déjà installé.{C.END}")
        return
    pkg = pkg_for(name)
    cmd = ["sudo", "apt", "install", "-y", pkg]
    print(f"\n{C.BOLD}Commande :{C.END}  {C.DIM}$ {' '.join(cmd)}{C.END}")
    if shutil.which("apt") is None:
        print(f"{C.RED}apt introuvable : copie cette commande sur ta Kali/Debian.{C.END}")
        return
    if _ask(f"Installer '{pkg}' maintenant ? [o/N] ").lower() not in ("o", "oui", "y", "yes"):
        print("Annulé.")
        return
    import subprocess
    subprocess.run(cmd)


def use_tool(name, example):
    """Lance l'outil avec des arguments saisis par l'utilisateur."""
    if not is_installed(name):
        print(f"{C.RED}{name} n'est pas installé.{C.END} "
              f"Choisis 'i' pour l'installer d'abord.")
        return
    print(f"\n{C.DIM}Exemple : {example}{C.END}")
    print(f"{C.DIM}Saisis les arguments (vide = lancer tel quel, "
          f"'-h' pour l'aide). Ajoute 'sudo ' devant si besoin de root.{C.END}")
    raw = _ask(f"{C.BOLD}{name}{C.END} ")

    import shlex
    import subprocess
    try:
        parts = shlex.split(raw, posix=(os.name != "nt"))
    except ValueError:
        parts = raw.split()

    if parts and parts[0] == "sudo":
        argv = ["sudo", name] + parts[1:]
    else:
        argv = [name] + parts

    print(f"{C.BLUE}Lancement : {' '.join(argv)}{C.END}\n")
    try:
        subprocess.run(argv)
    except FileNotFoundError:
        print(f"{C.RED}Impossible de lancer '{name}'.{C.END}")
    except KeyboardInterrupt:
        print(f"\n{C.DIM}{name} interrompu.{C.END}")
    except Exception as e:  # noqa: BLE001
        print(f"{C.RED}Erreur : {e}{C.END}")


def menu_tool(cat, tool):
    name, desc, example = tool
    while True:
        _header()
        print(f"\n{C.HEADER}{C.BOLD}{name}{C.END}  "
              f"{C.DIM}({CATEGORY_LABELS[cat]}){C.END}\n")
        installed = is_installed(name)
        state = f"{C.GREEN}installé ✓{C.END}" if installed else f"{C.RED}absent ✗{C.END}"
        print(f"  État        : {state}")
        print(f"  Paquet apt  : {pkg_for(name)}")
        print(f"  Description : {desc}")
        print()
        print_cheat(name, example, indent="  ")
        extra = f" {C.DIM}(déjà présent){C.END}" if installed else ""
        run_extra = "" if installed else f" {C.DIM}(à installer d'abord){C.END}"
        print(f"\n  {C.GREEN}u{C.END}) Utiliser / lancer l'outil{run_extra}")
        print(f"  {C.GREEN}i{C.END}) Installer cet outil{extra}")
        print(f"  {C.GREEN}b{C.END}) Retour")
        print(f"  {C.GREEN}q{C.END}) Quitter")
        choice = _ask(f"\n{C.BOLD}›{C.END} ").lower()
        if choice in ("b", "back", "0", ""):
            return
        if choice in ("q", "quit", "exit"):
            raise _Quit
        if choice == "u":
            use_tool(name, example)
            _pause()
        elif choice == "i":
            install_single(name)
            _pause()


def menu_category(cat):
    tools = TOOLS[cat]
    while True:
        _header()
        print(f"\n{C.HEADER}{C.BOLD}{CATEGORY_LABELS[cat]}{C.END} "
              f"{C.DIM}({cat}){C.END}\n")
        for i, (name, desc, _ex) in enumerate(tools, 1):
            mark = f"{C.GREEN}✓{C.END}" if is_installed(name) else f"{C.RED}✗{C.END}"
            print(f"  {C.BLUE}{i:>2}{C.END}) [{mark}] {C.BOLD}{name}{C.END} — {desc}")
        print(f"\n  {C.GREEN} i{C.END}) Installer les outils manquants de cette catégorie")
        print(f"  {C.GREEN} b{C.END}) Retour au menu principal")
        print(f"  {C.GREEN} q{C.END}) Quitter")
        choice = _ask(f"\n{C.BOLD}›{C.END} ").lower()
        if choice in ("b", "back", "0", ""):
            return
        if choice in ("q", "quit", "exit"):
            raise _Quit
        if choice == "i":
            _header()
            print()
            do_install([cat], run=False)
            print(f"\n{C.DIM}Pour installer réellement : "
                  f"laz --install -c {cat} --run --update{C.END}")
            _pause()
        elif choice.isdigit() and 1 <= int(choice) <= len(tools):
            menu_tool(cat, tools[int(choice) - 1])


def menu_main():
    try:
        while True:
            _header()
            print(f"\n{C.BOLD}Menu principal — choisis une catégorie :{C.END}\n")
            for i, cat in enumerate(CAT_KEYS, 1):
                print(f"  {C.BLUE}{i:>2}{C.END}) {CATEGORY_LABELS[cat]} "
                      f"{C.DIM}({len(TOOLS[cat])}){C.END}")
            print(f"\n  {C.GREEN} s{C.END}) Rechercher un outil par mot-clé")
            print(f"  {C.GREEN} c{C.END}) Vérifier quels outils sont installés")
            print(f"  {C.GREEN} i{C.END}) Installer TOUS les outils manquants")
            print(f"  {C.GREEN} q{C.END}) Quitter")
            choice = _ask(f"\n{C.BOLD}Ton choix ›{C.END} ").lower()

            if choice in ("q", "quit", "exit"):
                raise _Quit
            elif choice == "s":
                kw = _ask("Mot-clé › ")
                if kw:
                    _header()
                    print()
                    search(kw, check=True)
                    _pause()
            elif choice == "c":
                _header()
                print()
                list_all(check=True)
                _pause()
            elif choice == "i":
                _header()
                print()
                do_install(None, run=False)
                print(f"\n{C.DIM}Pour installer réellement : "
                      f"laz --install --run --update{C.END}")
                _pause()
            elif choice.isdigit() and 1 <= int(choice) <= len(CAT_KEYS):
                menu_category(CAT_KEYS[int(choice) - 1])
            # tout autre choix : on réaffiche le menu
    except _Quit:
        print(f"\n{C.GREEN}À bientôt — hack responsibly. 🛡️{C.END}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        prog="laz",
        description="LZTK — LaZagne Tool Kit : référence des outils Kali Linux les plus utilisés.",
        epilog="Exemples : python3 laz.py --check -c web  |  "
               "python3 laz.py --install -c wireless --run",
    )
    parser.add_argument("-m", "--menu", action="store_true",
                        help="Ouvrir le menu interactif numéroté")
    parser.add_argument("--list", action="store_true",
                        help="Lister tous les outils (désactive le menu auto)")
    parser.add_argument("--no-banner", action="store_true", help="Masquer la bannière")
    parser.add_argument("-c", "--category", help="Filtrer par catégorie")
    parser.add_argument("-s", "--search", help="Rechercher par mot-clé (nom/description)")
    parser.add_argument("-t", "--tool", help="Afficher le détail d'un outil précis")
    parser.add_argument("--check", action="store_true",
                        help="Vérifier quels outils sont installés (via le PATH)")
    parser.add_argument("--install", action="store_true",
                        help="Générer le apt install des outils manquants "
                             "(respecte -c pour cibler une catégorie)")
    parser.add_argument("--run", action="store_true",
                        help="Avec --install : exécuter réellement apt (Kali/Debian)")
    parser.add_argument("--update", action="store_true",
                        help="Avec --install : faire 'apt update' avant l'installation")
    parser.add_argument("-y", "--yes", action="store_true",
                        help="Avec --install --run : ne pas demander de confirmation")
    parser.add_argument("--categories", action="store_true",
                        help="Lister les catégories disponibles")
    parser.add_argument("--no-color", action="store_true", help="Désactiver les couleurs")
    args = parser.parse_args()

    setup_output()

    if args.no_color:
        C.disable()
    else:
        maybe_disable_colors()

    # Menu interactif : explicitement demandé (-m), ou « laz » seul dans un
    # terminal interactif (aucune action + entrée/sortie sur un TTY).
    no_action = not any([args.category, args.search, args.tool, args.check,
                         args.install, args.categories, args.list])
    want_menu = args.menu or (no_action and sys.stdin.isatty() and sys.stdout.isatty())
    if want_menu:
        menu_main()
        return

    if not args.no_banner:
        print_banner()

    if args.install:
        cats = None
        if args.category:
            if args.category not in TOOLS:
                print(f"{C.RED}Catégorie inconnue : {args.category}{C.END}")
                print("Catégories : " + ", ".join(TOOLS.keys()))
                return
            cats = [args.category]
        do_install(cats, run=args.run, assume_yes=args.yes, update=args.update)
    elif args.categories:
        list_categories()
    elif args.tool:
        show_tool(args.tool, check=args.check)
    elif args.search:
        search(args.search, check=args.check)
    elif args.category:
        list_category(args.category, check=args.check)
    else:
        list_all(check=args.check)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrompu.")
        sys.exit(130)
