# Affût

Prototype de carte « où observer la faune », installable sur Android.

Adresse : https://affut-nature.fr/

Référencement coupé jusqu'au lancement : `<meta name="robots" content="noindex">` dans `index.html` et `presentation.html`, à retirer le jour venu. Ne pas bloquer le site par un `robots.txt` : les moteurs ne liraient plus cette consigne.

## Ce qu'elle fait
- Accueil « Autour de moi » : l'espèce du jour (choisie parmi les espèces signalées autour ce mois-ci, ou dans le calendrier de l'auteur, fichier `jour.json`) avec un défi de la semaine, les spots les plus proches, les espèces à chercher, les sorties, la météo, la tâche du mois de Mon jardin et les raretés. Autour de sa position (GPS), de sa commune (« chez moi ») ou d'un séjour enregistré avec ses dates ; France et Suisse. Trois styles au choix (Fil du jour, Carte et volet, Tuiles), proposés au premier lancement et modifiables dans Profil. Sur téléphone, la navigation est en bas de l'écran.
- Observatoires ornithologiques, tours d'observation et panneaux ou sentiers nature (OpenStreetMap). Zone test incluse : Léman, Genevois et Haute-Savoie. France et Suisse : spots relevés par carreaux et refaits tous les mois environ (dossier `spots/`, script `tools/spots.py`, lancé par GitHub Actions). Ailleurs, bouton « Chercher les spots dans cette zone ».
- Stations de baguage, sites de suivi de la migration et balades faciles à faire en famille.
- Pour chaque spot : les oiseaux et mammifères les plus signalés autour (1, 3 ou 5 km) pour le mois choisi, les espèces rares de la région, les espèces sensibles du secteur (sans position) et les espèces exotiques envahissantes. Données GBIF sous licences CC0 et CC BY 4.0 uniquement.
- Fiche de chaque espèce : calendrier, description et photo Wikipédia, rôle dans la nature, conduite à tenir, comment l'accueillir chez soi, où signaler une observation.
- Espaces protégés et inventaires où se trouve le spot (France : PatriNat et IGN ; Suisse : OFEV), avec un bilan naturaliste de chaque zone, zones de quiétude Biodiv'Sports, lever et coucher du soleil, météo à 3 jours.
- Rivières et poissons (France) : les stations de suivi proches de chaque spot, les poissons pêchés lors de la dernière pêche scientifique, ceux vus depuis 10 ans, les poissons de toute la rivière, les espèces exotiques envahissantes et l'indice poissons rivière (IPR). Couche « Stations de suivi des poissons » dans Carte. Pour les pêcheurs, rappel des règles de base en France et en Suisse.
- Saison et agenda : un « Le saviez-vous ? » du mois (fichier `jour.json`), les espèces du moment dans la zone affichée et les sorties en rangées à faire défiler, avec « Tout voir », puis des tuiles pour les raretés, les sciences participatives, les stations de baguage, les espèces sensibles et envahissantes. La fiche d'une espèce s'ouvre dans un volet.
- Aide : que faire face à un animal sauvage en détresse, centres de soins et gardes proches, outils pour identifier et signaler.
- Mon jardin, conçu par un écologue de terrain : un plan selon tes objectifs (oiseaux, pollinisateurs, hérisson, chauves-souris, haie, poules, moustiques) et ton terrain, avec les actions saison par saison, les rappels pour ton agenda, des plantes locales et des modèles de plantation tirés de ses fiches de chantier en Savoie (haie champêtre, haie libre, bosquet, prairie fleurie, grimpantes) : quantités et budget selon la longueur ou la surface, liste de courses à copier, entretien des trois premières années calé sur la date de plantation. Parcours vers le label Refuge LPO (les 15 gestes, cochés d'après ton plan), carnet des espèces vues au jardin, sources pour les autres régions. Une question sur l'intérêt pour une option payante s'affiche à la première ouverture, et la tuile « Conseil d'un écologue » (18/12/2026) présente trois formules : avis express à distance sur photos (69 €), conseil complet à distance avec visio (129 €) et visite sur place en Auvergne-Rhône-Alpes (dès 150 €), avec le déroulé, les conditions et une demande par formulaire, formule et réponses de Mon jardin préremplies. S'ouvre en pleine page, sans la carte. Depuis le 11/12/2026, en plus simple : premier lancement en questions une par une, « Ta prochaine action » en grand, une rangée « Ce mois-ci », des tuiles (Mon année, Planter, Plantes locales, Refuge LPO, Carnet du jardin, Conseil d'un écologue) et le détail de chaque action dans un volet (étapes, « Le saviez-vous ? », liens, rappel).
- Les mots du jardinier (17/12/2026) : les mots techniques des textes de Mon jardin (recéper, pailler, praliner, collet, compost…) sont soulignés et s'ouvrent dans une fenêtre avec une définition simple, une image Wikipédia créditée et des liens vers des guides (ADEME, OFB, chambres d'agriculture). Liste complète dans Planter. Fichier `lexique.json`, modifiable. Chaque modèle de haie indique aussi sa capacité à cacher la vue et un temps de pousse indicatif.
- Quiz de niveau en 10 photos, pris dans les groupes cochés (oiseaux, mammifères, poissons) des plus faciles aux plus dures, avec un niveau par groupe, proposé d'après les réponses et modifiable à la fin du quiz ; on peut aussi choisir son niveau sans quiz. Le niveau adapte l'appli (18/12/2026) : espèce du jour plus ou moins facile à voir, noms latins masqués pour les débutants, espèces plus rares et noms latins en tête des rangées et études ouvertes d'office pour les experts, aide à l'identification. Mini-jeu « Vrai ou faux ? » (17/12/2026) : une photo et un nom, glisser à droite si c'est bien l'espèce, à gauche sinon, puis une carte d'infos ; les espèces viennent de l'index et la difficulté suit le niveau.
- Profil : ce qui t'intéresse (oiseaux, mammifères, poissons, pêche), choisi dès la première visite ; niveau du quiz ; comptes naturalistes (synchronisation iNaturalist par pseudo avec les dernières observations, import du fichier eBird qui couvre aussi Merlin, liens eBird, Bubo, LinkedIn, site web) ; carnet avec les espèces déjà vues (importées d'eBird ou d'iNaturalist), filtrables par source, année et pays ; pour noter une observation, les fiches renvoient vers eBird, iNaturalist ou Bubo. Affichage : noms anglais des espèces en option, carte qui ne zoome pas sur les spots en option. Export des spots en GPX et import de fichiers GPX ou KML (Locus Map, OsmAnd, Garmin).
- Fiche d'un spot (17/12/2026) : « Y aller » et le carnet en boutons, une rangée « À voir ici », « Bon à savoir » (zone de quiétude proche, meilleur moment), puis des tuiles qui ouvrent chaque partie (espaces naturels, espèces sensibles et envahissantes, poissons, agir près d'ici, carnet, animal en détresse) ; description, liens et sources dans « Pour aller plus loin ».
- Recherche (17/12/2026) : spots, lieux et espèces dans la même barre. Les espèces (oiseaux, mammifères, poissons de France et de Suisse) viennent de `index-especes.json`, refait chaque mois par GitHub Actions (script `tools/especes.py`), avec une recherche GBIF en secours. La vue d'une espèce montre les spots proches où elle est signalée, ses meilleurs mois autour et sa fiche.
- Fiches espèces : statut et réglementation en France (protection nationale, listes rouges, directives européennes, plan national d'actions, d'après TAXREF) et rappel suisse ; « Pour aller plus loin » avec des études récentes en accès libre (OpenAlex) et les fiches INPN, GBIF et Wikipédia.
- Règles à connaître dans chaque espace protégé et rappel de la loi dans Aide (France et Suisse).

