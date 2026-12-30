/**
 * Affût · crée le formulaire « Test de 5 minutes » dans ton Google Drive.
 * Version du 29/12/2026 : peut rester dans le même projet que tes autres formulaires.
 *
 * Mode d'emploi :
 * 1. Dans ton projet Apps Script : « + » à côté de « Fichiers », puis « Script ». Nomme-le « test », colle ce texte, enregistre.
 * 2. En haut, choisis la fonction « creerFormulaireTest », puis clique sur « Exécuter ».
 * 3. Si Google le demande, autorise l'accès (« Paramètres avancés », « Accéder au projet (non sécurisé) », « Autoriser »).
 * 4. Le journal affiche deux lignes « POUR L'APPLI » : copie-les et envoie-les à Claude.
 *
 * Lancée deux fois par erreur, la fonction ne crée pas de doublon : elle réaffiche les deux lignes.
 * Le formulaire ne montre pas ton nom et ne demande aucune donnée personnelle.
 */

function creerFormulaireTest() {
  const props = PropertiesService.getScriptProperties();
  const dejaFait = props.getProperty("TEST5MIN_LIGNES");
  if (dejaFait) {
    Logger.log("Ce formulaire existe déjà. Voici ses lignes :\n" + dejaFait);
    return;
  }

  const form = FormApp.create("Affût · Test de 5 minutes");
  form.setDescription(
      "Merci d'avoir testé Affût ! Tout est déjà rempli par l'appli : relis si tu veux, " +
      "puis touche « Envoyer » tout en bas. Pas besoin de donner ton nom.")
    .setCollectEmail(false)
    .setLimitOneResponsePerUser(false)
    .setAllowResponseEdits(false)
    .setShowLinkToRespondAgain(false)
    .setConfirmationMessage("Merci ! Tes réponses sont bien envoyées. Tu peux revenir dans l'appli.");

  const qFacile = form.addScaleItem()
    .setTitle("C'était facile ?")
    .setBounds(1, 5)
    .setLabels("Pas du tout", "Très facile")
    .setRequired(true);

  // Mêmes mots que dans l'appli (tAsk dans index.html), pour que la réponse se coche toute seule.
  const qRouvrir = form.addMultipleChoiceItem()
    .setTitle("Tu rouvrirais Affût d'ici un mois ?")
    .setChoiceValues(["Oui", "Peut-être", "Non"])
    .setRequired(true);

  const qChanger = form.addParagraphTextItem()
    .setTitle("La chose à changer en premier ?")
    .setHelpText("Facultatif. N'écris rien de personnel.");

  const qMissions = form.addParagraphTextItem()
    .setTitle("Les trois missions")
    .setHelpText("Rempli par l'appli : ce qui a marché et le temps passé.");

  const qAppareil = form.addTextItem()
    .setTitle("L'appareil")
    .setHelpText("Rempli par l'appli : téléphone ou ordinateur.");

  const ss = SpreadsheetApp.create("Affût · Réponses au test de 5 minutes");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  // Numéros des questions préremplies par l'appli
  const entry = (item, value) => {
    const m = form.createResponse().withItemResponse(item.createResponse(value)).toPrefilledUrl().match(/entry\.(\d+)=/);
    return m ? "entry." + m[1] : "";
  };
  const lien = form.getPublishedUrl().replace(/\?.*$/, "");
  const numeros = {
    m: entry(qMissions, "test"),
    f: entry(qFacile, 3),
    r: entry(qRouvrir, "Oui"),
    c: entry(qChanger, "test"),
    a: entry(qAppareil, "test")
  };

  const lignes =
    "POUR L'APPLI : TEST_URL = '" + lien + "'\n" +
    "POUR L'APPLI : TEST_E = " + JSON.stringify(numeros);
  props.setProperty("TEST5MIN_LIGNES", lignes);

  Logger.log("Modifier le formulaire : " + form.getEditUrl());
  Logger.log("Tableur des réponses : " + ss.getUrl());
  Logger.log(lignes);
}
