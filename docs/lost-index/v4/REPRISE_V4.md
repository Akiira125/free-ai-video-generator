# Lost Index — Reprise V4

Branche `feature/ai-video-factory-v2`. Dernier point de contrôle le 4 décembre 2026 à Paris. Les autres branches restent hors travail. Le seul lancement commercial est History & Mysteries sous la marque Lost Index.

## Livré

- Franklin V1 conservé comme référence de montage, avec son [archive initiale](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47354932968#artifacts) et son [audit des neuf chapitres, du son, des sous-titres et des six clips](FRANKLIN_V1_AUDIT.md).
- [Base de 30 chaînes](veille/chaines.csv) et [92 observations vidéo](veille/videos.csv), 68 liens directs confirmés. [Comparaison des méthodes et des trajectoires](veille/SYNTHESE.md). Les méthodes d'inspection figurent par ligne. Les analyses de transcriptions, de chapitrages et de catalogues restent distinctes du visionnage audiovisuel. Les 90 lectures vidéo et les 15 analyses audiovisuelles approfondies restent non réalisées.
- [Prévol éditorial et grille de rétention interne](README.md). Le prévol organise les beats fournis, signale les répétitions ou défauts de preuves, contrôle les étiquettes de reconstitution et remonte les corrections. La génération complète de scénario requiert une étape créative en amont. L'actualisation officielle des compteurs est prête à être paramétrée avec une clé YouTube Data API et n'a pas été exécutée.
- Module d'ambiance réutilisable testé, réglages d'ambiance et graphiques originaux appliqués dans le prototype d'ouverture, recadrage subpixel existant conservé. ClipForge peut choisir dans des fenêtres éditoriales et garder l'audio source. Les tests de sélection sont unitaires. Les futurs six exports V2 attendent le master.
- [Tests de prévol, statistiques, fenêtres ClipForge et ambiance](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47403847520). L'ajout du filtre ClipForge a aussi déclenché [le workflow historique court](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47403847503) configuré pour ce fichier. Ce rendu est distinct des trois variantes.
- [Stratégie, 30 sujets et calendrier de 30 jours](strategie.md), [storyboard Franklin V2, cible de 38:40](../../../projects/franklin/v4/V2_STORYBOARD.md).

## Décision nécessaire

Fahd visionne les trois [ouvertures V2 et la comparaison](FRANKLIN_V2_COMPARAISON.md) et sélectionne A, B ou C. Conserver le script et le master du choix comme base du premier chapitre. Le montage long, ses sous-titres vérifiés et les six extraits autonomes suivent le choix.

## Après le choix

1. Adapter le scénario et le storyboard au choix, puis vérifier les affirmations, les noms et les droits des médias.
2. Préparer les chapitres et produire le master 1920 × 1080 avec Kokoro af_heart à 0,95. Mesurer la durée et les écarts audio et vidéo. Relire les traductions éventuelles, les noms propres et les sous-titres anglais.
3. Choisir les six fenêtres éditoriales sur les timestamps mesurés. Utiliser ClipForge pour les exports 9:16 avec l'audio du master et les sous-titres relus.
4. Mettre à jour la comparaison V1–V2 et soumettre master, clips, crédits et éléments de publication. Attendre une autorisation explicite avant chaque première diffusion.

## Coûts

0 € d'API payantes engagées. Traitements CPU via GitHub Actions et pas d'abonnement ajouté. Aucun compte de distribution n'a été changé dans cette phase. Les variantes sont des artefacts de contrôle GitHub Actions avec une rétention de 30 jours. [Conditions de facturation des runners standard](https://docs.github.com/en/actions/concepts/billing-and-usage)
