# MovieMatch

Application collaborative de recommandation de films pour les groupes.

Projet annuel - Mastere Intelligence Artificielle et Big Data - ESGI.

## 1. Presentation

MovieMatch aide un groupe de personnes a choisir un film en tenant
compte des preferences de chaque participant.

Contrairement a une recommandation individuelle, MovieMatch cherche
un compromis collectif afin de satisfaire le groupe tout en limitant
l'insatisfaction des participants les moins satisfaits.

## 2. Fonctionnalites

- Creation et partage d'une room collaborative.
- Participation de plusieurs utilisateurs.
- Selection des genres preferes.
- Description libre du film recherche.
- Recommandations personnalisees pour le groupe.
- Scores de compatibilite individuels et collectifs.
- Explications des recommandations par genres dans le moteur V1.
- Affichage des affiches et des synopsis.
- Vote collectif et selection du film final.

## 3. Architecture technique

```mermaid
flowchart LR
    U[Participants] --> F[React / TypeScript]
    F <-->|REST API| B[FastAPI Backend]
    B --> R[Room Management]
    B --> V1[V1 Genre Recommender]
    B <-->|HTTP| V2[V2 Semantic AI Service]
    V1 --> D[MovieLens Data]
    V2 --> E[Movie Catalog and Embeddings]
    V2 --> M[Multilingual E5]
```

L'application repose sur trois composants principaux :

- Frontend React : interface utilisateur et parcours collaboratif.
- Backend FastAPI : gestion des rooms, des preferences, des votes
  et des recommandations V1.
- Microservice IA : recommandations semantiques V2, independantes
  du backend principal.

## 4. Technologies

| Technologie | Utilisation |
|---|---|
| Python | Backend et intelligence artificielle |
| FastAPI | API REST |
| React / TypeScript | Interface utilisateur |
| Vite | Developpement et compilation frontend |
| Pandas / NumPy | Traitement des donnees |
| Scikit-learn | Similarite cosinus et moteur V1 |
| Sentence Transformers | Recommandation semantique |
| PyTorch CPU | Inference du modele E5 |
| Docker | Conteneurisation du microservice IA |
| Terraform | Infrastructure as Code |
| Azure App Service | Infrastructure backend |
| Azure Blob Storage | Infrastructure frontend |
| GitHub Actions | Integration et deploiement |
| Pytest | Tests automatises |
| Ruff | Linter et formatter Python |
| ESLint / Prettier | Qualite du code frontend |

## 5. Donnees

Le projet utilise MovieLens Latest Small, fourni par GroupLens.

Le catalogue original contient :

- 9 742 films.
- 100 836 evaluations.
- 610 utilisateurs.
- 3 683 tags.

Les donnees ont ete enrichies avec des informations issues de TMDB,
notamment les synopsis et les affiches.

Le catalogue semantique contient 9 618 films disposant
d'un synopsis exploitable.

Les embeddings sont precalcules et stockes dans un fichier NumPy
afin d'eviter de recalculer les representations de tous les films
a chaque requete.

Sources :

- MovieLens : https://grouplens.org/datasets/movielens/
- TMDB : https://www.themoviedb.org/
- E5 : https://huggingface.co/intfloat/multilingual-e5-small

Les conditions d'utilisation et de redistribution des donnees
doivent etre respectees.

## 6. Moteurs de recommandation

### V1 - Recommandation par genres

Les genres des films et les preferences des participants sont
representes sous forme de vecteurs.

La similarite cosinus permet de calculer la compatibilite entre
chaque film et chaque participant.

La preference collective est calculee ainsi :

    GroupPreference = 0.70 * MeanPreference
                    + 0.30 * MinimumPreference

Le score final combine :

    ScoreV1 = 0.75 * GroupPreference
            + 0.15 * Quality
            + 0.10 * Popularity

Le moteur fournit egalement les genres correspondants aux
preferences de chaque participant pour expliquer ses recommandations.

### V2 - Recommandation semantique

Le moteur V2 utilise le modele preentraine
intfloat/multilingual-e5-small.

Les descriptions textuelles et les films sont representes
par des embeddings de dimension 384.

