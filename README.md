# UNI-SECURE — étape 1

Mini-application pédagogique de sécurité des bases de données universitaires.

## Prérequis
- Python 3.10 ou plus récent
- pip

## Installation

```bash
# 1. Créer et activer un environnement virtuel (recommandé)
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# 2. Installer Flask
pip install -r requirements.txt

# 3. Lancer l'application
python app.py
```

Ouvrir ensuite http://127.0.0.1:5000

La base SQLite est créée automatiquement dans `instance/uni_secure.db`
avec des données entièrement fictives.

## Étape 1 incluse
- Dashboard bleu et blanc
- Schéma relationnel SQLite : users, students, grades, audit_logs
- Données de démonstration
- Indicateurs et journal d'activité

## Important
Cette première étape est un prototype local. L'authentification, les permissions,
les expériences SQL Injection et l'assistant IA seront ajoutés dans les étapes
suivantes. Ne pas exposer ce serveur sur Internet.