- Légende (19/12/2026) : sous les spots, les espaces naturels affichés avec leurs couleurs (lues sur les légendes officielles, dossier legend/, robot « Légendes des espaces naturels »). Couche des parcs nationaux corrigée (Patrinat_PN2_France : cœur et aire d'adhésion), réserves naturelles de Corse ajoutées. Tours d'observation exclues des spots dans les aérodromes, les terrains militaires ou quand l'accès est interdit ou privé.

- Mise à jour du 27/12/2026 : bouton Partager sur les fiches des spots et des espèces (liens `#s=<spot>@<lat>,<lng>` et `#e=<clé GBIF>`) ; « Ce spot pose problème ? » masque un spot sur l'appareil et permet de le signaler (`exclus.json` retire un spot pour tout le monde) ; sept couches d'espaces naturels de plus, rangées par groupes ; listes « À voir ici » préparées chaque mois (dossier `voir/`, script `tools/voir.py`) ; quiz de 72 photos tirées au hasard ; mesure d'audience sans cookies, allumée le 28/12/2026 (constantes `STAT` et `STATP` : compte GoatCounter « speedflymap », pages rangées sous `/affut/`) ; rubrique Confidentialité dans Profil. Page de présentation `presentation.html` (captures dans `captures/`, affichette A4 à l'impression) et liens directs `#v=accueil`, `carte`, `saison`, `jardin`, `conseil`, `quiz`, `aide`. Les robots sont réveillés à leur date par `.github/workflows/robots.yml`, sur la branche `main`.

## Installer sur Android
Ouvre l'adresse dans Chrome, puis menu ⋮ et « Installer l'application ».

## Données et licences
- Spots : © contributeurs OpenStreetMap, ODbL.
- Observations : GBIF.org et ses fournisseurs de données, CC0 et CC BY 4.0.
- Fiches espèces : Wikipédia (CC BY-SA) et textes Affût. Photos du quiz : Wikimedia Commons, auteurs crédités.
- Espaces naturels : PatriNat (OFB, MNHN) et IGN ; OFEV et swisstopo.
- Poissons : Hub'Eau (Eaufrance), pêches scientifiques de l'OFB et de ses partenaires (base Aspe).
- Zones de quiétude : Biodiv'Sports. Météo : Open-Meteo. Fonds : OpenTopoMap, IGN, swisstopo, Esri.
- Agenda, balades et contacts : sélection Affût, sources citées dans chaque fiche.

Le carnet reste dans le navigateur de chaque appareil : rien n'est stocké ici.

## Licence
© 2026 Disc0d0g, tous droits réservés : voir le fichier `LICENSE`. Le code et les contenus ne sont pas réutilisables sans accord écrit ; les données de tiers gardent leurs propres licences.

## Mettre à jour
Remplacer les fichiers de la branche `gh-pages`.
