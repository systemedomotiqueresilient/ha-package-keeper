// Package Keeper : panneau latéral (administrateurs uniquement).
// JavaScript sans dépendance ni compilation. Tout texte venant d'un fichier est
// inséré avec textContent, jamais en HTML.

// Doit être identique à VERSION (const.py) : un test le vérifie
const PANEL_VERSION = "0.9.0";

const TEXTS = {
  fr: {
    title: "Package Keeper",
    intro: "Collez le package proposé par l'IA, vérifiez-le, puis enregistrez-le. En cas d'erreur de configuration, l'ancienne version est remise automatiquement.",
    packages: "Packages",
    newPackage: "Nouveau package",
    deleted: "Supprimés (restaurables)",
    none: "Aucun package pour l'instant.",
    name: "Nom du fichier (lettres minuscules, chiffres, _)",
    namePlaceholder: "ex. salon_derivees (la pièce, puis la fonction)",
    check: "Vérifier",
    modernize: "Moderniser",
    modernizeHint: "Réécrire la syntaxe ancienne (service, platform, trigger/condition/action en liste) dans l'éditeur, sans rien enregistrer",
    modernizeNone: "Rien à moderniser : ce package utilise déjà la syntaxe actuelle.",
    modernizeDone: "{n} remplacement(s) faits dans l'éditeur, pas encore enregistrés. Relisez, puis « Vérifier » et « Enregistrer » : le contrôle et le retour arrière habituels s'appliquent.",
    modernizeLine: "Ligne {line} : {old} → {new}",
    modernizeUndo: "Annuler la modernisation",
    save: "Enregistrer",
    history: "Historique",
    del: "Supprimer",
    rename: "Renommer",
    renamePrompt: "Nouveau nom pour « {name} » (lettres minuscules, chiffres, _ ; sous-dossier possible avec /). Les entités ne changent pas.",
    close: "Fermer",
    view: "Voir",
    restore: "Restaurer",
    reload: "Recharger maintenant",
    confirmDelete: "Supprimer « {name} » ? Une sauvegarde est conservée : vous pourrez le restaurer.",
    confirmDeleteUsed: "Attention : d'autres packages utilisent des entités créées par « {name} » :\n\n{list}\n\nIls ne fonctionneront plus correctement. Supprimer quand même ? (Une sauvegarde est conservée.)",
    search: "Rechercher (nom ou description)",
    count: "{shown} / {total}",
    noMatch: "Aucun package ne correspond.",
    choose: "Choisir un package…",
    rootFolder: "Dossier principal",
    confirmRestore: "Remplacer « {name} » par la version du {date} ?",
    checked: "Vérification réussie : le package est lisible. Rien n'a encore été enregistré.",
    saved: "Package « {name} » enregistré. La configuration est valide.",
    restored: "Package « {name} » restauré. La configuration est valide.",
    deletedOk: "Package « {name} » supprimé. Une sauvegarde est conservée.",
    renamedOk: "Package « {old} » renommé en « {name} », avec son historique. Les entités sont inchangées : rien à recharger.",
    rolledBack: "Modification annulée : la configuration ne passait plus le contrôle de Home Assistant. L'ancienne version a été remise.",
    reloadHint: "À recharger pour prendre effet :",
    restartHint: "Redémarrage de Home Assistant nécessaire pour : {list}. Paramètres → Système → Redémarrer (ou Deferred Restart si vous l'utilisez).",
    reloaded: "Rechargé : {list}.",
    removedCheck: "Si vous enregistrez, ces entités ne seront plus fournies : {list}",
    removedDone: "Ces entités ne sont plus fournies par le package : {list}",
    orphans: "Toujours présentes dans Home Assistant, marquées « non fournies » : {list}. Vous pouvez les supprimer :",
    orphansLink: "Paramètres → Entités",
    advice: "À vérifier avant d'aller plus loin — avis d'Entity Brief (une entité créée par ce package lui-même n'existe pas encore et peut être signalée à tort)",
    adviceErrors: "Erreurs probables",
    adviceWarnings: "Avertissements",
    backups: "Versions sauvegardées de « {name} »",
    noBackup: "Aucune sauvegarde.",
    unsaved: "Modifications non enregistrées : les abandonner ?",
    importInfo: "Automatisation « {alias} » importée depuis l'éditeur, avec un nouvel id. Relisez, choisissez le nom du fichier, puis « Enregistrer ». Ensuite, supprimez l'ancienne dans l'éditeur : tant qu'elle existe, Package Keeper ne recharge pas les automatisations, sinon les deux tourneraient. La nouvelle ne reprend ni la pièce, ni les étiquettes, ni la catégorie de l'ancienne : notez-les avant de la supprimer.",
    importModernized: "{n} élément(s) de syntaxe ancienne déjà modernisé(s).",
    importOpen: "Ouvrir l'ancienne dans l'éditeur",
    importWaiting: "L'ancienne automatisation « {alias} » existe encore. Supprimez-la dans l'éditeur (menu ⋮ → Supprimer), puis :",
    importCheck: "Vérifier et recharger",
    importDone: "L'ancienne automatisation a été supprimée : le package a pris le relais. Sa pièce, ses étiquettes et sa catégorie ne suivent pas : redonnez-les-lui dans ses paramètres.",
    importOpenNew: "Ouvrir la nouvelle",
    importButton: "Importer depuis l'éditeur",
    importChoose: "Automatisation de l'éditeur à transformer en package",
    importNone: "Aucune automatisation avec un id.",
    importUnavailable: "indisponible",
    importNotEditor: "configuration introuvable dans l'éditeur : cette automatisation vient sans doute d'un package ou d'un fichier YAML",
    importFailed: "Import impossible : {msg}",
    disabledTitle: "Les packages ne sont pas activés",
    disabledText: "Package Keeper ne modifie jamais configuration.yaml. Ajoutez vous-même ces lignes au début de /config/configuration.yaml, puis redémarrez Home Assistant :",
    disabledHow: "Pour éditer configuration.yaml : installez l'application complémentaire Samba share (Paramètres → Modules complémentaires) si ce n'est pas déjà fait, ouvrez le partage « config » depuis votre ordinateur, puis modifiez le fichier avec un éditeur de texte comme Notepad++ (en UTF-8, sans tabulations). Faites une sauvegarde avant.",
    mergeMode: "Mode « include_dir_merge_named » : chaque fichier doit commencer par le nom du package, puis son contenu en retrait.",
    folder: "Dossier : {dir}",
    git: { ok: "Git : à jour", pending: "Git : {n} en attente", paused: "Git : en pause", error: "Git : erreur", unavailable: "Git : absent" },
    auditRun: "Vérifier tous les packages",
    auditRunning: "Vérification en cours…",
    auditLast: "Dernière vérification : {date} (Home Assistant {version}) · {n} à revoir",
    auditNever: "Pas encore de vérification de tous les packages.",
    auditNoAdvisor: "La vérification de tous les packages nécessite Entity Brief.",
    auditDone: "Vérification terminée : {n} package(s) sur {total} à revoir.",
    auditBadgeError: "à corriger",
    auditBadgeWarning: "à moderniser",
    auditAdvice: "Signalé par la vérification du {date} (Home Assistant {version}) — avis d'Entity Brief. Pour une syntaxe ancienne, le bouton « Moderniser » fait la réécriture. Pour une erreur : donnez le contenu du fichier et cet avis à votre IA, puis collez sa proposition ici.",
    gitHint: "Synchronisation Git, détail dans le capteur « Synchronisation Git » et dans Paramètres → Réparations.",
    errors: {
      invalid_name: "Nom invalide : lettres minuscules, chiffres et _ uniquement (sous-dossier possible avec /).",
      symlink: "Ce chemin passe par un lien symbolique : refusé.",
      empty: "Le package est vide.",
      too_large: "Le package est trop volumineux (256 Ko au maximum).",
      yaml_error: "YAML illisible.",
      include_outside: "Un !include pointe hors de /config : refusé.",
      not_found: "Introuvable.",
      same_name: "C'est déjà le nom de ce package.",
      already_exists: "Un package porte déjà ce nom.",
      name_conflict: "Home Assistant nomme un package d'après son fichier, sans le dossier : ce nom est déjà pris par un autre package, les deux s'écraseraient.",
      packages_disabled: "Les packages ne sont pas activés dans configuration.yaml.",
      config_invalid: "La configuration de Home Assistant ne passait plus le contrôle.",
      invalid_content: "Le package contient des erreurs que Home Assistant ne signalerait qu'au démarrage. Rien n'a été écrit.",
      modernize_failed: "La réécriture automatique n'est pas sûre pour ce package : rien n'a été changé. Donnez son contenu et l'avis à votre IA.",
      not_an_automation: "Ce n'est pas une automatisation de l'éditeur (id manquant ou illisible).",
      unknown: "Erreur inattendue.",
    },
  },
  en: {
    title: "Package Keeper",
    intro: "Paste the package proposed by the AI, check it, then save it. If the configuration breaks, the previous version is put back automatically.",
    packages: "Packages",
    newPackage: "New package",
    deleted: "Deleted (restorable)",
    none: "No package yet.",
    name: "File name (lowercase letters, digits, _)",
    namePlaceholder: "e.g. living_room_derivatives (area first, then purpose)",
    check: "Check",
    modernize: "Modernise",
    modernizeHint: "Rewrite the old syntax (service, platform, list trigger/condition/action) in the editor, without saving anything",
    modernizeNone: "Nothing to modernise: this package already uses the current syntax.",
    modernizeDone: "{n} replacement(s) made in the editor, not saved yet. Review them, then Check and Save: the usual check and rollback apply.",
    modernizeLine: "Line {line}: {old} → {new}",
    modernizeUndo: "Undo the modernisation",
    save: "Save",
    history: "History",
    del: "Delete",
    rename: "Rename",
    renamePrompt: "New name for “{name}” (lowercase letters, digits, _; subfolder allowed with /). Entities do not change.",
    close: "Close",
    view: "View",
    restore: "Restore",
    reload: "Reload now",
    confirmDelete: "Delete “{name}”? A backup is kept: you will be able to restore it.",
    confirmDeleteUsed: "Warning: other packages use entities created by “{name}”:\n\n{list}\n\nThey will no longer work properly. Delete anyway? (A backup is kept.)",
    search: "Search (name or description)",
    count: "{shown} / {total}",
    noMatch: "No package matches.",
    choose: "Choose a package…",
    rootFolder: "Main folder",
    confirmRestore: "Replace “{name}” with the version from {date}?",
    checked: "Check passed: the package is readable. Nothing has been saved yet.",
    saved: "Package “{name}” saved. The configuration is valid.",
    restored: "Package “{name}” restored. The configuration is valid.",
    deletedOk: "Package “{name}” deleted. A backup is kept.",
    renamedOk: "Package “{old}” renamed to “{name}”, with its history. Entities are unchanged: nothing to reload.",
    rolledBack: "Change cancelled: the configuration no longer passed Home Assistant's check. The previous version was put back.",
    reloadHint: "Reload to apply:",
    restartHint: "Home Assistant restart required for: {list}. Settings → System → Restart (or Deferred Restart if you use it).",
    reloaded: "Reloaded: {list}.",
    removedCheck: "If you save, these entities will no longer be provided: {list}",
    removedDone: "These entities are no longer provided by the package: {list}",
    orphans: "Still present in Home Assistant, marked “not provided”: {list}. You can remove them:",
    orphansLink: "Settings → Entities",
    advice: "Check before going further — Entity Brief advice (an entity created by this package itself does not exist yet and may be wrongly reported)",
    adviceErrors: "Likely errors",
    adviceWarnings: "Warnings",
    backups: "Saved versions of “{name}”",
    noBackup: "No backup.",
    unsaved: "Unsaved changes: discard them?",
    importInfo: "Automation \"{alias}\" imported from the editor, with a new id. Review it, choose the file name, then \"Save\". Then delete the old one in the editor: while it exists, Package Keeper does not reload automations, or both would run. The new one does not take over the area, labels or category of the old one: note them before deleting it.",
    importModernized: "{n} old syntax item(s) already modernised.",
    importOpen: "Open the old one in the editor",
    importWaiting: "The old automation \"{alias}\" still exists. Delete it in the editor (⋮ menu → Delete), then:",
    importCheck: "Check and reload",
    importDone: "The old automation was deleted: the package has taken over. Its area, labels and category do not follow: set them again in its settings.",
    importOpenNew: "Open the new one",
    importButton: "Import from the editor",
    importChoose: "Editor automation to turn into a package",
    importNone: "No automation with an id.",
    importUnavailable: "unavailable",
    importNotEditor: "configuration not found in the editor: this automation probably comes from a package or a YAML file",
    importFailed: "Import not possible: {msg}",
    disabledTitle: "Packages are not enabled",
    disabledText: "Package Keeper never modifies configuration.yaml. Add these lines yourself at the top of /config/configuration.yaml, then restart Home Assistant:",
    disabledHow: "To edit configuration.yaml: install the Samba share add-on (Settings → Add-ons) if not done yet, open the “config” share from your computer, then edit the file with a text editor such as Notepad++ (UTF-8, no tabs). Make a backup first.",
    mergeMode: "“include_dir_merge_named” mode: each file must start with the package name, followed by its indented content.",
    folder: "Folder: {dir}",
    git: { ok: "Git: up to date", pending: "Git: {n} waiting", paused: "Git: paused", error: "Git: error", unavailable: "Git: missing" },
    auditRun: "Check all packages",
    auditRunning: "Checking…",
    auditLast: "Last check: {date} (Home Assistant {version}) · {n} to review",
    auditNever: "All packages have not been checked yet.",
    auditNoAdvisor: "Checking all packages requires Entity Brief.",
    auditDone: "Check finished: {n} of {total} package(s) to review.",
    auditBadgeError: "to fix",
    auditBadgeWarning: "to modernise",
    auditAdvice: "Flagged by the check of {date} (Home Assistant {version}) — Entity Brief advice. For old syntax, the Modernise button does the rewrite. For an error: give the file content and this advice to your AI, then paste its proposal here.",
    gitHint: "Git synchronisation, details in the “Git synchronisation” sensor and in Settings → Repairs.",
    errors: {
      invalid_name: "Invalid name: lowercase letters, digits and _ only (subfolder allowed with /).",
      symlink: "This path goes through a symbolic link: refused.",
      empty: "The package is empty.",
      too_large: "The package is too large (256 KB maximum).",
      yaml_error: "Unreadable YAML.",
      include_outside: "An !include points outside /config: refused.",
      not_found: "Not found.",
      same_name: "This is already the package's name.",
      already_exists: "A package already has this name.",
      name_conflict: "Home Assistant names a package after its file, without the folder: this name is already used by another package, one would overwrite the other.",
      packages_disabled: "Packages are not enabled in configuration.yaml.",
      config_invalid: "Home Assistant's configuration no longer passed the check.",
      invalid_content: "The package contains errors Home Assistant would only report at startup. Nothing was written.",
      modernize_failed: "The automatic rewrite is not safe for this package: nothing was changed. Give its content and the advice to your AI.",
      not_an_automation: "This is not an automation from the editor (missing or unreadable id).",
      unknown: "Unexpected error.",
    },
  },
};

