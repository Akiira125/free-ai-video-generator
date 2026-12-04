# Lost Index · Chantier éditorial V4

## État de reprise

[Point de reprise et décision d'ouverture](REPRISE_V4.md) · [MP4 et comparaison V1–V2](FRANKLIN_V2_COMPARAISON.md)

- Franklin V1 est la référence technique. Le [master et ses six clips](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47354932968#artifacts) restent archivés. Le retour qualitatif situe la perte d'intérêt autour de 30 secondes. Aucune mesure de rétention YouTube n'est disponible.
- La prochaine décision éditoriale porte sur les trois ouvertures V2 en anglais. Le documentaire complet et les nouveaux clips dépendent du choix de l'ouverture. Garder la validation finale de publication séparée.
- Moteur existant conservé. Kokoro af_heart à 0,95, MoneyPrinterTurbo, FFmpeg et ClipForge. Branche de travail `feature/ai-video-factory-v2`.
- Registre public et audit actualisés dans ce dossier au fil des vérifications. Aucune dépense API engagée.

## Prévol éditorial réutilisable

```sh
python -m tools.editorial_preflight plan.json --out editorial-report.json
python -m unittest discover -s tests -p test_editorial_preflight.py
```

Le plan attend `angle`, `promise`, `sources` (par identifiant, avec une URL), et `beats` (id, narration, purpose, seconds). Les champs facultatifs sont `questions`, `carry_questions`, `fact_review`, `max_wpm`, et `ratings`. Dans un beat, utiliser `after` pour une dépendance éditoriale, `opens` et `answers` pour les questions, `claims` pour les affirmations et leurs références. Le compilateur conserve la formulation et réordonne selon les dépendances explicites. Le rapport indique les longueurs, répétitions, questions ouvertes et contrôles de droits. La fidélité d'une affirmation à sa source reste contrôlée humainement.

Un plan peut donner à chaque beat un `shot` (subject, purpose, kind, asset, camera, rights, credit, visible_label pour une reconstitution) et un `sound` (mood, purpose, asset, rights, credit). Un silence motivé est une décision sonore valable. Si un asset est utilisé, consigner le crédit et les droits. Les trois valeurs de droits sont `public_domain`, `commercial_license` et `original`. Le prévol structure les décisions pour le montage. Le travail de rendu et les mouvements de caméra restent du ressort des modules existants.

Pour la rétention, joindre une note entière de 0 à 4 et une observation à chaque critère. 0 signifie absent, 1 présent mais faible, 2 partiellement satisfait, 3 satisfait, 4 clairement démontré. Un relevé incomplet affiche sa couverture. Chaque note inférieure à 3 fournit un axe de correction. La note sur 100 décrit la qualité éditoriale observée et ne mesure aucune performance YouTube. Après publication et avec accès Studio, conserver par vidéo la version du profil, les dates de mesure et les points 0:30, 1:00 et 3:00. Comparer à durée et source de trafic similaires avant d'ajuster les poids.

## Observations concurrentielles

[30 chaînes](veille/chaines.csv) · [92 entrées vidéo](veille/videos.csv) · [Statistiques de l'échantillon](veille/statistiques-echantillons.csv) · [Identifiants utilisables pour actualisation](veille/identifiants-publics.json)

La base réunit trois groupes de dix chaînes. Les 92 lignes sont des titres repérés, avec 68 liens directs confirmés. Dix vidéos ont une transcription directe ou un extrait d'ouverture examiné. Une autre a été abordée via un podcast apparenté. Les autres observations reposent sur les pages, chapitres, crédits, catalogues et emballages publics. Les angles détaillés n'établissent ni le visionnage direct des 90 vidéos ni les mesures audiovisuelles approfondies des 15 demandées.

```sh
python -m tools.competitive_summary observations.csv summary.csv
```

Colonnes d'entrée : channel, video_url, observed_on, published, format, views, source. Une date ou un compteur indisponible reste vide. La synthèse ne porte que sur les vidéos longues échantillonnées avec données suffisantes. Les vues moyennes quotidiennes depuis publication sont des vitesses sur la durée de vie observée. Le jour de mise en ligne ne donne pas une vitesse comparable. Un échantillon éditorial composé d'un succès, d'une vidéo récente et d'une vidéo courante ne permet pas d'estimer la médiane de toute la chaîne.

Pour un rafraîchissement daté, relever la chaîne avec [channels.list](https://developers.google.com/youtube/v3/docs/channels/list), l'inventaire public via la playlist uploads et les vues/durées avec [videos.list](https://developers.google.com/youtube/v3/docs/videos/list). Séparer les extractions successives et respecter les [conditions développeurs](https://developers.google.com/youtube/terms/developer-policies). La date du compte ne renseigne pas celle de la première publication. L'absence de vidéo plus ancienne accessible n'établit pas l'absence de publications antérieures. L'usage d'IA, les revenus et la rétention des concurrents requièrent une source publique spécifique.

Pour enregistrer un relevé de compteurs, fournir les IDs dans un JSON (`channels` et `videos`) et définir `AVF_YOUTUBE_API_KEY` avec une clé d'un projet déjà configuré. Le script utilise uniquement les deux endpoints de lecture et écrit un nouveau fichier daté. Les ressources absentes de la réponse sont consignées séparément. La connexion à une clé réelle et la programmation périodique restent à faire.

```sh
python -m tools.youtube_public_snapshot ids.json snapshots/2026-12-04.json
```

[Positionnement, 30 sujets et calendrier](strategie.md) · [Méthodes et implications éditoriales](veille/SYNTHESE.md) · [Audit horodaté V1](FRANKLIN_V1_AUDIT.md) · [Storyboard V2](../../../projects/franklin/v4/V2_STORYBOARD.md)

## Coûts et prochaine décision

- Dépendances du prévol et de la synthèse : Python, bibliothèque standard.
- Les rendus d'ouverture sont des essais éditoriaux à soumettre ensemble. Attendre la décision avant d'engager le montage long.
