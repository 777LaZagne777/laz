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
        print(f"  Exemple     : {C.DIM}$ {example}{C.END}")
        extra = f" {C.DIM}(déjà présent){C.END}" if installed else ""
        print(f"\n  {C.GREEN}i{C.END}) Installer cet outil{extra}")
        print(f"  {C.GREEN}b{C.END}) Retour")
        print(f"  {C.GREEN}q{C.END}) Quitter")
        choice = _ask(f"\n{C.BOLD}›{C.END} ").lower()
        if choice in ("b", "back", "0", ""):
            return
        if choice in ("q", "quit", "exit"):
            raise _Quit
        if choice == "i":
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
