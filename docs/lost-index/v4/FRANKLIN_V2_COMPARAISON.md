# Franklin V1 et ouvertures V2 — comparaison de montage

La V1 complète est archivée. Les trois MP4 V2 sont des ouvertures autonomes du même futur documentaire. La comparaison porte sur les introductions, le storyboard et les intentions de montage. Les mesures de la V1 proviennent du master et le statut des extraits est vérifié dans GitHub Actions.

| Axe | V1 observée | V2 · décision testée |
| --- | --- | --- |
| Accroche | Deux messages du rapport apparaissent dans le récit. La mort est annoncée vers 00:20 et la première archive distincte arrive à 00:38,80. | A part du contraste entre les deux messages, B de l'abandon des navires, C de la distance entre deux épaves et ce qu'elle ne permet pas de trancher. |
| Progression | Le contexte des bateaux interrompt l'enquête et la gravure revient avec une présentation technique voisine. | Le plan long relie rapport, témoignages, traces terrestres et épaves. Chaque retour chronologique répond à une question posée. |
| Originalité | Le début ressemble à une présentation chronologique illustrée. | Le dossier est raconté à partir de la manière dont les preuves ont changé l'enquête. Des rôles distincts sont attribués aux récits inuit, au document et aux fouilles modernes. |
| Immersion et voix | Voix approuvée. Plusieurs séquences montrent une archive centrée sur un fond sombre. | Même Kokoro af_heart à 0,95. Des compositions distinctes isolent une marge, un portrait, un trajet ou une question. La pertinence de chacune est à confirmer sur les MP4. |
| Rythme et illustrations | 61 scènes, durée médiane de 35,93 s. La première gravure de navires revient de 02:18,43 à 03:00,10. | Six scènes par ouverture avec changement de preuve ou de fonction. La fluidité des panoramiques est héritée du moteur commun et doit être échantillonnée sur les versions rendues. |
| Sound design | Mix complet à –19,1 LUFS intégrés, plage de 2,7 LU, crête vraie à –1,9 dBTP. | Première scène sans musique. Ambiances originales discrètes par scène pour souligner des changements de fonction. Vérification de l'alignement avec la narration et contrôle séparé d'écoute. |
| Sous-titres | Quelques noms propres sont mal transcrits. | Le futur master doit faire vérifier Erebus, Beechey, Crozier et les dates à partir du texte approuvé, après la transcription par Faster Whisper. |
| Rétention | Retour qualitatif de Fahd, avec décrochage anticipé après une trentaine de secondes. | Vérifier la lisibilité à 5 s, la question à 15 s et le premier apport à 30 s. La note éditoriale décrite dans le prévol est distincte des mesures futures. |
| Shorts | Six exports valides. Plusieurs commencent sur un pronom ou une référence qui dépend du film. | Six fenêtres indépendantes sont au storyboard. Un filtre utilise le début le plus tardif admissible et la fenêtre validée avant le recadrage par ClipForge. Qualité à vérifier après le rendu. |

## Regarder les ouvertures

Chaque variante a été écrite sous la même contrainte de durée et avec la même voix. Le film complet reprendra l'ouverture choisie. En regardant chacune, note d'abord la question qui te vient à 15 secondes, puis si tu veux connaître la suite à 30 secondes.

| Variante | Première question | Durée | Télécharger le ZIP contenant le MP4 |
| --- | --- | ---: | --- |
| A · Mystère et découverte | Pourquoi deux messages sur une même feuille font-ils basculer le récit ? | 78,100 s | [A](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47402602666/artifacts/15878153942) |
| B · Immersion narrative | Que peuvent faire les 105 hommes qui viennent d'abandonner les navires ? | 75,667 s | [B](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47404815975/artifacts/15879852148) |
| C · Enquête documentaire | Pourquoi les deux épaves sont-elles séparées et que peut-on en conclure ? | 75,867 s | [C](https://github.com/Akiira125/free-ai-video-generator/actions/runs/47402602666/artifacts/15879370576) |

Les trois fichiers sont 1920 × 1080 à 30 i/s. Les streams audio et vidéo ont été entièrement décodés par FFmpeg. Les trois fenêtres d'alignement par fichier trouvent un décalage de 0 ms pour une corrélation de 0,999 avec la narration Kokoro af_heart à 0,95. La différence de durée audio et vidéo est au maximum de 1 ms. Les résultats d'empreinte, la liste des preuves et le storyboard sont joints aux ZIP.

Le [storyboard V2 et les six extraits proposés](../../../projects/franklin/v4/V2_STORYBOARD.md) visent 38 min 40 s. Le [rapport V1 horodaté](FRANKLIN_V1_AUDIT.md) contient les observations et la méthode d'inspection.