La similarite semantique est calculee entre les descriptions
des participants et les embeddings precalcules des films.

La meme strategie d'agregation collective est utilisee.

Apres evaluation experimentale, les coefficients retenus sont :

    ScoreV2 = 0.90 * GroupPreference
            + 0.07 * Quality
            + 0.03 * Popularity

Les scores sont des indicateurs de classement et de compatibilite.
Ils ne constituent pas des probabilites de satisfaction.

## 7. Evaluation experimentale

Quatre configurations de ponderation ont ete comparees.

L'evaluation utilise cinq scenarios de developpement et trois
scenarios supplementaires de validation, avec des films de
reference selectionnes manuellement.

| Configuration | Preference | Qualite | Popularite | Recall@10 developpement | Recall@10 validation |
|---|---:|---:|---:|---:|---:|
| A - Initiale | 75% | 15% | 10% | 13.33% | 33.33% |
| B - Retenue | 90% | 7% | 3% | 26.67% | 44.44% |
| C | 95% | 4% | 1% | 20.00% | 11.11% |
| D | 100% | 0% | 0% | 20.00% | 11.11% |

La configuration B obtient les meilleurs resultats sur les
scenarios etudies.

Le temps de reponse moyen observe lors de la derniere evaluation
locale de l'API V2 est de 88 ms, apres chargement du modele.

Les resultats sont disponibles dans :

- ai_service/evaluation_results.json
- ai_service/weight_comparison.json

Ces resultats constituent une evaluation exploratoire.
Le nombre limite de scenarios ne permet pas de generaliser
les performances a tous les utilisateurs.

Certains scenarios, notamment l'horreur et l'action, restent
des axes d'amelioration.

## 8. Structure du repository

```text
MovieMatch/
|-- .github/workflows/
|   |-- ci.yml
|   |-- devops-azure.yml
|-- frontend/
|-- backend/
|   |-- api.py
|   |-- recommender.py
|   |-- group_recommender.py
|   |-- room_store.py
|   |-- tests/
|-- ai_service/
|   |-- app.py
|   |-- Dockerfile
|   |-- artifacts/
|   |-- prepare_embeddings.py
|   |-- evaluate_model.py
|   |-- evaluate_weights.py
|   |-- tests/
|-- data/
|-- analysis/
|-- scripts/
|-- infra/
|-- pyproject.toml
|-- requirements-dev.txt
|-- requirements-data.txt
|-- README.md
```

## 9. Installation locale

### Prerequis

- Python 3.12 recommande.
- Node.js 24.
- Git.
- Connexion Internet pour le premier telechargement du modele E5.

### Cloner le projet

```bash
git clone https://github.com/HibaFourati/MovieMatch.git
cd MovieMatch
git switch integration/final-moviematch
```

La branche d'integration contient la version consolidee du projet.

### Environnement Python - Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r backend/requirements.txt
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r ai_service/requirements.txt
python -m pip install -r requirements-dev.txt
```

### Recuperer MovieLens - Windows PowerShell

Les donnees brutes ne sont pas versionnees dans Git.

```powershell
New-Item -ItemType Directory -Force data/raw | Out-Null

Invoke-WebRequest `
  -Uri "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip" `
  -OutFile "$env:TEMP\movielens.zip"

Expand-Archive `
  -Path "$env:TEMP\movielens.zip" `
  -DestinationPath "$env:TEMP\moviematch-data" `
  -Force

Copy-Item "$env:TEMP\moviematch-data\ml-latest-small\*.csv" data/raw/
```

Les donnees enrichies et les embeddings prepares sont deja
disponibles dans le repository.

### Installer le frontend

```bash
cd frontend
npm ci
cd ..
```

## 10. Lancer l'application

Ouvrir trois terminaux depuis la racine du projet.

### Terminal 1 - Backend

Activer l'environnement Python puis executer :

