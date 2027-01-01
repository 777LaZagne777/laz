# LAZ — Cheat Sheet 🗒️

Aide-mémoire rapide de **LAZ (LaZagne Tool Kit)**.
Remplace `python3 laz.py` par `laz` si tu as lancé `install.sh`.

---

## 🖥️ Menu interactif

| Action | Touche |
|--------|--------|
| Ouvrir le menu | `laz` (seul) ou `laz -m` |
| Choisir une catégorie | numéro `1`–`10` |
| Ouvrir la fiche d'un outil (+ mini cheat sheet) | son numéro |
| Lancer / utiliser l'outil affiché | `u` |
| Installer l'outil affiché | `i` |
| Rechercher / Vérifier / Tout installer | `s` / `c` / `i` (menu principal) |
| Revenir en arrière | `b` |
| Quitter | `q` |

```bash
laz          # ouvre le menu (en terminal interactif)
laz --list   # forcer la liste complète au lieu du menu
```

---

## 🧭 Navigation & affichage

| Commande | Effet |
|----------|-------|
| `laz` | Liste **tous** les outils, par catégorie |
| `laz --categories` | Liste les 10 catégories disponibles |
| `laz -c <cat>` | Affiche les outils d'**une** catégorie |
| `laz -t <outil>` | Détail d'**un** outil précis |
| `laz -s <mot>` | Recherche par mot-clé (nom + description) |

```bash
laz -c web          # outils web
laz -t nmap         # fiche de nmap
laz -s sql          # tout ce qui contient "sql"
```

---

## ✅ Vérifier ce qui est installé

| Commande | Effet |
|----------|-------|
| `laz --check` | Coche ✓ / ✗ les outils présents dans le `PATH` |
| `laz --check -c <cat>` | Idem pour une seule catégorie |

```bash
laz --check              # état de tous les outils
laz --check -c password  # état des outils de brute-force
```

---

## 📦 Installer les outils manquants

| Commande | Effet |
|----------|-------|
| `laz --install` | **Génère** le `apt install` des outils manquants (n'exécute rien) |
| `laz --install -c <cat>` | Idem, limité à une catégorie |
| `laz --install --run` | **Exécute** l'installation (Kali/Debian, demande confirmation) |
| `laz --install --run --update` | Fait `apt update` puis installe |
| `laz --install --run -y` | Installe sans confirmation |

```bash
laz --install                       # aperçu (sûr) de ce qui serait installé
laz --install -c wireless           # aperçu pour le Wi-Fi
laz --install --run --update        # tout installer (recommandé sur Kali)
laz --install -c web --run -y       # installer la catégorie web, sans question
```

> 🔒 Sans `--run`, LAZ se contente d'**afficher** la commande : copie/colle-la si tu préfères.
> `--run` ne marche que sur une distribution avec `apt` (Kali/Debian/Ubuntu).

---

## 🏳️ Tous les drapeaux

| Flag | Raccourci | Rôle |
|------|-----------|------|
| `--menu` | `-m` | Ouvre le menu interactif |
| `--list` | | Liste complète (désactive le menu auto) |
| `--category` | `-c` | Cible une catégorie |
| `--search` | `-s` | Recherche par mot-clé |
| `--tool` | `-t` | Détail d'un outil |
| `--check` | | Vérifie les installations |
| `--install` | | Génère le `apt install` des manquants |
| `--run` | | Exécute réellement l'install (avec `--install`) |
| `--update` | | `apt update` avant l'install (avec `--install`) |
| `--yes` | `-y` | Pas de confirmation (avec `--run`) |
| `--categories` | | Liste les catégories |
| `--no-banner` | | Masque la bannière ASCII |
| `--no-color` | | Sortie sans couleurs (utile pour rediriger/piper) |
| `--help` | `-h` | Aide |

---

## 🗂️ Catégories

| Clé | Contenu |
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

---

## 🍳 Recettes express

```bash
# Mettre à jour Kali puis installer les outils web qui me manquent
laz --install -c web --run --update

# Exporter la liste d'une catégorie dans un fichier (sans couleurs)
laz -c recon --no-color > recon_tools.txt

# Retrouver un outil dont j'ai oublié le nom exact
laz -s hash

# Voir l'état global de mon arsenal
laz --check --no-banner
```

---

> ⚠️ **Usage éthique uniquement.** LAZ est un aide-mémoire : il décrit et installe
> des outils, il n'attaque rien. À utiliser seulement sur tes propres systèmes ou
> avec autorisation écrite (lab, VM, CTF).
