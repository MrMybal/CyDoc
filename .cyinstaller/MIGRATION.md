# Studio 0.2.0 to 0.2.1 verification migration

## English

Studio's permanent application ID remains `mrmybal.cydocstudio`. The installed configuration, jobs, workspace and browser-profile paths remain unchanged. Studio 0.2.1 explicitly uses `signing.mode: github`: its release is verified through the configured public GitHub repository, HTTPS and SHA-256, with no update-signing key or cryptographic signature.

Installed Studio 0.2.0 adopted Ed25519. Its trusted updater must reject GitHub-mode metadata. There is no ordinary-update trust downgrade, no fabricated receipt, no key rotation and no unsigned bridge pretending to be a signed update. The new release scripts never read the old private key or pass `--key`.

To migrate an existing managed copy:

1. Close Studio normally and keep a backup of `%LOCALAPPDATA%/CyDocStudio` on Windows or `$XDG_DATA_HOME/CyDocStudio` / `~/.local/share/CyDocStudio` on Linux. Keep external application projects separately backed up.
2. Uninstall the old managed copy, retaining configuration, data and user files. Do not choose removal of workspace/browser user files. Preserve old public trust documents for audit/history.
3. Install 0.2.1 using its offline setup in an empty application destination. The fresh registration explicitly adopts GitHub mode. Open the same per-user data folder and check the existing projects.

The new `.deb` is a distinct machine package installation; it retains normal per-user XDG data. Use APT with the verified local `.deb`; no publisher APT repository is configured. Do not silently convert a `.run` installation into a `.deb` package.

Old raw portable ZIPs used the same per-user data folder as installed copies. The new `*-portable.zip` is autonomous: its local `UserData/` contains settings, jobs, workspace, logs and browser profile. Close both copies and explicitly copy existing private data into the new `UserData/` if desired; keep the original backup. Moving a whole new portable folder does not move or alter an installation or another portable copy. `*-portable-payload.zip` is an updater asset, not the user download.

## Français

L’identifiant permanent reste `mrmybal.cydocstudio`. Les chemins installés de configuration, tâches, projets et profil du navigateur sont conservés. Studio 0.2.1 utilise explicitement `signing.mode: github` : dépôt GitHub public configuré, HTTPS et SHA-256, sans clé de signature ni signature cryptographique des mises à jour.

Une installation Studio 0.2.0 a adopté Ed25519. Son updater doit refuser les métadonnées en mode GitHub. La migration exige une réinstallation explicite avec conservation des données ; aucun reçu n’est modifié pour contourner ce refus et aucune clé n’est créée ou utilisée pour signer la nouvelle release.

1. Fermez Studio normalement et sauvegardez `%LOCALAPPDATA%/CyDocStudio` sous Windows ou `$XDG_DATA_HOME/CyDocStudio` / `~/.local/share/CyDocStudio` sous Linux. Sauvegardez séparément les projets externes.
2. Désinstallez l’ancienne copie gérée en conservant configuration, données et fichiers utilisateur. Ne choisissez pas la suppression des projets ou profils du navigateur. Conservez les anciens documents publics de confiance pour l’historique.
3. Installez 0.2.1 avec son setup hors ligne dans une destination applicative vide. Le nouvel enregistrement adopte explicitement le mode GitHub. Ouvrez le même dossier de données par utilisateur et vérifiez vos projets.

Le `.deb` est une installation machine distincte ; les données utilisateur suivent les chemins XDG habituels. APT installe le fichier `.deb` local vérifié ; aucun dépôt APT éditeur n’est ajouté. Ne convertissez pas silencieusement une installation `.run` en paquet `.deb`.

Les anciens ZIP portables bruts utilisaient le dossier de données global par utilisateur. Le nouveau `*-portable.zip` conserve ses données dans son propre `UserData/`. Fermez les deux copies avant une copie explicite des anciennes données vers ce dossier et gardez la sauvegarde. Déplacez ensuite tout le dossier portable. Le fichier `*-portable-payload.zip` est réservé à l’updater.
