# CyDoc Studio

Start `CyDocStudio.exe` on Windows or `./CyDocStudio` on Linux. Keep the complete application folder together. Local editing opens without an account. Python, Node.js and CEF are included. Linux requires X11 or XWayland, OpenGL 3.3, GTK 3, GLFW and libcurl; Ubuntu 24.04 x64 is the validation target. The CEF bridge currently runs without the CEF process sandbox.

The `.exe` and `.run` setups install Studio with CyInstaller. The `.deb` installs through APT from a verified local package; no publisher APT repository is required. Installed projects and settings use `%LOCALAPPDATA%/CyDocStudio` or `$XDG_DATA_HOME/CyDocStudio` (default `~/.local/share/CyDocStudio`).

Complete `*-portable.zip` archives include their own `_cyinstall/` engine and store settings, projects, jobs and browser profiles in their own `UserData/`. Move the complete folder to move the copy and its data. The Updates tab uses that copy's engine. `*-portable-payload.zip` and the versioned raw payload ZIPs are updater inputs, rather than autonomous user distributions.

Updates use the configured GitHub repository, HTTPS and SHA-256. This distribution has no cryptographic update signature or Windows Authenticode signature. Studio 0.2.0 Ed25519 installations require an explicit uninstall/reinstall retaining configuration and user data: [migration guide](https://github.com/MrMybal/CyDoc/blob/main/.cyinstaller/MIGRATION.md).

Editor, Documentation, Assistant, Updates, Options and Local MCP / SDK are full-window tabs. The SDK/MCP command is `runtime/desktop/CyDocStudioRuntime[.exe] --tool --data-dir YOUR_PRIVATE_JOB_DIRECTORY mcp`. Give independent clients different private job directories. Exported manuals open through `Documentation.html` without Studio or a server. Component licenses are in `LICENCES/`.

## Français

Lancez `CyDocStudio.exe` sous Windows ou `./CyDocStudio` sous Linux en conservant tous les fichiers adjacents. L'édition locale ne demande aucun compte. Python, Node.js et CEF sont inclus. Linux nécessite X11 ou XWayland, OpenGL 3.3, GTK 3, GLFW et libcurl ; Ubuntu 24.04 x64 est la cible de validation. Le pont CEF fonctionne actuellement sans le bac à sable des processus CEF.

Les installeurs `.exe` et `.run` utilisent CyInstaller. APT installe le `.deb` local vérifié, sans dépôt APT éditeur. Les données installées restent dans `%LOCALAPPDATA%/CyDocStudio` ou `$XDG_DATA_HOME/CyDocStudio` (par défaut `~/.local/share/CyDocStudio`).

Les archives `*-portable.zip` complètes possèdent leur moteur `_cyinstall/` et conservent les préférences, projets, tâches et profils du navigateur dans leur propre `UserData/`. Déplacez tout le dossier pour déplacer la copie et ses données. L'onglet Mises à jour utilise le moteur de cette copie. Les archives `*-portable-payload.zip` et les payloads bruts servent à l'updater.

La vérification utilise le dépôt GitHub configuré, HTTPS et SHA-256, sans signature cryptographique des mises à jour ni signature Authenticode. Pour remplacer une installation 0.2.0 ayant adopté Ed25519, suivez la [réinstallation conservant les données](https://github.com/MrMybal/CyDoc/blob/main/.cyinstaller/MIGRATION.md).

Les onglets Éditeur, Documentation, Assistant, Mises à jour, Options et MCP / SDK local partagent le même espace de travail. Les manuels exportés s'ouvrent avec `Documentation.html`, sans Studio ni serveur. Les licences des composants figurent dans `LICENCES/`.


## Installation folder

Windows setup proposes `%LOCALAPPDATA%/Programs/CyDoc Studio`; the Linux `.run` proposes `~/.local/opt/CyDoc Studio`. Choose another empty folder in the installer if preferred, with the required write permissions. The `.deb` uses its fixed APT-managed program location; choose `.run` for a custom location. Shortcuts and uninstallation use the product name **CyDoc Studio**.

Earlier packages proposed `CyDocStudio-CyInstaller`. Correcting the default does not move those installations. You can keep their current folder and continue updating normally. To change it, close Studio, back up its per-user data and external projects, uninstall while retaining configuration/data/user files, then install the corrected setup into the empty folder you chose. Reopen and check the same projects/settings. Do not rename the installed folder or alter its receipt. If the proposed destination already contains another installation or files, back them up and use its supported uninstaller first.

Le setup Windows propose `%LOCALAPPDATA%/Programs/CyDoc Studio` ; le `.run` Linux propose `~/.local/opt/CyDoc Studio`. Vous pouvez choisir un autre dossier vide dans l’installeur, avec les droits d’écriture nécessaires. Le `.deb` utilise son emplacement de programme fixe géré par APT ; choisissez le `.run` pour un emplacement personnalisé. Les raccourcis et la désinstallation utilisent le nom **CyDoc Studio**.

Les premiers paquets proposaient `CyDocStudio-CyInstaller`. Corriger la valeur par défaut ne déplace pas ces installations. Vous pouvez conserver leur dossier et continuer les mises à jour normalement. Pour en changer, fermez Studio, sauvegardez les données personnelles et les projets externes, désinstallez en conservant configuration/données/fichiers utilisateur, puis installez le setup corrigé dans le dossier vide choisi. Rouvrez et vérifiez les mêmes projets et paramètres. Ne renommez pas le dossier installé et ne modifiez pas son reçu. Si la destination proposée contient une autre installation ou des fichiers, sauvegardez-les et utilisez d’abord sa procédure de désinstallation prise en charge.
