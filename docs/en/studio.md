---
id: studio
title: CyDoc Studio
description: Write, organize and publish documentation with the visual and Markdown editor.
section: Getting started
order: 3
revision: 10
---
CyDoc Studio is the optional editor for CyDoc manuals. Work locally without an account, or join a hosted workspace to write with your team. Your published documentation remains independent of Studio.

## Start locally {#start}

[See available Studio downloads](https://github.com/MrMybal/CyDoc/releases). Studio 0.2.1 provides native packages for Windows x64 and Linux x64: a Windows `.exe` setup and a Linux `.run` setup (make the latter executable before starting it). Linux requires an X11 display and OpenGL 3.3; Ubuntu 24.04 x64 is the validation target. The installer lists required runtime libraries before installation.

Start **CyDocStudio.exe** on Windows or **CyDocStudio** on Linux. The application opens directly without registration or sign-in. Choose a setup or extract the complete `*-portable.zip`; the autonomous portable includes CyInstaller. Keep its adjacent folders, including `_cyinstall/` and `UserData/`, together.

The **Editor**, **Documentation**, **Assistant**, **Updates**, **Options** and **Local MCP / SDK** tabs occupy the application window. Documentation opens the bundled manual in its own view. Returning to Editor retains your working page and scroll position.

The browser editor also supports account-free local work when its service is started with `--local`. Local editing is limited to the current machine. Reading an exported manual needs no editing service.

## Use the assistant {#assistant}

In **Assistant**, choose an installed provider or a service you have configured, select a model, then connect. API connections use the name of an environment variable containing your key. Studio does not install models or sign in to a provider automatically.

Ask for help organizing or editing your documentation, then review the resulting changes. Stopping a response cancels further generation; it does not undo edits already saved. Use a separate conversation name to start another discussion.

## Install updates {#updates}

In **Updates**, check for a newer version and open CyInstaller to review it. Opening this window leaves Studio running. Accepting an update requests normal closure after pending work is saved. Projects remain in their separate data directory; CyInstaller also provides verification, recovery and rollback controls.

## Choose a project {#projects}

Choose **Open the CyDoc example** on the Projects screen for a complete editable manual with English/French pages, code samples, diagrams, images, GIFs, videos, meshes and galleries. Each copy is independent, so you can experiment freely.

Use **New project** to start your own manual. Folder projects work without Git. In the desktop application, Options lets you allow and open an existing application folder. Documentation inputs stay in `.CyDocBuild/`; published files go into `Documentation/`.

## Write and organize pages {#write}

Select a page in the tree, then choose **Visual** or **Markdown**. Both views edit the same content. The toolbar provides headings, lists, emphasis, links, code and tables. Autosave records your changes; page history lets you restore earlier working revisions.

Page properties contain its title, description, section, parent and order. Use parent pages to create a clear hierarchy. Keep page IDs and explicit heading anchors stable: application help links and links from other pages depend on them.

If a file changes outside Studio, resolve the conflict before saving. Download your local draft if you need to keep it, then use **Reload external file** to load the external version. Studio does not silently overwrite conflicting edits.

## Add media and rich content {#media}

Import local files through the media library, then use their `assets/` paths in your content. Enable only the modules needed by your project in Project settings: image, video, GIF, mesh, gallery and graph. Galleries also need the readers used by their items.

The visual editor shows rich media as cards with a local preview and editable JSON configuration. For a new diagram, use **Insert a block → diagram** and choose **Flow**, **Decision** or **Sequence**. Edit its title, explanation, elements and connections in the form; the preview updates immediately. Use **Arrange automatically** for flow and decision layouts, or **Advanced JSON** for custom properties and other diagram types.

For a tutorial or a series of troubleshooting checks, choose **Insert a block → steps**. Give each step a title and an action. Open **Result and troubleshooting** to add the expected result and optional help if the action fails. Move steps up or down to adjust their order. Use **Preview** after insertion to check the reader's presentation. See the [step-by-step example](doc:rich-content#steps).

Markdown exposes the full CyDoc syntax for [media](doc:media), [diagrams](doc:diagrams), [node graphs](doc:blueprints), annotations and comparisons. Existing blocks retain their editable JSON. Page preview uses the actual reader and your selected modules.

## Complete both languages {#translations}

Write the English original and the complete French translation, keeping the same page ID and explicit anchors. New pages start as drafts in both languages. Translate the title, description, body, captions and annotation text.

After reviewing the French page, mark its translation reviewed in page properties. Changing the English title, description or body makes that translation outdated. You can keep editing and previewing drafts, but publication requires both languages to be complete and current.

## Preview and publish {#publish}

Use **Preview** to inspect the current page in the reader. **Publish** builds the manual and checks its translations, links, anchors and media before updating the public folder. Publication does not automatically commit or push Git.

Open `Documentation/Documentation.html` to read the result. Distribute it with the complete `DocData/` directory and the separate `DocAI.md` sidecar. You can also download the generated manual as a ZIP. The reader works directly from local files and can be hosted on a static web server.

Keep documentation focused on using your application. Working history, internal checks and editor/service configuration do not belong in the human manual. Assistant guidance belongs in `DocAI.md`.

## Work with a team {#collaborate}

On an online installation, sign in with your account. A project owner can invite editors and viewers: editors write content, viewers read it, and owners manage project settings and publication.

Connected editors share live changes and presence through Yjs. Visual and Markdown views use the same document; undo tracks your own editing transactions. Online editing requires a running hosted Studio service with persistent storage, HTTPS and WebSocket support. This release supports a single server.

## Use Git when needed {#git}

Git is optional. Its panel offers status, diffs, documentation commits, history, branches and remote actions. Remote access currently supports HTTPS on GitHub, GitLab and Bitbucket; enter credentials in the dedicated panel.

Commits include documentation paths only. Close other editing sessions before switching branches or pulling. Pull accepts fast-forward updates; there is no force-push or destructive-reset control. You can continue using ordinary folder projects without a repository.

## Adjust appearance {#appearance}

Choose **Light**, **Dark**, **Midnight**, **Nord**, **Paper** or **High contrast**. Studio uses the same six palettes as the library. In Windows, Options synchronizes the native interface, editor and bundled manual; Dark is the default. You can also change the interface language and text size.

The Windows Local MCP / SDK tab displays the running local endpoint and integration configuration. Detailed automation instructions are kept in the separate assistant guides, outside this manual.

## Ask the integrated assistant {#assistant}

Studio includes an **Assistant** tab powered by CyMCPSDK.

1. Open Assistant, then **Connection settings**. Choose a detected provider, or enter its executable or service URL. Detection alone does not confirm that its account is signed in.
2. Choose a model from the provider's catalogue. Native CLI defaults and installed local services can also use an empty model field. For an API key, enter the name of its environment variable in the connection settings.
3. Select **Connect**, then describe the documentation task. Supported providers can read projects, edit pages, import media and publish through Studio's normal operations. Review the reported results and preview the changed page.

Responses appear progressively. Use **Stop** to interrupt a response and subsequent tool calls. Completed saves remain saved. Errors and connection diagnostics stay visible, so you can correct the configuration without assuming an edit succeeded.

Give a conversation a name to keep its private history, and leave **Restore saved conversation** checked to resume it. Use another name for a fresh conversation. Optional local providers use an existing Ollama, LM Studio or llama.cpp service; no model download is required merely to open Studio.

## Install and update Studio {#updates}

### Choose the installation folder {#installation-folder}

Windows setup proposes `%LOCALAPPDATA%/Programs/CyDoc Studio`; the Linux `.run` proposes `~/.local/opt/CyDoc Studio`. Choose another empty folder in the installer if preferred, with the required write permissions. The `.deb` uses its fixed APT-managed program location; choose `.run` for a custom location. Shortcuts and uninstallation use the product name **CyDoc Studio**.

Earlier packages proposed `CyDocStudio-CyInstaller`. Correcting the default does not move those installations. You can keep their current folder and continue updating normally. To change it, close Studio, back up its per-user data and external projects, uninstall while retaining configuration/data/user files, then install the corrected setup into the empty folder you chose. Reopen and check the same projects/settings. Do not rename the installed folder or alter its receipt. If the proposed destination already contains another installation or files, back them up and use its supported uninstaller first.

### Update the installed copy

Studio 0.2.1 includes CyInstaller setup and an **Updates** tab. Close Studio before running the offline setup into an empty installation folder. Existing installed projects, job outputs and browser drafts retain their data locations. Installed and autonomous portable copies use distinct data folders; switching between them requires an explicit copy of your private data. Preferences from older installations are copied into the existing data folder's `config/` subdirectory; their old copies remain available.

In an installed copy, open Updates and select **Check for updates** for a fresh check. **Open CyInstaller** displays the available release and its notes. Choosing **Later** keeps Studio open. After you accept an update, Studio waits for pending work to be saved, then lets the installer close and replace the program. If saving fails, reconnect the editor and retry; the update must not discard a draft.

The installer manages verification, relaunch and the previous version. After a successful update, Studio displays the version it came from. If repeated launches cannot complete initialization, the installer can offer recovery to the previous version. An offline or failed check is shown explicitly rather than reported as up to date.

The complete 0.2.1 portable archive includes its own updater and stores private data in its local `UserData/` folder. Keep that whole folder when moving a copy: workspace-created projects follow it, while attached external application folders retain their locations. Development and raw build copies need setup or a complete portable archive before managed updates are available. Online checks require accessible release files on GitHub and verify their SHA-256 over HTTPS, without a cryptographic update signature. A normal uninstall retains preferences and work; read the installer’s additional deletion choices before removing user files.

### Migrating from Studio 0.2.0

Studio 0.2.0 adopted Ed25519. Its updater correctly refuses the switch to GitHub-only verification. Close Studio, back up its existing data folder, uninstall the old managed copy while keeping configuration/data/user files, then install 0.2.1 in an empty destination. Keep the same per-user data folder. This is an explicit reinstall, not an ordinary automatic update. Never edit the old trust receipt to bypass the refusal.

For an old raw portable copy, settings and projects remain in the usual per-user data folder. To adopt an autonomous portable copy, close both copies and explicitly copy those private data into the new portable `UserData/` folder; keep the original backup. The application does not silently move shared data.

Linux `.deb` users install the verified local package with APT; later updates use the GitHub `.deb` through the local CyInstaller engine. No publisher APT repository is configured. GitHub-only verification uses HTTPS and SHA-256, without a cryptographic update signature.