```bash
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

Documentation Swagger : http://127.0.0.1:8000/docs

### Terminal 2 - Microservice IA

Activer l'environnement Python puis executer :

```bash
python -m uvicorn ai_service.app:app --host 127.0.0.1 --port 8001
```

Documentation Swagger : http://127.0.0.1:8001/docs

Le premier lancement peut necessiter le telechargement du modele.

### Terminal 3 - Frontend

```bash
cd frontend
npm run dev
```

Application : http://localhost:5173

### Demonstration

1. Creer une room.
2. Partager le code avec les autres participants.
3. Rejoindre la room depuis plusieurs navigateurs ou sessions.
4. Selectionner les preferences.
5. Generer les recommandations.
6. Voter pour un film.
7. Consulter le resultat collectif.

Utiliser uniquement les genres pour tester le moteur V1.

Ajouter une description textuelle pour declencher le moteur V2.

## 11. Tests et qualite du code

Le projet contient 29 tests automatises valides localement :

- 19 tests backend.
- 10 tests du microservice IA.

Les tests du microservice utilisent un catalogue synthetique
et un modele simule pour verifier la logique applicative
sans charger les poids du modele E5.

### Tests Python

```bash
python -m pytest backend/tests ai_service/tests -v --tb=short
```

### Qualite Python

```bash
python -m ruff check backend ai_service scripts
python -m ruff format --check backend ai_service scripts
```

### Qualite frontend

```bash
cd frontend
npm run lint
npm run format:check
npm run build
```

### Reproduire les evaluations IA

Comparaison des coefficients :

```bash
python -m ai_service.evaluate_weights
```

Evaluation de l'API avec le microservice lance sur le port 8001 :

```bash
python ai_service/evaluate_model.py
```

## 12. CI/CD et infrastructure

Le workflow ci.yml est declenche lors des push et pull requests.

Il contient quatre jobs independants :

- Verification Python et tests backend.
- Verification React et compilation.
- Verification Terraform.
- Tests du microservice IA.

Le workflow devops-azure.yml est configure pour un declenchement
manuel du deploiement Azure.

L'infrastructure Terraform comprend :

- Un groupe de ressources Azure.
- Un App Service Linux pour le backend.
- Un compte Azure Storage pour le frontend statique.
- Une configuration de stockage distant du Terraform State.

Verification locale sans connexion au Remote State :

```bash
terraform -chdir=infra fmt -recursive -check
terraform -chdir=infra init -backend=false -input=false
terraform -chdir=infra validate
```

Le deploiement necessite un abonnement Azure, les permissions
appropriees et la configuration de l'authentification GitHub OIDC.

Le microservice IA dispose de son propre Dockerfile.

GitHub Actions :
https://github.com/HibaFourati/MovieMatch/actions

## 13. Etat du projet

| Composant | Etat |
|---|---|
| Interface collaborative | Validee localement |
| Recommandations V1 | Validees localement |
| Recommandations V2 | Validees localement |
| Vote collectif | Valide localement |
| Explicabilite V1 | Validee localement |
| Evaluation IA | Realisee |
| Tests automatises | 29 tests valides localement |
| Linter et formatter | Configures et verifies |
| Infrastructure Terraform | Validee statiquement |
| CI GitHub Actions | Configuree, verification finale en cours |
| CD Azure | Configure, validation finale necessaire |
| Hebergement cloud du moteur V2 | A finaliser |
| Integration AWS | Non finalisee |

## 14. Limites et perspectives

- Les rooms sont conservees en memoire et ne sont pas persistantes.
- La communication collaborative repose sur du polling.
- Les recommandations ne disposent pas d'un historique utilisateur.
- La pertinence semantique varie selon les scenarios.
- L'evaluation doit etre etendue a davantage de groupes reels.
- Le deploiement cloud complet reste a valider.

Perspectives :

- Persistance des rooms avec une base de donnees ou Redis.
- Communication temps reel avec WebSocket.
- Amelioration des recommandations semantiques.
- Evaluation avec de vrais utilisateurs.
- Finalisation de l'architecture cloud.

## 15. Cadre academique

Projet annuel realise en equipe de trois etudiants dans le cadre
du Mastere Intelligence Artificielle et Big Data de l'ESGI.

MovieMatch combine intelligence artificielle, traitement de donnees,
developpement full-stack, collaboration et pratiques DevOps.
