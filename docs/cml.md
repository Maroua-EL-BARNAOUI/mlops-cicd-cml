# Rapports Continuous Machine Learning

Le job de publication utilise `iterative/setup-cml@v2` avec CML 0.20.6. La commande `cml comment update` cible explicitement la PR et utilise le même marqueur après chaque commit. Le rapport contient la branche, le commit, les paramètres sélectionnés, les métriques sur validation et test, les écarts, le classement de la matrice, les figures, l’état des tests et le verdict.

CML ne peut plus envoyer de nouvelles images au serveur historique, et son option d’envoi natif ne couvre pas GitHub. Le job pousse uniquement les figures PNG prévues vers `cml-assets`, remplace les chemins Markdown par des URL brutes sur un commit immuable et vérifie les réponses HTTP avant le commentaire. La commande passe `--publish=false` pour conserver ces URL. Le dépôt est public, ce qui permet au proxy d’images GitHub de les charger.

Pour un fork, les rapports sont disponibles dans les artefacts et le résumé et la publication est ignorée. Le workflow utilise l’événement `pull_request` avec les permissions ordinaires de GitHub. Le job qui dispose du droit d’écriture ne lance ni code Python venant de la PR, ni script extrait de l’artefact.

[Installation officielle de CML sur GitHub](https://cml.dev/doc/start/github) · [Commandes de commentaire](https://cml.dev/doc/ref/comment) · [Hébergement](https://cml.dev/doc/image-hosting)
