/**
 * Affût · crée le formulaire « Proposer une balade, un contact ou un évènement » dans ton Google Drive.
 * Version du 29/12/2026 : peut rester dans le même projet que tes autres formulaires.
 *
 * Mode d'emploi :
 * 1. Dans ton projet Apps Script : « + » à côté de « Fichiers », puis « Script ». Nomme-le « propositions », colle ce texte, enregistre.
 * 2. En haut, choisis la fonction « creerFormulairePropositions », puis clique sur « Exécuter ».
 * 3. Si Google le demande, autorise l'accès (« Paramètres avancés », « Accéder au projet (non sécurisé) », « Autoriser »).
 * 4. Le journal affiche deux lignes « POUR L'APPLI » : copie-les et envoie-les à Claude.
 * 5. Si tu veux un e-mail à chaque proposition : choisis « activerAlertesPropositions » et clique sur « Exécuter », une seule fois.
 *
 * Lancée deux fois par erreur, la fonction ne crée pas de doublon : elle réaffiche les deux lignes.
 * Le formulaire ne montre pas ton nom et ne demande aucune donnée personnelle.
 */

// Mêmes mots que dans l'appli (PROPT dans index.html), pour que le choix se coche tout seul.
const PROPO_TYPES = [
  "Une balade en famille",
  "Un contact ou un centre de soins",
  "Un évènement ou une sortie"
];

function creerFormulairePropositions() {
  const props = PropertiesService.getScriptProperties();
  const dejaFait = props.getProperty("PROPO_LIGNES");
  if (dejaFait) {
    Logger.log("Ce formulaire existe déjà. Voici ses lignes :\n" + dejaFait);
    return;
  }

  const form = FormApp.create("Affût · Proposer un lieu ou un rendez-vous");
  form.setDescription(
      "Tu connais une balade facile avec de la faune à voir, un centre de soins ou une sortie nature qui manque dans Affût ? " +
      "Propose-le ici. Chaque proposition est vérifiée avant d'être ajoutée.\n\n" +
      "Pas besoin de donner ton nom. N'indique jamais l'emplacement d'un nid, d'un terrier ou d'une espèce sensible.")
    .setCollectEmail(false)
    .setLimitOneResponsePerUser(false)
    .setAllowResponseEdits(false)
    .setShowLinkToRespondAgain(true)
    .setConfirmationMessage("Merci ! Ta proposition est bien envoyée. Elle sera vérifiée avant d'être ajoutée à Affût.");

  const qType = form.addMultipleChoiceItem()
    .setTitle("Que veux-tu proposer ?")
    .setChoiceValues(PROPO_TYPES)
    .setRequired(true);

  form.addTextItem()
    .setTitle("Son nom")
    .setHelpText("Par exemple : Sentier des castors, Centre de soins de…, Comptage des oiseaux d'eau")
    .setRequired(true);

  form.addTextItem()
    .setTitle("Où ?")
    .setHelpText("La commune, et le point de départ pour une balade")
    .setRequired(true);

  form.addTextItem()
    .setTitle("Un lien ou un téléphone pour vérifier")
    .setHelpText("Site officiel, page de l'organisateur, numéro public…");

  form.addTextItem()
    .setTitle("Quand ?")
    .setHelpText("Pour un évènement : la ou les dates. Pour une balade : la meilleure saison.");

  form.addParagraphTextItem()
    .setTitle("Précisions")
    .setHelpText("Durée, poussette ou fauteuil possibles, animaux à voir, règles sur place…");

  const ss = SpreadsheetApp.create("Affût · Propositions");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  // Numéro de la question préremplie par l'appli
  const m = form.createResponse().withItemResponse(qType.createResponse(PROPO_TYPES[0])).toPrefilledUrl().match(/entry\.(\d+)=/);
  const lien = form.getPublishedUrl().replace(/\?.*$/, "");
  const lignes = "POUR L'APPLI : PROP_URL = '" + lien + "'\n" +
    "POUR L'APPLI : PROP_E = " + JSON.stringify({ type: m ? "entry." + m[1] : "" });

  props.setProperty("PROPO_FORM_ID", form.getId());
  props.setProperty("PROPO_LIGNES", lignes);
  Logger.log("Modifier le formulaire : " + form.getEditUrl());
  Logger.log("Tableur des propositions : " + ss.getUrl());
  Logger.log(lignes);
}

/** À lancer une seule fois : un e-mail à chaque proposition. */
function activerAlertesPropositions() {
  const id = PropertiesService.getScriptProperties().getProperty("PROPO_FORM_ID");
  if (!id) throw new Error("Lance d'abord la fonction creerFormulairePropositions.");
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === "surProposition")
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger("surProposition").forForm(id).onFormSubmit().create();
  Logger.log("Alertes activées : tu recevras un e-mail à chaque proposition.");
}

function surProposition(e) {
  const lignes = e.response.getItemResponses().map(r => r.getItem().getTitle() + " : " + r.getResponse());
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), "Affût · nouvelle proposition",
    lignes.join("\n") + "\n\nPour l'ajouter à l'appli : vérifie le lien, puis envoie ce message à Claude.");
}
