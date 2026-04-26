## Pitch global

Je souhaite construire une application simple qui permet à un utilisateur de Strava de visualiser sa progression, en utilisant la loi de Riegel pour ramener toutes ses performances à une distance de 10km, et en la comparant au record du monde. 

## Tech stack

Je suis un développeur Python initialement, et je connais également pas trop mal HTML, CSS (et Tailwind). Comme j'utilise l'IA pour développer, je ne veux pas perdre en compréhension de ma codebase, donc je souhaite m'affranchir des gros frameworks JS comme React, Next.js ou Vue.js. 

On va donc partir sur le framework suivant : 

- **Persistance** : SQLite
- **ORM** : SQLAlchemy
- **Backend** : Python + FastAPI
- **Frontend** : HTMS, CSS, Alpine.js

On est sur un projet à but éducatif et personnel, on hébergera tout au même endroit sur un VPS, éventuellement avec Docker.

## Fonctionnalités 

### Courbe principale

La courbe principale présente le temps sur l'axe X, et le niveau de course estimé sur l'axe Y. Pour calculer le nivau de course, on ramène le temps de chaque activité Strava à une distance de 10km, et on la compare au record du monde. Il faut ensuite utiliser un logarithme de façon à ce que la courbe reste encourageante : Il est plus difficile de passer de 35min à 34min qu'il ne l'est de passer de 1h à 59min. La courbe de progression est alors formée en reliant toutes les performances estimées comme meilleures que la précédente. Enfin, une barre horizontale permet de visualiser le record du monde sur 21km. Les activités de l'utilisateur qui sont trop courtes (< 5 km) ou trop longues (> 30 km) sont ignorées de cette courbe de progression et affichées en couleur grise.

### Social

L'application présente également un aspect social assez simple : Un utilisateur peut ajouter des amis, en les recherchant par leur nom d'utilisateur Strava. Les amis sont affichés dans une liste, et permettent de les supprimer.

## Base de données

La base de données SQLite est extrêmement simple : 
- **users** : id, name, email, password
- **friends** : id, user_id, friend_id
- **activities** : id, user_id, date, distance, time, level

## UI / UX

### Design

L'objectif côté UI/UX est de rester sur quelque chose d'extrêmement minimaliste et sobre, avec quelques textes en fonts mono pour rappeler un petit côté geek. Tu dois notamment prendre inspiration du mini-jeu metrodoku.fr, qui a tout ce qu'il faut : un designe simple, quelques écritures en fonts mono.

### Onglets de navigation

L'application présente trois onglets : 
- **Accueil** : affiche la courbe principale, et quelques statistiques de l'utilisateur.
- **Amis** : affiche la liste des amis de l'utilisateur, et permet de les ajouter et de les supprimer.
- **Duel** : permet de choisir un ami parmi la liste d'ami, et de comparer sa courbe avec la sienne (et ses statistiques)

## Variables d'environnement

```
# Strava
STRAVA_CLIENT_ID=12345
STRAVA_CLIENT_SECRET=abcdef
STRAVA_REDIRECT_URI=http://localhost:8000/auth/callback

# Autres 
SECRET_KEY=supersecretkey123
DATABASE_URL=sqlite:///./app.db
BASE_URL=http://localhost:8000
```