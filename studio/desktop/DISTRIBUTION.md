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
