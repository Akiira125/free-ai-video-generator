# Lost Index — Reprise opérationnelle

Dernière vérification le 4 décembre 2026. Branche `feature/ai-video-factory-v2`. La marque mondiale choisie est **Lost Index**, identifiant souhaité **@lostindexhistory**. Cette branche sert au lancement History & Mysteries. `main` et `backup-v1` sont à préserver.

## Reprise V4 en cours

Franklin V1 est conservé comme référence technique après le retour éditorial de Fahd. Le [chantier V4](lost-index/v4/README.md) suit l’audit, la veille concurrentielle, le prévol et les vérifications de rendu. Le choix de l’ouverture V2 précède le montage complet. Toute publication reste soumise à une validation finale explicite.

## Terminé et vérifié

- Correction commune de la caméra dans `camera_motion.py`. Le recadrage subpixel remplace les sauts de la fenêtre entière de zoompan. Les titres sont composités après la caméra. Le test FFmpeg sur une image Franklin couvre les trois trajectoires à cadence constante. [Ouverture corrigée](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47353910891#artifacts)
- Documentary Franklin assemblé en 61 scènes et neuf chapitres. La narration est Kokoro `af_heart` à 0,95. Le master durait 2 156,92 secondes selon FFprobe. Le seuil commercial initial de 30 minutes est atteint et l'objectif de 40 minutes reste environ quatre minutes au-dessus de cette édition.
- **Candidat à valider**. Le rendu séquentiel du commit `5fc52ffe2f8bd8363cf1b6fa5f0948fdc29d55e5` a exporté le film, les six MP4 verticaux, le SRT du documentaire, les sous-titres des clips, les métadonnées, la miniature, les crédits et le rapport de contrôle. Les clips mesurent 30,5 à 36,5 secondes en 1080 × 1920. [Archive de validation](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47354932968#artifacts)
- Le workflow parallèle a également réussi avec la durée de 2 158,27 secondes et six clips. Utiliser une seule édition pour la revue et la distribution afin d'éviter les doublons. L'édition séquentielle est le candidat retenu. [Rendu parallèle](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47358089687#artifacts)
- [Logo, avatar, bannière, deux gabarits de miniature et bios](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47356408993#artifacts). [Plan de lancement et registre de diffusion](launch.md). Le dédoublonnage du registre a été testé localement. Aucun abonnement supplémentaire ni publication.

## Reprise des comptes

- YouTube : le compte Google Premium a ouvert YouTube Studio. La création a d'abord exigé la vérification avancée. Après intervention de Fahd, YouTube a confirmé l'accès et le formulaire de chaîne de marque s'est ouvert dans l'onglet du compte. Préparer `Lost Index` et tester `lostindexhistory`. Le bouton de confirmation accepte les conditions de YouTube et doit être confirmé par Fahd. Après création, relever l'URL vérifiée, confirmer l'identité séparée avant de modifier sa personnalisation, puis configurer avatar, bannière et description.
- Facebook, Instagram professionnel et TikTok : les profils et les textes sont préparés. L'identification par le titulaire et les confirmations obligatoires restent nécessaires. Préparer la liaison Facebook–Instagram dans Meta Business Suite après ouverture. Utiliser les outils natifs pour le premier lancement. Postiz n'a pas de déploiement opérationnel sur cette machine. Le moteur Docker local était indisponible et les autorisations OAuth des plateformes sont à établir.
- Publication : attendre la validation explicite du documentaire et des six clips. Garder les autres destinations fermées tant qu'elles ne sont pas prêtes. Consigner les références du programmateur, puis les URL publiques uniquement après vérification. La présence d'un ZIP GitHub ne constitue pas une publication sur les réseaux sociaux.
