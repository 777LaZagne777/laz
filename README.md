<div align="center">

# 🐍 LAZ — LaZagne Tool Kit

**Aide-mémoire et installeur en ligne de commande des outils de sécurité les plus utilisés sur Kali Linux.**

![Python](https://img.shields.io/badge/python-3.7%2B-blue)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-actif-success)

</div>

---

> ⚠️ **Outil de documentation / apprentissage.**
> LAZ **n'exécute aucune attaque** et **ne génère aucun payload** : il *décrit* des outils
> et aide à les *installer*. À utiliser **uniquement** sur des systèmes que tu possèdes ou
> que tu es **explicitement autorisé** à tester (ton lab, des VM isolées, des CTF).
> L'utilisation contre des systèmes tiers sans autorisation est **illégale**.

> ℹ️ LAZ n'est **pas** le projet *LaZagne* (récupération de mots de passe) ni un générateur
> de backdoors. C'est un catalogue / aide-mémoire indépendant.

---

## 📑 Sommaire

- [Présentation](#-présentation)
- [Fonctionnalités](#-fonctionnalités)
- [Aperçu](#-aperçu)
- [Prérequis](#-prérequis)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Options](#-options)
- [Catégories](#-catégories)
- [Comment fonctionne `--install`](#-comment-fonctionne---install)
- [Étendre le catalogue](#-étendre-le-catalogue)
- [FAQ](#-faq)
- [Contribuer](#-contribuer)
- [Licence](#-licence)

---

## 🎯 Présentation

**LAZ** catalogue une cinquantaine d'outils de sécurité Kali rangés en **10 catégories**
(reconnaissance, web, mots de passe, forensique, reverse engineering…). Pour chaque outil,
il donne une **description courte** et un **exemple de commande**, détecte s'il est déjà
installé, et peut **générer ou lancer l'installation `apt`** des outils qui te manquent.

C'est l'outil idéal pour :
- 🧠 **apprendre** quels outils existent et à quoi ils servent ;
- 🔎 **retrouver** rapidement la syntaxe d'un outil ;
- 📦 **remonter un environnement** Kali après une réinstallation, sans se rappeler de chaque nom de paquet.

## ✨ Fonctionnalités

- 🖥️ **Menu interactif numéroté** — lancé en tapant simplement `laz`
- 📚 Catalogue de **~54 outils** en **10 catégories**
- 🔎 **Recherche** par mot-clé et **fiche détaillée** par outil
- ✅ **Détection** des outils déjà présents dans le `PATH` (`--check`)
- 📦 **Génération** du `apt install` des outils manquants, avec **mapping exécutable → paquet** et **dédoublonnage**
- ⚙️ **Installation réelle** optionnelle (`--run`, `--update`, `-y`) sur Kali/Debian
- 🎨 Sortie **colorée** (désactivable), compatible Windows et Linux
- 🪶 **Zéro dépendance** : bibliothèque standard Python uniquement

## 👀 Aperçu

```text
 _            _____
| |      __ _ |__  /   __ _   __ _  _ __    ___
| |     / _` |  / /   / _` | / _` || '_ \  / _ \
| |___ | (_| | / /_  | (_| || (_| || | | ||  __/
|_____| \__,_|/____|  \__,_| \__, ||_| |_| \___|
                             |___/
        ░▒▓ LaZagne Tool Kit ▓▒░ v1.0
     Référence & installeur des outils Kali Linux
  ⚠  Usage éthique uniquement — systèmes autorisés / labs / CTF.

=== Mots de passe / brute-force (password) ===
  hydra [✓ installé]
    Brute-force de services réseau (SSH, FTP, HTTP, etc.).
    $ hydra -l admin -P rockyou.txt ssh://10.0.0.5
  hashcat [✗ absent]
    Casseur de hash accéléré GPU.
    $ hashcat -m 0 -a 0 hashes.txt rockyou.txt
```

## 🧩 Prérequis

| Besoin | Détail |
|--------|--------|
| **Python** | 3.7 ou plus (aucune dépendance externe) |
| **apt** | Seulement pour `--install --run` (Kali, Debian, Ubuntu…) |
| **OS** | Fonctionne sur Linux **et** Windows (sur Windows, `--install` sert à *générer* la commande à coller sur Kali) |

## 📥 Installation

### Méthode 1 — Installation système (recommandée sur Kali)

```bash
git clone https://github.com/777LaZagne777/laz.git
cd laz
chmod +x install.sh
./install.sh          # crée la commande `laz` dans /usr/local/bin
```

Ensuite, `laz` est disponible partout :

```bash
laz --categories
```

### Méthode 2 — Sans installation

```bash
git clone https://github.com/777LaZagne777/laz.git
cd laz
python3 laz.py
```

## 🚀 Utilisation

### Mode interactif (le plus simple)

Tape simplement :

```bash
laz
```

Un **menu numéroté** s'ouvre : choisis une catégorie (1-10), parcours les outils
(avec leur état ✓/✗) et ouvre la fiche d'un outil. Chaque fiche affiche un **mini
cheat sheet** (commandes courantes) et propose de **lancer l'outil** (`u`, avec tes
propres arguments) ou de **l'installer** (`i`). Au menu principal : `s` rechercher,
`c` vérifier les installations, `i` tout installer, `b` revenir, `q` quitter.

```text
Menu principal — choisis une catégorie :

   1) Reconnaissance / OSINT (8)
   2) Analyse de vulnérabilités (5)
   ...
   5) Mots de passe / brute-force (6)

   s) Rechercher un outil par mot-clé
   c) Vérifier quels outils sont installés
   i) Installer TOUS les outils manquants
   q) Quitter
```

### Mode ligne de commande

```bash
laz -m                           # forcer le menu interactif
laz --list                       # lister tous les outils (sans le menu)
laz --categories                 # liste les catégories
laz -c web                       # outils d'une catégorie
laz -s sql                       # recherche par mot-clé
laz -t nmap                      # détail d'un outil
laz --check                      # coche les outils installés
laz --install                    # génère le apt install des manquants
laz --install --run --update     # installe réellement (apt update + install)
laz --install -c wireless --run -y   # installe une catégorie sans confirmation
```

> 💡 `laz` seul ouvre le menu **uniquement en terminal interactif** ; redirigé ou
> piped (`laz | …`), il bascule automatiquement sur la liste complète.

> 📄 Un **[cheat sheet complet](CHEATSHEET.md)** est disponible pour un rappel rapide.

## 🏳️ Options

| Flag | Raccourci | Description |
|------|-----------|-------------|
| `--menu` | `-m` | Ouvrir le menu interactif numéroté |
| `--list` | | Lister tous les outils (désactive le menu auto) |
| `--category` | `-c` | Filtrer par catégorie |
| `--search` | `-s` | Rechercher par mot-clé (nom + description) |
| `--tool` | `-t` | Afficher le détail d'un outil |
| `--check` | | Vérifier quels outils sont installés (via le `PATH`) |
| `--install` | | Générer le `apt install` des outils manquants |
| `--run` | | Exécuter réellement l'installation (avec `--install`) |
| `--update` | | Faire `apt update` avant l'installation (avec `--install`) |
| `--yes` | `-y` | Ne pas demander de confirmation (avec `--run`) |
| `--categories` | | Lister les catégories disponibles |
| `--no-banner` | | Masquer la bannière ASCII |
| `--no-color` | | Désactiver les couleurs (pratique pour rediriger la sortie) |
| `--help` | `-h` | Afficher l'aide |

## 🗂️ Catégories

| Clé | Libellé |
|-----|---------|
| `recon` | Reconnaissance / OSINT |
| `vuln` | Analyse de vulnérabilités |
| `web` | Applications web |
| `exploit` | Exploitation |
| `password` | Mots de passe / brute-force |
| `wireless` | Sans-fil (Wi-Fi) |
| `sniffing` | Sniffing / MITM |
| `post` | Post-exploitation / Active Directory |
| `forensics` | Forensique |
| `reverse` | Reverse engineering |

## ⚙️ Comment fonctionne `--install`

1. LAZ parcourt les outils (de la catégorie ciblée, ou de tout le catalogue).
2. Il garde ceux **absents** du `PATH`.
3. Il traduit chaque nom d'exécutable en **nom de paquet `apt`** grâce au dictionnaire
   `PACKAGES` (ex : `searchsploit` → `exploitdb`, `exiftool` → `libimage-exiftool-perl`).
4. Il **dédoublonne** (ex : `airmon-ng`, `airodump-ng`, `aircrack-ng` → un seul paquet `aircrack-ng`).
5. Il affiche la commande. Avec `--run`, il l'exécute (précédée de `apt update` si `--update`).

```text
$ laz --install -c exploit --update
Paquets manquants (catégorie : exploit) (3) :
  metasploit-framework exploitdb set

Commande (précédée de apt update) :
  $ sudo apt update
  $ sudo apt install -y metasploit-framework exploitdb set
```

## 🛠️ Étendre le catalogue

Le catalogue est un simple dictionnaire `TOOLS` en haut de `laz.py` :

```python
TOOLS = {
    "recon": [
        # (nom_exécutable, description, exemple_de_commande)
        ("nmap", "Scanner de ports et de services…", "nmap -sV -sC 10.0.0.5"),
    ],
}
```

Pour ajouter un outil : ajoute un tuple dans la bonne catégorie.
Si le **nom du paquet `apt` diffère** du nom de l'exécutable, ajoute une entrée dans `PACKAGES` :

```python
PACKAGES = {
    "mon-outil": "le-paquet-apt",
}
```

## ❓ FAQ

**LAZ installe-t-il automatiquement les outils ?**
Non par défaut : `--install` **affiche** seulement la commande. Il faut ajouter `--run` pour exécuter (et ça ne marche que sur une distro `apt`).

**Ça marche sur Windows ?**
Oui pour consulter le catalogue et **générer** la commande d'install. L'exécution (`--run`) nécessite `apt` (donc Kali/Debian, éventuellement via WSL).

**Pourquoi certains outils restent "absent" même installés ?**
La détection se base sur le nom d'exécutable principal. Quelques outils (ex : metasploit) exposent d'autres binaires (`msfconsole`) ; ça n'empêche pas `--install` de cibler le bon paquet.

## 🤝 Contribuer

Les contributions sont bienvenues ! Pour ajouter des outils ou corriger le mapping des paquets :

1. Fork le dépôt
2. Crée une branche (`git checkout -b ajout-outil-x`)
3. Modifie `TOOLS` / `PACKAGES` dans `laz.py`
4. Ouvre une Pull Request

## 📜 Licence

Distribué sous licence **MIT** — voir [LICENSE](LICENSE).

---

<div align="center">
<sub>Fait pour apprendre la sécurité offensive de façon responsable. Hack responsibly. 🛡️</sub>
</div>
