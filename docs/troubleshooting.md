# Dépannage

| Symptôme | Diagnostic ou correction |
|---|---|
| GitHub introuvable depuis le terminal isolé | L’aperçu du dépôt et le clone ont réussi après autorisation réseau. Vérifier le réseau de GitHub avant de renouveler l’authentification. |
| Docker ne trouve pas le pipe Linux | Démarrer Docker Desktop et attendre que le moteur soit prêt. Confirmer avec `docker version`. |
| Un artefact de matrice manque | Examiner le job de validation correspondant. Le collecteur énumère les identifiants manquants. |
| Le gate signale un protocole différent | Comparer graine, indices, versions numériques et convention de classe positive dans les deux JSON. |
| Le serveur d’images CML refuse les fichiers | Le projet héberge les PNG sur une branche publique et passe `--publish=false` à CML. Vérifier les URL et les logs du job. |
| Une PR externe n’a pas de commentaire | Ouvrir l’artefact de rapport ou le résumé du workflow. Les droits du fork limitent la publication. |
| Permission refusée sur le répertoire monté | Vérifier le droit d’écriture pour l’UID du conteneur. Les commandes Linux utilisent l’UID hôte. |
| Les durées diffèrent entre hôte et Docker | Vérifier la charge, les versions et le type de machine. Le contrôle de reproductibilité porte sur les scores et les partitions. |
