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


### Correcting an existing installation folder

Windows setup proposes `%LOCALAPPDATA%/Programs/CyDoc Studio`; the Linux `.run` proposes `~/.local/opt/CyDoc Studio`. Choose another empty folder in the installer if preferred, with the required write permissions. The `.deb` uses its fixed APT-managed program location; choose `.run` for a custom location. Shortcuts and uninstallation use the product name **CyDoc Studio**.

Earlier packages proposed `CyDocStudio-CyInstaller`. Correcting the default does not move those installations. You can keep their current folder and continue updating normally. To change it, close Studio, back up its per-user data and external projects, uninstall while retaining configuration/data/user files, then install the corrected setup into the empty folder you chose. Reopen and check the same projects/settings. Do not rename the installed folder or alter its receipt. If the proposed destination already contains another installation or files, back them up and use its supported uninstaller first.

## Français

L’identifiant permanent reste `mrmybal.cydocstudio`. Les chemins installés de configuration, tâches, projets et profil du navigateur sont conservés. Studio 0.2.1 utilise explicitement `signing.mode: github` : dépôt GitHub public configuré, HTTPS et SHA-256, sans clé de signature ni signature cryptographique des mises à jour.

Une installation Studio 0.2.0 a adopté Ed25519. Son updater doit refuser les métadonnées en mode GitHub. La migration exige une réinstallation explicite avec conservation des données ; aucun reçu n’est modifié pour contourner ce refus et aucune clé n’est créée ou utilisée pour signer la nouvelle release.

1. Fermez Studio normalement et sauvegardez `%LOCALAPPDATA%/CyDocStudio` sous Windows ou `$XDG_DATA_HOME/CyDocStudio` / `~/.local/share/CyDocStudio` sous Linux. Sauvegardez séparément les projets externes.
2. Désinstallez l’ancienne copie gérée en conservant configuration, données et fichiers utilisateur. Ne choisissez pas la suppression des projets ou profils du navigateur. Conservez les anciens documents publics de confiance pour l’historique.
3. Installez 0.2.1 avec son setup hors ligne dans une destination applicative vide. Le nouvel enregistrement adopte explicitement le mode GitHub. Ouvrez le même dossier de données par utilisateur et vérifiez vos projets.

Le `.deb` est une installation machine distincte ; les données utilisateur suivent les chemins XDG habituels. APT installe le fichier `.deb` local vérifié ; aucun dépôt APT éditeur n’est ajouté. Ne convertissez pas silencieusement une installation `.run` en paquet `.deb`.

Les anciens ZIP portables bruts utilisaient le dossier de données global par utilisateur. Le nouveau `*-portable.zip` conserve ses données dans son propre `UserData/`. Fermez les deux copies avant une copie explicite des anciennes données vers ce dossier et gardez la sauvegarde. Déplacez ensuite tout le dossier portable. Le fichier `*-portable-payload.zip` est réservé à l’updater.

### Corriger le dossier d’une installation existante

Le setup Windows propose `%LOCALAPPDATA%/Programs/CyDoc Studio` ; le `.run` Linux propose `~/.local/opt/CyDoc Studio`. Vous pouvez choisir un autre dossier vide dans l’installeur, avec les droits d’écriture nécessaires. Le `.deb` utilise son emplacement de programme fixe géré par APT ; choisissez le `.run` pour un emplacement personnalisé. Les raccourcis et la désinstallation utilisent le nom **CyDoc Studio**.

Les premiers paquets proposaient `CyDocStudio-CyInstaller`. Corriger la valeur par défaut ne déplace pas ces installations. Vous pouvez conserver leur dossier et continuer les mises à jour normalement. Pour en changer, fermez Studio, sauvegardez les données personnelles et les projets externes, désinstallez en conservant configuration/données/fichiers utilisateur, puis installez le setup corrigé dans le dossier vide choisi. Rouvrez et vérifiez les mêmes projets et paramètres. Ne renommez pas le dossier installé et ne modifiez pas son reçu. Si la destination proposée contient une autre installation ou des fichiers, sauvegardez-les et utilisez d’abord sa procédure de désinstallation prise en charge.