// Nom de fichier proposé à l'import : l'identifiant de l'entité, sinon l'alias simplifié
function suggestedName(entityId, alias) {
  const base = ((entityId || "").replace(/^automation\./, "") || alias).normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
  return base.toLowerCase().replace(/[^a-z0-9_]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 80) || "automatisation";
}

const PACKAGES_SNIPPET = "homeassistant:\n  packages: !include_dir_named packages\n";

const STYLE = `
  /* La mise en page suit la largeur réellement disponible pour le panneau (requête de
     conteneur), jamais la taille de l'écran : dans le Hub SDR, le menu du hub prend déjà
     une colonne (spec 03, section 17 ; constat sur un MacBook Pro 13 pouces, 1280 × 800). */
  :host { display: block; height: 100%; container: pk / inline-size; background: var(--primary-background-color); color: var(--primary-text-color); font-family: var(--paper-font-body1_-_font-family, sans-serif); }
  .top { display: flex; align-items: center; gap: 12px; height: var(--header-height, 56px); padding: 0 16px; background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, white); font-size: 20px; }
  .wrap { display: grid; grid-template-columns: minmax(220px, 300px) 1fr; gap: 16px; padding: 16px; box-sizing: border-box; height: calc(100% - var(--header-height, 56px)); }
  @container pk (max-width: 900px) {
    /* Moins de 900 px pour le panneau : la liste passe au-dessus de l'éditeur, qui garde
       toute la largeur ; c'est la page qui défile, la barre reste collée en haut */
    .wrap { grid-template-columns: 1fr; height: auto; }
    .card { overflow: visible; }
    .card.side { max-height: 40vh; overflow: auto; }
  }
  .card { background: var(--card-background-color); border-radius: var(--ha-card-border-radius, 12px); box-shadow: var(--ha-card-box-shadow, none); border: 1px solid var(--divider-color); padding: 16px; overflow: auto; }
  h2 { font-size: 16px; margin: 0 0 8px; }
  .muted { color: var(--secondary-text-color); font-size: 13px; }
  ul { list-style: none; margin: 0; padding: 0; }
  li { padding: 8px; border-radius: 8px; cursor: pointer; }
  li:hover, li.active { background: var(--secondary-background-color); }
  li .n { font-family: var(--code-font-family, monospace); font-size: 14px; }
  li .d { font-size: 12px; color: var(--secondary-text-color); }
  .badge { display: inline-block; margin-left: 6px; padding: 0 6px; border-radius: 8px; font-size: 11px; font-family: var(--paper-font-body1_-_font-family, sans-serif); vertical-align: middle; background: var(--warning-color, #ffa600); color: #fff; }
  .badge.error { background: var(--error-color, #db4437); }
  .audit { margin: 8px 0; }
  button { font: inherit; border: none; border-radius: 8px; padding: 8px 14px; cursor: pointer; background: var(--primary-color); color: var(--text-primary-color, white); }
  button.flat, a.button { background: transparent; color: var(--primary-color); border: 1px solid var(--divider-color); }
  a.button { font: inherit; border-radius: 8px; padding: 8px 14px; text-decoration: none; display: inline-block; }
  button.danger { background: var(--error-color); }
  button:disabled { opacity: .5; cursor: default; }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
  input[type=text], input[type=search] { font: inherit; width: 100%; box-sizing: border-box; padding: 8px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); font-family: var(--code-font-family, monospace); }
  textarea { width: 100%; min-height: 420px; box-sizing: border-box; font-family: var(--code-font-family, monospace); font-size: 13px; padding: 8px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); }
  .editor { margin-top: 8px; min-height: 420px; border: 1px solid var(--divider-color); border-radius: 8px; overflow: hidden; }
  .msg { padding: 10px 12px; border-radius: 8px; margin: 8px 0; white-space: pre-wrap; }
  .ok { background: rgba(67,160,71,.15); }
  .err { background: rgba(219,68,55,.15); }
  .info { background: var(--secondary-background-color); }
  .warn { background: rgba(255,152,0,.18); border-left: 4px solid var(--warning-color, #ff9800); }
  .search { margin-bottom: 4px; }
  .top .version { font-size: 14px; opacity: .7; }
  .top .git { font-size: 13px; padding: 2px 8px; border-radius: 10px; background: rgba(255,255,255,.18); }
  .top .git.error, .top .git.paused { background: var(--error-color, #db4437); }
  .head-embedded { display: flex; align-items: center; gap: 12px; padding: 12px 16px 0; font-size: 13px; color: var(--secondary-text-color); }
  .head-embedded .git { padding: 2px 8px; border-radius: 10px; background: var(--secondary-background-color, rgba(0,0,0,.06)); color: var(--primary-text-color); }
  .head-embedded .git.error, .head-embedded .git.paused { background: var(--error-color, #db4437); color: #fff; }
  /* Dans le Hub SDR : même principe qu'en page autonome, chaque colonne défile
     dans sa carte, ce qui garde la barre de boutons collante (0.6.1). La hauteur
     retire la barre du hub et la ligne de version. */
  @container pk (min-width: 901px) { .wrap.embedded { height: calc(100vh - var(--header-height, 56px) - 52px); } }
  .toolbar { position: sticky; top: -16px; z-index: 2; background: var(--card-background-color); margin: 0 -16px; padding: 4px 16px 8px; border-bottom: 1px solid var(--divider-color); }
  .toolbar .bar { margin: 8px 0 4px; }
  .results { max-height: 40vh; overflow: auto; }
  .folder { font-size: 12px; font-weight: 500; color: var(--secondary-text-color); margin: 10px 0 2px; text-transform: uppercase; }
  select { font: inherit; width: 100%; padding: 8px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); }
  pre { white-space: pre-wrap; font-family: var(--code-font-family, monospace); font-size: 12px; margin: 6px 0 0; }
  .dialog { position: fixed; inset: 0; background: rgba(0,0,0,.4); display: flex; align-items: center; justify-content: center; z-index: 10; }
  .dialog .card { width: min(700px, 92vw); max-height: 80vh; overflow: auto; }
`;

class PackageKeeperPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._state = { overview: null, current: null, isNew: false, newName: "", text: "", original: "", result: null, busy: false, filter: "" };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (this._editor && this._editor.tagName === "HA-CODE-EDITOR") this._editor.hass = hass;
    if (first) this._init();
  }

  set narrow(value) {
    const changed = this._narrow !== value;
    this._narrow = value;
    if (changed && this._root) this._render();
  }
  set panel(_value) {}
  // Hub SDR (0.6.0) : la coquille du hub dessine la barre de titre et le menu
  set hub(value) {
    this._hub = value;
    if (this._root) this._render();
  }
  set section(_value) {}

  get _embedded() {
    return Boolean(this._hub?.embedded);
  }

  get t() {
    const lang = (this._hass?.language || "en").startsWith("fr") ? "fr" : "en";
    return TEXTS[lang];
  }

  _fmt(text, values = {}) {
    return text.replace(/\{(\w+)\}/g, (_, key) => values[key] ?? "");
  }

  _el(tag, attrs = {}, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs)) {
      if (key === "onclick") el.addEventListener("click", value);
      else if (key === "text") el.textContent = value;
      else if (value === true) el.setAttribute(key, "");
      else if (value !== false && value != null) el.setAttribute(key, value);
    }
    for (const child of children) if (child) el.append(child);
    return el;
  }

  async _ws(type, data = {}) {
    return this._hass.callWS({ type: `package_keeper/${type}`, ...data });
  }

  async _init() {
    this.shadowRoot.replaceChildren();
    this.shadowRoot.append(this._el("style", { text: STYLE }));
    this._root = this._el("div");
    this.shadowRoot.append(this._root);
    // Une mise à jour s'accompagne d'un redémarrage de HA : à la reconnexion,
    // et quand l'onglet redevient visible, on revérifie la version.
    this._hass.connection?.addEventListener?.("ready", () => this._refresh());
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible" && this.isConnected) this._refresh();
    });
    await this._refresh();
    // Lien « Ouvrir dans Package Keeper » d'Entity Brief (0.9.0) : ?automation=<id>
    const params = new URLSearchParams(window.location.search);
    const id = params.get("automation");
    if (id) {
      params.delete("automation");
      const query = params.toString();
      history.replaceState(history.state, "", `${window.location.pathname}${query ? `?${query}` : ""}`);
      await this._importAutomation(id);
    }
  }

  // Automatisation de l'éditeur dont l'attribut id vaut configId (état public de HA)
  _editorAutomation(configId) {
    return Object.values(this._hass.states).find((st) =>
      st.entity_id.startsWith("automation.") && String(st.attributes?.id) === configId);
  }

  // Importer une automatisation de l'éditeur (0.9.0) : sa configuration est lue par l'API de
  // l'éditeur de HA, jamais dans automations.yaml ; rien n'est écrit avant « Enregistrer »
  async _importAutomation(configId) {
    if (this._dirty() && !confirm(this.t.unsaved)) return;
    const s = this._state;
    try {
      let config;
      try {
        config = await this._hass.callApi("GET", `config/automation/config/${encodeURIComponent(configId)}`);
      } catch (_err) {
        throw new Error(this.t.importNotEditor);
      }
      const state = this._editorAutomation(configId);
      const name = suggestedName(state?.entity_id, String(config?.alias || ""));
      const r = await this._ws("from_automation", { config, name });
      Object.assign(s, { current: "", isNew: true, newName: name, text: r.text, original: "", result: null, modernized: null,
        importing: { oldId: r.old_id, newId: r.new_id, alias: r.alias, modernized: r.modernized, done: false } });
    } catch (err) {
      s.result = { ok: false, error: "import", detail: this._fmt(this.t.importFailed, { msg: err.message || err.body?.message || err.error || "?" }) };
    }
    this._render();
  }

  // Choix d'une automatisation (0.9.0) : celles qui ont un id, indisponibles d'abord
  _chooseAutomation() {
    const t = this.t;
    const autos = Object.values(this._hass.states)
      .filter((st) => st.entity_id.startsWith("automation.") && st.attributes?.id != null)
      .map((st) => ({ id: String(st.attributes.id), name: st.attributes.friendly_name || st.entity_id, entityId: st.entity_id, unavailable: st.state === "unavailable" }))
      .sort((a, b) => (b.unavailable - a.unavailable) || a.name.localeCompare(b.name));
    const box = this._el("div", { class: "card" }, this._el("h2", { text: t.importChoose }));
    if (!autos.length) box.append(this._el("p", { class: "muted", text: t.importNone }));
    const list = this._el("ul");
    for (const a of autos) {
      list.append(this._el("li", { onclick: () => { dialog.remove(); this._importAutomation(a.id); } },
        this._el("div", { class: "n", text: a.unavailable ? `${a.name} · ${t.importUnavailable}` : a.name }),
        this._el("div", { class: "muted", text: a.entityId })));
    }
    box.append(list, this._el("div", { class: "bar" },
      this._el("button", { class: "flat", text: t.close, onclick: () => dialog.remove() })));
    const dialog = this._el("div", { class: "dialog" }, box);
    dialog.addEventListener("click", (ev) => { if (ev.target === dialog) dialog.remove(); });
    this.shadowRoot.append(dialog);
  }

  async _checkImportAndReload(services) {
    const imp = this._state.importing;
    if (imp && this._editorAutomation(imp.oldId)) {
      imp.waitingAgain = true;
      this._render();
      return;
    }
    if (imp) imp.done = true;
    await this._reload(services);
  }

  _renderImport() {
    const imp = this._state.importing;
    if (!imp) return null;
    const t = this.t;
    if (imp.done) {
      return this._el("div", { class: "msg ok", text: t.importDone },
        this._el("div", { class: "bar" },
          this._el("a", { class: "button", href: `/config/automation/edit/${encodeURIComponent(imp.newId)}`, text: t.importOpenNew })));
    }
    const box = this._el("div", { class: "msg info", text: this._fmt(t.importInfo, { alias: imp.alias }) });
    if (imp.modernized) box.append(this._el("div", { text: this._fmt(t.importModernized, { n: imp.modernized }) }));
    box.append(this._el("div", { class: "bar" },
      this._el("a", { class: "button flat", href: `/config/automation/edit/${encodeURIComponent(imp.oldId)}`, text: t.importOpen })));
    return box;
  }

  async _refresh() {
    try {
      this._state.overview = await this._ws("overview");
    } catch (err) {
      this._state.result = { ok: false, error: "unknown", detail: err.message };
    }
    this._render();
  }

  _dirty() {
    return this._state.text !== this._state.original;
  }

  async _open(name) {
    if (this._dirty() && !confirm(this.t.unsaved)) return;
    const { text } = await this._ws("read", { name });
    Object.assign(this._state, { current: name, isNew: false, text, original: text, result: null, modernized: null, importing: null });
    this._render();
  }

  // Vérification de tous les packages (0.7.0)
  _auditOf(name) {
    return this._state.overview?.audit?.results?.[name] || null;
  }

  _auditDate() {
    const at = this._state.overview?.audit?.checked_at;
    return at ? new Date(at).toLocaleString(this._hass.language) : "";
  }

  _badge(name) {
    const found = this._auditOf(name);
    if (!found) return null;
    const error = Boolean(found.errors?.length);
    return this._el("span", { class: error ? "badge error" : "badge", text: error ? this.t.auditBadgeError : this.t.auditBadgeWarning });
  }

  async _auditAll() {
    const s = this._state;
    s.auditing = true;
    this._render();
    try {
      const r = await this._ws("audit");
      s.auditMessage = r.ok
        ? this._fmt(this.t.auditDone, { n: Object.keys(r.results || {}).length, total: r.total ?? (s.overview?.packages || []).length })
        : (r.error === "no_advisor" ? this.t.auditNoAdvisor : r.error);
      await this._refresh();
    } catch (err) {
      s.auditMessage = err.message;
    } finally {
      s.auditing = false;
      this._render();
    }
  }

  _renderAudit() {
    const t = this.t;
    const s = this._state;
    const a = s.overview?.audit;
    if (!a) return null;
    const box = this._el("div", { class: "audit" });
    let line;
    if (!a.advisor) line = t.auditNoAdvisor;
    else if (a.checked_at) line = this._fmt(t.auditLast, { date: this._auditDate(), version: a.version, n: Object.keys(a.results || {}).length });
    else line = t.auditNever;
    box.append(this._el("div", { class: "muted", text: s.auditMessage || line }));
    if (a.advisor) {
      box.append(this._el("div", { class: "bar" }, this._el("button", {
        class: "flat", disabled: s.auditing || a.running, text: s.auditing ? t.auditRunning : t.auditRun, onclick: () => this._auditAll(),
      })));
    }
    return box;
  }

  _new() {
    if (this._dirty() && !confirm(this.t.unsaved)) return;
    Object.assign(this._state, { current: "", isNew: true, newName: "", text: "", original: "", result: null, modernized: null, importing: null });
    this._render();
  }

  // Bouton « Moderniser » (0.8.0) : le serveur réécrit le texte, rien n'est enregistré
  async _modernize() {
    const s = this._state;
    s.busy = true;
    this._render();
    try {
      const r = await this._ws("modernize", { text: s.text });
      s.result = null;
      s.modernized = { changes: r.changes || [], previous: s.text };
      if (r.changes?.length) s.text = r.text;
    } catch (err) {
      s.modernized = null;
      s.result = { ok: false, error: err.code || "unknown", detail: err.message };
    } finally {
      s.busy = false;
      this._render();
    }
  }

  _undoModernize() {
    const s = this._state;
    if (s.modernized) s.text = s.modernized.previous;
    s.modernized = null;
    this._render();
  }

  _renderModernized() {
    const m = this._state.modernized;
    if (!m) return null;
    const t = this.t;
    if (!m.changes.length) return this._el("div", { class: "msg ok", text: t.modernizeNone });
    const box = this._el("div", { class: "msg info", text: this._fmt(t.modernizeDone, { n: m.changes.length }) });
    box.append(this._el("pre", { text: m.changes.map((c) => this._fmt(t.modernizeLine, c)).join("\n") }));
    box.append(this._el("div", { class: "bar" }, this._el("button", { class: "flat", text: t.modernizeUndo, onclick: () => this._undoModernize() })));
    return box;
  }

  async _run(kind) {
    const s = this._state;
    s.modernized = null;
    const name = s.isNew ? s.newName.trim() : s.current;
    s.busy = true;
    this._render();
    try {
      if (kind === "delete") {
        const { dependents } = await this._ws("dependents", { name });
        const used = Object.entries(dependents || {}).map(([pkg, ids]) => `• ${pkg} : ${ids.join(", ")}`);
        const question = used.length
          ? this._fmt(this.t.confirmDeleteUsed, { name, list: used.join("\n") })
          : this._fmt(this.t.confirmDelete, { name });
        if (!confirm(question)) return;
        s.result = await this._ws("delete", { name, confirm: true });
        if (s.result.ok) Object.assign(s, { current: null, isNew: false, text: "", original: "" });
      } else if (kind === "rename") {
        const answer = prompt(this._fmt(this.t.renamePrompt, { name }), name);
        if (answer === null || !answer.trim() || answer.trim() === name) return;
        s.result = await this._ws("rename", { name, new_name: answer.trim() });
        if (s.result.ok) s.current = s.result.name; // modifications non enregistrées conservées
      } else {
        s.result = await this._ws("save", { name, text: s.text, dry_run: kind === "check" });
        if (s.result.ok && kind === "save") Object.assign(s, { current: name, isNew: false, original: s.text });
      }
      await this._refresh();
    } catch (err) {
      s.result = { ok: false, error: err.code || "unknown", detail: err.message };
    } finally {
      s.busy = false;
      this._render();
    }
  }

  async _reload(services) {
    try {
      const entities = this._state.result?.removed || [];
      const { reloaded, orphans } = await this._ws("reload", { services, entities });
      this._state.result = { ...this._state.result, reload: [], reloadedNow: reloaded, orphans };
    } catch (err) {
      this._state.result = { ok: false, error: "unknown", detail: err.message };
    }
    this._render();
  }

  async _history(name) {
    const { backups } = await this._ws("backups", { name });
    const t = this.t;
    const box = this._el("div", { class: "card" }, this._el("h2", { text: this._fmt(t.backups, { name }) }));
    const preview = this._el("pre");
    if (!backups.length) box.append(this._el("p", { class: "muted", text: t.noBackup }));
    const list = this._el("ul");
    for (const b of backups) {
      const date = new Date(b.date).toLocaleString(this._hass.language);
      const row = this._el("li", {},
        this._el("div", { class: "n", text: `${date} · ${b.reason}` }),
        this._el("div", { class: "bar" },
          this._el("button", { class: "flat", text: t.view, onclick: async () => {
            preview.textContent = (await this._ws("read_backup", { name, backup: b.id })).text;
          } }),
          this._el("button", { text: t.restore, onclick: async () => {
            if (!confirm(this._fmt(t.confirmRestore, { name, date }))) return;
            dialog.remove();
            this._state.result = await this._ws("restore", { name, backup: b.id });
            if (this._state.result.ok) {
              const { text } = await this._ws("read", { name });
              Object.assign(this._state, { current: name, isNew: false, text, original: text });
            }
            await this._refresh();
          } }),
        ),
      );
      list.append(row);
    }
    box.append(list, preview, this._el("div", { class: "bar" },
      this._el("button", { class: "flat", text: t.close, onclick: () => dialog.remove() })));
    const dialog = this._el("div", { class: "dialog" }, box);
    dialog.addEventListener("click", (ev) => { if (ev.target === dialog) dialog.remove(); });
    this.shadowRoot.append(dialog);
  }

  _makeEditor() {
    const s = this._state;
    const onChange = (value) => {
      s.text = value;
    };
    if (customElements.get("ha-code-editor")) {
      const editor = document.createElement("ha-code-editor");
      editor.mode = "yaml";
      editor.hass = this._hass;
      editor.value = s.text;
      editor.addEventListener("value-changed", (ev) => onChange(ev.detail.value));
      this._editor = editor;
      return this._el("div", { class: "editor" }, editor);
    }
    const area = this._el("textarea", { spellcheck: "false" });
    area.value = s.text;
    area.addEventListener("input", () => onChange(area.value));
    this._editor = area;
    return area;
  }

  _renderStoredAudit() {
    const s = this._state;
    const found = s.current && !s.isNew ? this._auditOf(s.current) : null;
    if (!found || s.result) return null;
    const t = this.t;
    const a = s.overview.audit;
    const adv = this._el("div", { class: "msg warn", text: this._fmt(t.auditAdvice, { date: this._auditDate(), version: a.version }) });
    for (const [key, label] of [["errors", t.adviceErrors], ["warnings", t.adviceWarnings]]) {
      if (found[key]?.length) adv.append(this._el("pre", { text: `${label} :\n- ${found[key].join("\n- ")}` }));
    }
    return adv;
  }

  _renderResult() {
    const r = this._state.result;
    if (!r) return this._renderStoredAudit();
    const t = this.t;
    const box = this._el("div");
    if (r.advice && (r.advice.errors || r.advice.warnings)) {
      const adv = this._el("div", { class: "msg warn", text: t.advice });
      for (const [key, label] of [["errors", t.adviceErrors], ["warnings", t.adviceWarnings]]) {
        if (r.advice[key]?.length) adv.append(this._el("pre", { text: `${label} :\n- ${r.advice[key].join("\n- ")}` }));
      }
      box.append(adv);
    }
    if (r.ok) {
      const key = { checked: "checked", saved: "saved", restored: "restored", deleted: "deletedOk", renamed: "renamedOk" }[r.action] || "saved";
      box.append(this._el("div", { class: "msg ok", text: this._fmt(t[key], { name: r.name, old: r.renamed_from }) }));
    } else {
      const text = r.error === "import" ? r.detail : r.rolled_back ? t.rolledBack : t.errors[r.error] || t.errors.unknown;
      const msg = this._el("div", { class: "msg err", text });
      if (r.detail && r.error !== "import") msg.append(this._el("pre", { text: r.detail }));
      box.append(msg);
    }
    if (r.ok && r.removed?.length) {
      const key = r.action === "checked" ? "removedCheck" : "removedDone";
      box.append(this._el("div", { class: "msg info", text: this._fmt(t[key], { list: r.removed.join(", ") }) }));
    }
    if (r.orphans?.length) {
      box.append(this._el("div", { class: "msg warn" },
        this._el("span", { text: `${this._fmt(t.orphans, { list: r.orphans.join(", ") })} ` }),
        this._el("a", { href: "/config/entities", text: t.orphansLink })));
    }
    if (r.ok && r.action !== "checked") {
      const imp = this._state.importing;
      if (r.reload?.length && imp && !imp.done && r.reload.includes("automation.reload")) {
        // Import (0.9.0) : pas de rechargement des automatisations tant que l'ancienne existe
        const waiting = Boolean(this._editorAutomation(imp.oldId));
        box.append(this._el("div", { class: waiting ? "msg warn" : "msg info" },
          this._el("span", { text: `${waiting ? this._fmt(t.importWaiting, { alias: imp.alias }) : t.reloadHint} ` }),
          this._el("button", { class: "flat", text: t.importCheck, onclick: () => this._checkImportAndReload(r.reload) })));
      } else if (r.reload?.length) {
        box.append(this._el("div", { class: "msg info" },
          this._el("span", { text: `${t.reloadHint} ${r.reload.join(", ")} ` }),
          this._el("button", { class: "flat", text: t.reload, onclick: () => this._reload(r.reload) })));
      }
      if (r.reloadedNow?.length) box.append(this._el("div", { class: "msg ok", text: this._fmt(t.reloaded, { list: r.reloadedNow.join(", ") }) }));
      if (r.restart?.length) box.append(this._el("div", { class: "msg info", text: this._fmt(t.restartHint, { list: r.restart.join(", ") }) }));
    }
    return box;
  }

  _matches() {
    const all = this._state.overview?.packages || [];
    const words = this._state.filter.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) return all;
    return all.filter((p) => {
      const hay = `${p.name} ${p.description || ""}`.toLowerCase();
      return words.every((w) => hay.includes(w));
    });
  }

  _renderList() {
    const t = this.t;
    const s = this._state;
    const all = s.overview?.packages || [];
    const box = this._el("div");
    if (!all.length) {
      if (s.overview) box.append(this._el("p", { class: "muted", text: t.none }));
      return box;
    }
    const search = this._el("input", { type: "search", class: "search", placeholder: t.search, "aria-label": t.search });
    search.value = s.filter;
    const counter = this._el("div", { class: "muted" });
    const holder = this._el("div");
    const fill = () => {
      const shown = this._matches();
      counter.textContent = this._fmt(t.count, { shown: shown.length, total: all.length });
      holder.replaceChildren();
      if (!shown.length) {
        holder.append(this._el("p", { class: "muted", text: t.noMatch }));
        return;
      }
      if (this._narrow) {
        const select = this._el("select", { "aria-label": t.choose });
        select.append(this._el("option", { value: "", text: t.choose }));
        for (const p of shown) {
          const mark = this._auditOf(p.name) ? (this._auditOf(p.name).errors?.length ? " ⛔" : " ⚠") : "";
          const option = this._el("option", { value: p.name, text: (p.description ? `${p.name} — ${p.description}` : p.name) + mark });
          if (p.name === s.current) option.selected = true;
          select.append(option);
        }
        select.addEventListener("change", () => select.value && this._open(select.value));
        holder.append(select);
        return;
      }
      const folders = new Map();
      for (const p of shown) {
        const folder = p.name.includes("/") ? p.name.slice(0, p.name.lastIndexOf("/")) : "";
        if (!folders.has(folder)) folders.set(folder, []);
        folders.get(folder).push(p);
      }
      const several = folders.size > 1 || !folders.has("");
      for (const [folder, items] of [...folders].sort(([a], [b]) => a.localeCompare(b))) {
        if (several) holder.append(this._el("div", { class: "folder", text: folder || t.rootFolder }));
        const list = this._el("ul");
        for (const p of items) {
          list.append(this._el("li", { class: p.name === s.current ? "active" : "", onclick: () => this._open(p.name) },
            this._el("div", { class: "n", text: p.name }, this._badge(p.name)),
            p.description ? this._el("div", { class: "d", text: p.description }) : null));
        }
        holder.append(list);
      }
    };
    search.addEventListener("input", () => {
      s.filter = search.value;
      fill();
    });
    box.append(search, counter, holder);
    fill();
    return box;
  }

  _gitChip() {
    const git = this._state.overview?.git;
    if (!git || git.mode === "off" || !this.t.git[git.status]) return null;
    const text = this._fmt(this.t.git[git.status], { n: git.pending || 0 });
    return this._el("span", { class: `git ${git.status}`, title: this.t.gitHint, text });
  }

  _render() {
    if (!this._root) return;
    const t = this.t;
    const s = this._state;
    const o = s.overview;
    // Un nouveau rendu ne doit pas ramener l'utilisateur en haut de la page
    const scrolls = [...this._root.querySelectorAll(".card")].map((card) => card.scrollTop);
    const pageScroll = this.scrollTop;
    queueMicrotask(() => {
      [...this._root.querySelectorAll(".card")].forEach((card, index) => {
        if (scrolls[index]) card.scrollTop = scrolls[index];
      });
      if (pageScroll) this.scrollTop = pageScroll;
    });
    this._root.replaceChildren();
    // Dans le Hub SDR, le titre et le rechargement après mise à jour sont gérés
    // par la coquille du hub : on garde seulement la version et l'état Git.
    this._root.append(this._el("div", { class: this._embedded ? "head-embedded" : "top" },
      this._embedded ? null : this._el("span", { text: t.title }),
      this._el("span", { class: "version", text: `v${PANEL_VERSION}` }),
      this._gitChip()));
    const wrap = this._el("div", { class: this._embedded ? "wrap embedded" : "wrap" });
    this._root.append(wrap);

    if (o && !o.enabled) {
      wrap.style.gridTemplateColumns = "1fr";
      wrap.append(this._el("div", { class: "card" },
        this._el("h2", { text: t.disabledTitle }),
        this._el("p", { text: t.disabledText }),
        this._el("pre", { text: PACKAGES_SNIPPET }),
        this._el("p", { class: "muted", text: t.disabledHow })));
      return;
    }

    // Liste
    const side = this._el("div", { class: "card side" },
      this._el("h2", { text: t.packages }),
      o ? this._el("div", { class: "muted", text: this._fmt(t.folder, { dir: o.directory }) }) : null,
      this._el("div", { class: "bar" },
        this._el("button", { text: t.newPackage, onclick: () => this._new() }),
        this._el("button", { class: "flat", text: t.importButton, onclick: () => this._chooseAutomation() })));
    // append(null) écrirait le texte « null » : on écarte les blocs absents
    side.append(...[this._renderAudit(), this._renderList()].filter(Boolean));
    if (o?.deleted?.length) {
      side.append(this._el("h2", { text: t.deleted }));
      const del = this._el("ul");
      for (const name of o.deleted) del.append(this._el("li", { onclick: () => this._history(name) }, this._el("div", { class: "n", text: name })));
      side.append(del);
    }
    wrap.append(side);

    // Éditeur
    const main = this._el("div", { class: "card" });
    main.append(this._el("p", { class: "muted", text: t.intro }));
    const importBox = this._renderImport();
    if (importBox) main.append(importBox);
    if (o?.mode === "include_dir_merge_named") main.append(this._el("div", { class: "msg info", text: t.mergeMode }));
    if (s.current !== null) {
      if (s.isNew) {
        const input = this._el("input", { type: "text", placeholder: t.namePlaceholder, "aria-label": t.name });
        input.value = s.newName;
        input.addEventListener("input", () => { s.newName = input.value; });
        main.append(this._el("div", { class: "muted", text: t.name }), input);
      } else {
        main.append(this._el("h2", { text: `${s.current}.yaml` }));
      }
      // Boutons et résultats dans une barre collante, au-dessus de l'éditeur :
      // toujours visibles, même dans un long package
      const busy = s.busy;
      const toolbar = this._el("div", { class: "toolbar" },
        this._el("div", { class: "bar" },
          this._el("button", { class: "flat", text: t.check, disabled: busy, onclick: () => this._run("check") }),
          this._el("button", { class: "flat", text: t.modernize, title: t.modernizeHint, disabled: busy || !s.text.trim(), onclick: () => this._modernize() }),
          this._el("button", { text: t.save, disabled: busy, onclick: () => this._run("save") }),
          s.isNew ? null : this._el("button", { class: "flat", text: t.history, disabled: busy, onclick: () => this._history(s.current) }),
          s.isNew ? null : this._el("button", { class: "flat", text: t.rename, disabled: busy, onclick: () => this._run("rename") }),
          s.isNew ? null : this._el("button", { class: "danger", text: t.del, disabled: busy, onclick: () => this._run("delete") })));
      const result = this._renderModernized() || this._renderResult();
      if (result) toolbar.append(this._el("div", { class: "results" }, result));
      main.append(toolbar, this._makeEditor());
    } else {
      const result = this._renderResult();
      if (result) main.append(result);
    }
    wrap.append(main);
  }
}

if (!customElements.get("package-keeper-panel")) {
  customElements.define("package-keeper-panel", PackageKeeperPanel);
}
