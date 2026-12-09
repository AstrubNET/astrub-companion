## Compatibilité avec Dofus 3.8

Les consultations HDV de Dofus 3.8 utilisent les demandes `kin` et les réponses `kjo`.
Cette version relève à nouveau le prix minimum de chaque lot disponible ×1, ×10, ×100
et ×1000, parmi les variantes de l'objet consulté. Les lots absents ou à zéro sont ignorés.

Le comportement a été vérifié sur une capture de Teintures : pour la Teinture Magique
Bleutée (ID 1688), les prix observés sont **5 000 013 kamas en ×1** et **199 999 kamas
en ×10**. Le Companion ne publie ces prix que si la demande correspondante a été vue.

Les anciens messages HDV restent pris en charge. La collecte demeure passive ; la file
locale, la déduplication et la reprise des envois sont conservées.

## Installation

Téléchargez l'archive de votre système, décompressez-la et relancez l'installateur.
Sur macOS, ouvrez le dossier `macos` puis `Installer.command`.
Sur Windows, ouvrez le dossier `windows` puis `Installer.cmd`.

Les tests macOS et Windows couvrent la capture 3.8, le minimum par lot, les lots absents,
les réponses tronquées et la mise en file des prix destinés à l'API.
