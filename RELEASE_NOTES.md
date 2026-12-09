## Mises à jour horaires et installation guidée

Astrub Companion recherche une nouvelle release stable GitHub à l'ouverture de session,
puis toutes les heures sur Windows et macOS. Après confirmation, il télécharge l'archive
officielle, vérifie son empreinte SHA-256 et lance l'installation sans passer par la page
de téléchargement. Le système demande l'autorisation administrateur requise.

L'installation de mise à jour conserve le serveur, l'identifiant d'installation et les
autres réglages du Companion. La collecte HDV Dofus 3.8 ajoutée en 1.2.3 reste active.

Cette version corrige la structure de l'archive Windows pour que l'installation directe
depuis la version 1.2.4 retrouve bien l'installateur et l'exécutable.

## Installation

Téléchargez l'archive de votre système, décompressez-la et relancez l'installateur.
Sur macOS, ouvrez le dossier `macos` puis `Installer.command`.
Sur Windows, ouvrez le dossier `windows` puis `Installer.cmd`.

Les tests couvrent la capture 3.8 sur macOS et Windows, ainsi que la sélection et la
vérification d'une archive de mise à jour macOS.
