# Historique

## 1.2.5

- archive Windows corrigée avec son dossier `windows`, attendu par l'installation guidée ;
- vérification du contenu des archives Windows avant publication.

## 1.2.4

- recherche de mises à jour toutes les heures sur macOS et Windows ;
- téléchargement et installation guidée après confirmation, sans ouvrir la page GitHub ;
- empreinte SHA-256 des archives vérifiée avant installation ;
- conservation de la configuration et de l'identifiant d'installation lors des mises à jour.

## 1.2.3

- compatibilité Dofus 3.8 avec les demandes de prix `kin` et les réponses HDV `kjo` ;
- prix minimum de chaque lot disponible, avec vérification de l'objet demandé ;
- tests macOS et Windows basés sur une capture de Teintures (dont l'objet 1688) ;
- compatibilité conservée avec les consultations HDV des versions précédentes.

## 1.2.2

- compatibilité Dofus 3.7 avec les consultations `kcy` et réponses de prix `jzs` ;
- prix minimum conservé par taille de lot, sans publier les lots absents ou nuls ;
- vérification de l'item 13831 à 100 000 kamas sur macOS et Windows ;
- compatibilité maintenue avec les anciens messages `keh`, `kde`, `kbt` et `jzn`.

## 1.2.1

- minimum par lot sur toutes les variantes reçues en HDV équipements et ressources ;
- lots ×1, ×10, ×100 et ×1000 conservés, prix nuls ignorés ;
- sources synchronisées avec les archives versionnées 1.2.0 ;
- tests de non-régression macOS et Windows, dont le cas équipement 8215 à 180 kamas ;
- archives publiées uniquement après réussite des tests.

## 1.2.0

- collecte des quatre tailles de lots et déduplication par quantité ;
- reprise des contributions rejetées à cause du champ `device_id`.

## 1.1.3

- compatibilité avec les nouveaux messages HDV `kde` et `jzn` ;
- conservation de la compatibilité avec les anciens messages `keh` et `kbt` ;
- correction de la détection des consultations de prix après la mise à jour Dofus.
- vérification automatique quotidienne sous Windows et toutes les six heures sous macOS ;
- notification native lorsqu'une nouvelle release stable est disponible ;
- commande manuelle de recherche de mise à jour sur les deux plateformes.

## 1.1.2

- droits d'exécution des commandes macOS préservés dans l'archive publiée ;
- procédure Gatekeeper détaillée dans le README, la documentation macOS et la FAQ ;
- commande de réparation `chmod +x` documentée pour les anciennes archives.

## 1.1.1

- encodage UTF-8 corrigé pour Windows PowerShell 5.1, les journaux et les consoles ;
- téléchargement et lancement guidé de l'installateur officiel signé Npcap lorsqu'il est absent.

## 1.1.0

- version Windows ouverte et non obfusquée ;
- capture passive multi-interface via Npcap ;
- installateur graphique et démarrage automatique ;
- compilation reproductible de l'exécutable Windows avec GitHub Actions.

## 1.0.0

- installateur macOS avec sélection graphique du serveur ;
- liste des serveurs récupérée depuis Astrub.net ;
- contribution anonyme sans compte ni token ;
- interface réseau détectée automatiquement ;
- UUID d'installation aléatoire stocké sous forme de hash côté API ;
- suppression des identifiants techniques d'offre avant transmission ;
- commandes graphiques de statut, pause, reprise et désinstallation ;
- documentation publique de confidentialité, sécurité et architecture.
