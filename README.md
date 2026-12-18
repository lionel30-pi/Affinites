# Affinités — jeu de compatibilité (Python / Flask)

Une personne crée une partie (couple ou amis), envoie le lien, chacun répond de son côté,
puis tout le monde voit la compatibilité.

## Tester sur ton ordinateur
    pip install -r requirements.txt
    python app.py        # puis ouvre http://localhost:5000

## Mettre en ligne sur Vercel (recommandé)
1. Envoie ce dossier sur GitHub (tous les fichiers, à la racine du dépôt).
2. Sur vercel.com : Add New > Project > importe le dépôt > Deploy.
3. Dans le projet Vercel : onglet Storage > crée une base Upstash Redis (gratuite) et connecte-la au projet.
   Cela ajoute automatiquement les variables REDIS_URL / KV_URL.
4. Redéploie (Deployments > Redeploy). Ton lien : https://ton-projet.vercel.app
Sans Redis, le jeu ne marche PAS sur Vercel (les salons seraient perdus entre deux visites).

## Autre option : Render, gratuit
1. Mets ce dossier sur GitHub (nouveau dépôt, envoie tous les fichiers).
2. Sur render.com : New > Web Service > choisis ton dépôt (le fichier render.yaml configure tout).
3. Après le déploiement, Render te donne un lien du type https://affinites.onrender.com
4. Ouvre-le, crée une partie, envoie le lien du salon à l'autre personne.

## À savoir
- Sur Render : garde 1 seul worker (déjà réglé) : les salons sont gardés en mémoire.
- Offre gratuite Render : le site s'endort après inactivité (premier chargement ~50 s) et
  les salons sont perdus au redémarrage. Crée un nouveau salon si besoin.
- Les salons expirent après 12 h sans activité.
