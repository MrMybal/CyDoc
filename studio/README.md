# CyDoc Studio

An optional authoring application for CyDoc: a browser editor, native Windows/Linux CyUI/CEF shells, local JavaScript/Python SDK access and native CyMCPSDK automation. The static reader remains independent: installing Studio does not add editor dependencies to exported manuals.

Studio supports English and French interfaces, visual and Markdown editing, shared Yjs documents, live presence, automatic saving, page properties and hierarchy, private working history, local media, reader previews and publication. Projects work in ordinary folders without Git. Git can be enabled separately, with documentation commits, diffs, branches, history and HTTPS remotes.

## Windows and Linux downloads

**Studio 0.2.1** includes native Windows x64 and Linux X11 shells, CyInstaller setup, managed Updates and graceful save-before-close. The [installer contract](../.cyinstaller/README.md) documents GitHub verification, packaging and isolated end-to-end tests. Updates use HTTPS and SHA-256; this distribution has no cryptographic update signature or Authenticode signature.

[Download CyDoc Studio 0.2.1](https://github.com/MrMybal/CyDoc/releases/tag/v0.2.1). Choose the Windows `.exe` setup, Linux `.run` setup or Ubuntu 24.04 x64 `.deb`. For an autonomous copy, extract the complete `*-portable.zip` and start `CyDocStudio.exe` (Windows) or `./CyDocStudio` (Linux). Keep every adjacent directory, including `_cyinstall/` and `UserData/`. Node.js, Python and CEF are bundled; no separate runtime installation or local account setup is needed. Linux still requires the native libraries listed below.

The release includes `SHA256SUMS.txt`. Compare the downloaded file's hash with `Get-FileHash FILE -Algorithm SHA256` (Windows) or `sha256sum FILE` (Linux) before execution. Installed data remains in `%LOCALAPPDATA%/CyDocStudio` or `$XDG_DATA_HOME/CyDocStudio` (default `~/.local/share/CyDocStudio`); portable data stays in that copy's `UserData/`. The current Python CyUI CEF bridge runs without the CEF process sandbox. See [the retained-data migration](../.cyinstaller/MIGRATION.md) before replacing an Ed25519 installation from 0.2.0.

## Work locally without an account

The Windows application opens directly in account-free local mode. There is no registration, password, sign-in screen or SDK token to create. Existing projects in its private workspace remain available; earlier accounts and their credentials are preserved without being used in local mode. Preferences replaces the account panel, and team invitations are hidden.

To use the browser editor the same way, append `--local` when starting it:

```sh
npm start --prefix studio -- --local --data ./data --port 4310
```

Local mode is restricted to the current machine's loopback interface, rejects a public origin and cannot bind to a LAN/public address. SDK/MCP clients supply only `CYDOC_STUDIO_ORIGIN`; omit `CYDOC_STUDIO_TOKEN`. Other processes and users on the same machine can access this workspace while the local service is running. Project files and optional Git access work as usual. Local projects do not create hidden accounts or sessions.

Use a separate service data directory for an online installation. Local-only projects have no hosted members; explicitly attach their application folders to an authenticated project when migrating online. Starting the service without `--local` always requires authentication, even when it previously ran in local mode.

## Try the bundled CyDoc example

On the Projects screen, choose **Open the CyDoc example**. Studio copies the maintained CyDoc manual into a new private project: English/French pages, editable API references, code samples, diagrams, image/GIF/video/mesh examples and galleries. It works without Git and does not change the library's authored files or another example copy. Imported API pages are editable snapshots in this sample; it does not include raw implementation listings. The sample uses one edition; multi-version builds remain a separate CLI feature.

The desktop has full-window **Editor**, **Documentation**, **Options** and **Local MCP / SDK** tabs. Documentation has its own retained browser view and opens the bundled CyDoc manual directly; returning to Editor keeps your document and scroll position. Options manages appearance and application folders; Local MCP / SDK shows the configuration for the actual running endpoint. The browser toolbar also provides the manual.

## Run the web editor with accounts

Use Node.js 22 or later. From the CyDoc checkout:

```sh
npm ci
npm run build
npm ci --prefix studio
npm run build --prefix studio
npm start --prefix studio -- --data ./data --port 4310
```

Open `http://127.0.0.1:4310`. Create the first administrator using the one-time setup code printed in the server terminal. Choose your own email and a password of at least 12 characters. Registration then requires a project invitation; Studio does not send email. Project owners copy invitation links and share them with the intended recipient.

An owner can invite editors and viewers. Editors change the manual; viewers cannot write through either HTTP or collaboration sockets. Owners manage settings, publication, members and Git. Local application folders may be attached only by the administrator, after the operator explicitly allows their paths:

```sh
npm start --prefix studio -- --data ./data --allow-root /path/to/your/application
```

Create a new folder project, attach an allowed application folder, or clone a repository. Studio opens an existing `.CyDocBuild/cydoc.config.json` or initializes that layout when no authoring workspace exists. A partial workspace is preserved for explicit migration. Private HTTPS clones can supply a project-specific username/token. Folder projects do not require Git or a remote account.

```text
Application/
  .CyDocBuild/
    cydoc.config.json
    manual/en/
    manual/fr/
    assets/
    internal/                 # Private working revisions and temporary builds
  Documentation/
    Documentation.html
    DocAI.md
    DocData/
```

Both language versions are created together with the same stable ID. New pages are empty drafts. Write the English original and the complete French translation, then explicitly mark French reviewed in page properties. English body/title/description changes make the translation stale. Parent/order changes apply to both language versions. Publication uses CyDoc's normal mandatory coverage, anchor, link and media checks; an incomplete draft can be edited and previewed but cannot be published.

The visual editor retains explicit heading anchors and CyDoc fences. Media blocks display a card with their local preview and editable JSON configuration. Markdown mode exposes the original syntax for advanced content, including diagrams, Blueprints, tabs, annotations and comparisons. The preview uses the actual reader with the project's selected modules. CLI-generated source/API pages remain generated references; Studio does not edit application implementation files.

An external file change blocks conflicting autosaves. Download the local draft before using **Reload external file** to discard the editing room and read the changed file. Earlier-generation local drafts are retained without automatic merging. Working revisions can be restored from page history. Browser drafts are scoped to account/project/page; use a trusted browser profile for private manuals.

**Publish** builds into a private staging directory before updating the public folder. It does not push Git. The generated reader can be opened directly through `file://`, hosted statically, or downloaded as `Documentation.zip`. Web ZIP downloads are limited to 256 MiB and individual media imports to 64 MiB. Preserve the complete public folder when distributing it.

## Host online with accounts and simultaneous editing

The editing service requires persistent server storage and WebSocket support. Unlike reading an exported manual, editing is not a static-host-only application. Run one Studio process per data directory; the directory lock prevents two writers. This version is a single-server deployment, not a multi-node collaboration cluster.

Keep `data/` private and outside the served document root. Back it up with its Git credential key; that directory contains accounts, sessions, collaboration state, project permissions and project files. The service stores password hashes and hashes of session/SDK tokens. Git credentials are encrypted separately from repositories. Protect server storage with the operating system's user permissions and encrypted disks as appropriate.

Terminate HTTPS at your reverse proxy and supply the exact external origin:

```sh
node studio/server/cli.mjs --data /srv/private/cydoc-studio --host 127.0.0.1 --port 4310 --origin https://docs-editor.example.com
```

See [deploy/nginx.conf](deploy/nginx.conf) for HTTP/WebSocket proxy settings. Serve Studio at the origin root. Configure TLS, backups and process supervision on the host. No hosted service, email delivery, identity provider or domain is provisioned by this repository.

Collaboration synchronizes canonical Markdown through Yjs; source and visual views use the same room. Undo tracks local editing transactions. Saving and automation use the same workspace and revision checks. Branch switching and pulling require other editors to close that project; pull accepts only fast-forward changes. There is no force push or destructive reset UI.

Git uses a project-specific credential, rather than the server operator's global Git credential manager. Configure it in the Git panel. It is not returned by the API or written to a manual, job argument or Git configuration. Supported remote hosts are currently `github.com`, `gitlab.com` and `bitbucket.org`; HTTPS only. SSH remotes and arbitrary custom Git hosts are not enabled. Keep credentials out of source URLs and MCP parameters.

## Local SDK and MCP

For an account-based service, create a 30-day SDK token in **Account**; it inherits that account's project permissions. Revoke SDK tokens from the same panel. Store the token only in private environment/configuration.

JavaScript:

```javascript
import { StudioClient } from './studio/sdk/client.mjs';

const studio = new StudioClient(process.env.CYDOC_STUDIO_ORIGIN, process.env.CYDOC_STUDIO_TOKEN);
const project = await studio.createProject({ name: 'Example App', git: false });
const page = await studio.page(project.id, 'en', 'overview');
await studio.updatePage(project.id, 'en', page.id, page.body + '\nAdditional instructions.\n', page.revisionToken);
```

The direct HTTP Python SDK is [desktop/app/sdk.py](desktop/app/sdk.py). Native automation uses **CyMCPSDK 0.7.5**, revision `35d2d4f`, compiled from source. One C++ Registry serves the integrated assistant, MCP, native SDK calls and CLI. Its 22 business operations use the same Studio service as the editor. Schema validation, revision checks and account permissions remain active.

```sh
python studio/desktop/app/tool.py --data-dir /private/cydoc-jobs list
python studio/desktop/app/tool.py --data-dir /private/cydoc-jobs describe update_page
python studio/desktop/app/tool.py --data-dir /private/cydoc-jobs call list_projects --json '{}'
python studio/desktop/app/tool.py --data-dir /private/cydoc-jobs mcp
```

Set `CYDOC_STUDIO_ORIGIN` and, for an account-based service, `CYDOC_STUDIO_TOKEN`. The editing service must already be running; these commands do not start it. CLI calls need no MCP server or graphical window. The packaged entry point is `runtime/desktop/CyDocStudioRuntime.exe --tool`. Give independent processes separate job directories. The native host is required; build it first or set `CYDOC_CYMCP_HOST` to the compiled executable.

Direct operation names such as `create_project`, `get_page` and `update_page` return final results. The compatible `op_*` names accept `{"parameters": {...}}` and return a job ID; poll `cy_get_job` until Completed/Failed/Cancelled. Existing SQLite jobs and their output paths are retained. Inputs are staged privately and removed after execution; original media and saved project assets are preserved. Writes that have started cannot be rolled back by Stop.

The Windows **Assistant** tab hosts the SDK's native ChatUI in a child window with a separate ImGui context. Select a detected provider or enter its executable/service URL, then choose a real catalogued model or a native CLI default. API keys come from the environment variable named in the connection settings. Streaming, Stop, diagnostics and private named conversation histories use the SDK controller. No model weights or CUDA runtime are bundled. Existing local services such as Ollama, LM Studio and llama.cpp remain optional.

The **Local MCP / SDK** tab shows the live loopback HTTP endpoint and copyable configuration. New profiles use **Free**, without a token or an additional Registry write restriction. The saved profiles `local-controlled`, `token-only` and `protected` remain supported. Controlled profiles allow read operations; token profiles require `CYDOC_MCP_TOKEN`. Online Studio account permissions still apply behind the local bridge. Public discovery lives at `/.well-known/cymcp`; `/v1` retains separate private host authentication.

[Agent integration and configuration](../ai/STUDIO.md) documents all operations, cancellation, profiles and optional connections to other applications. Settings and credentials are never added to the exported human manual. [Studio 0.2.1 downloads](https://github.com/MrMybal/CyDoc/releases/tag/v0.2.1) include the Assistant and CyMCPSDK integration on Windows x64 and Linux X11 x64.

## Build Windows

The native shell uses [CyUI](https://github.com/MrMybal/CyUI) Core and its optional WebCEF adapter; the browser is CEF, rendered inside the ImGui window. Supply matching, already built CyUI CEF bridge/helper and Chromium runtime files. See CyUI's `docs/WEB.md` for building and packaging them. Do not substitute an arbitrary mismatched `libcef.dll`.

Compile CyUI adapter sources with relative source paths for distribution, so native diagnostics do not embed a developer's checkout path. `-CefBridgeRoot` can supply separately rebuilt `cyui_webcef_bridge.dll` and `cyui_webcef_helper.exe` from the same CyUI/CEF version, while `-CefRoot` supplies the remaining runtime. Packaging excludes dependency development logs, type stubs, caches and local pip provenance while retaining component notices.

With Python 3.11+, Node.js 22+, CMake 3.24+, libcurl and MSVC C++ build tools:

```powershell
./studio/desktop/build.ps1 -CyMCPSDKRoot /path/to/CyMCPSDK -CyUIRoot /path/to/CyUI -CefRoot /path/to/CyUI/build/cef -NodeLicense /path/to/node/LICENSE
```

Supply the complete license for the Node.js version being embedded. CEF notices are read from its SDK path in `CMakeCache.txt`, or an explicit `-CefSdkRoot`. The output is `artifacts/CyDocStudio-Windows/CyDocStudio.exe`, with application files under `app/`, engine/interpreter files under `runtime/` and component notices in `LICENCES/`. The build refuses to overwrite a nonempty output directory. User state defaults to `%LOCALAPPDATA%/CyDocStudio`; `--data` overrides it. A source launch uses:

```sh
python studio/desktop/app/main.py --cef /path/to/CyUI/build/cef
```

The default is the library’s Dark theme. Use **Options** to persist language, one of the six library themes (Light, Dark, Midnight, Nord, Paper and High contrast), text scale and an allowlist of application folders. Choosing a local folder opens the project form; the administrator confirms the import or initialization. Saved UI configurations contain versioned appearance values, not passwords or tokens. `--origin https://your-studio.example.com` connects the same shell to an online service.

The local desktop service prefers port 4310. If another service already uses it, Studio selects an available port and remembers it; its MCP panel shows the actual endpoint. The current Python CEF bridge runs **without the CEF process sandbox on Windows**, as documented by CyUI. Its exact-origin navigation policy remains active. Production deployments that require a sandboxed native browser must supply CyUI's documented sandbox-capable native bootstrap; this build does not claim sandboxing. Windows CEF IME/accessibility, codecs and WebGL behavior need target-specific validation beyond launching the editor. A Linux X11 x64 package is available; no macOS desktop package is supplied.

## Build Linux x64

Build natively on Linux; Ubuntu 24.04 x64 is the validation target. The shell needs X11 (or XWayland), OpenGL 3.3, GTK 3, GLFW 3 and libcurl. Pure Wayland without `DISPLAY` is not supported. CEF runs without its process sandbox in this integration; do not infer sandboxing from the Linux SDK's capabilities.

Prepare Node.js 22+, Python 3.12 with venv support, CMake 3.24+, Ninja, GCC 13+ and the development headers for libcurl, GLFW, X11 and OpenGL. Supply the same CyMCPSDK revision as Windows, a local CyUI source checkout, the matching Linux CEF SDK and the Linux CyInstaller sources/notices.

```sh
python3 -m venv studio/runtime/python
studio/runtime/python/bin/python studio/desktop/build-linux.py \
  --sdk-root /path/to/CyMCPSDK --cyui-root /path/to/CyUI \
  --cef-root /path/to/cef_binary_linux64 --cyinstaller-root /path/to/CyInstaller \
  --out artifacts/CyDocStudio-linux-x64-payload --install
```

The build refuses nonempty payload/work directories. `--native-build-directory` and `--cef-build-directory` can reuse dedicated compiler caches. A separately verified Git archive without `.git` can supply `--sdk-snapshot-revision` with the pinned SDK revision. The payload contains a `CyDocStudio` launcher, native `runtime/desktop/CyDocStudioRuntime`, Node, CEF and notices. Linux settings/projects live under `$XDG_DATA_HOME/CyDocStudio` or `~/.local/share/CyDocStudio`; `--data` selects another location.

Validate the frozen package and native startup on the target before generating a release. A private Xvfb screen can test the actual native editor and child assistant without controlling a user's desktop. Capture the X11 screen or child window to include the assistant: reading only the parent's OpenGL framebuffer omits native child windows.

## Development checks

```sh
npm test
npm test --prefix studio
node studio/desktop/test.mjs
```

Install test-only Python dependencies with `python -m pip install -r studio/desktop/requirements-test.txt`. Build the native host with `./studio/desktop/build-native.ps1 -CyUIRoot /path/to/CyUI -Test`.

The last command uses `studio/runtime/python/Scripts/python.exe` by default; set `CYDOC_TEST_PYTHON` for another prepared Python environment. It creates a disposable local service and exercises the native CyMCPSDK host and official MCP client. These are development checks, kept outside exported human manuals.

For validation while the desktop remains in use, [the installer verification guide](../.cyinstaller/README.md#verification) documents optional headless browser and update/rollback tests. They use disposable profiles and test data without native windows. Browser checks cover French/light layouts, language synchronization, saves and offline close protection; assistant tests use a deterministic streaming provider. These checks do not establish native CEF rendering or real provider authentication.

See [LICENCES.md](LICENCES.md) for component attribution and [../ai/STUDIO.md](../ai/STUDIO.md) for agent integration guidance.

Studio builds its theme catalog, labels and palette tokens from the library registry and reader stylesheet. Native Options, editor Preferences and the bundled manual share these six IDs and synchronize selections. Saved legacy Studio themes migrate to the closest library theme. Exported application manuals retain their independent reader theme controls.

## Studio 0.2.1 distributions

Installed `.exe`/`.run` and Debian `.deb` packages retain the existing per-user data paths. Complete `*-portable.zip` archives include their own `_cyinstall/` engine and use local `UserData/` for settings, workspaces, jobs and browser profiles. Their `*-portable-payload.zip` companions are updater inputs. Keep all files together when moving a portable copy; its updater operates on that copy only. Raw build payloads are not autonomous portable releases. See [migration](../.cyinstaller/MIGRATION.md) for old 0.2.0 installed/portable copies.


## Installation folder

Windows setup proposes `%LOCALAPPDATA%/Programs/CyDoc Studio`; the Linux `.run` proposes `~/.local/opt/CyDoc Studio`. Choose another empty folder in the installer if preferred, with the required write permissions. The `.deb` uses its fixed APT-managed program location; choose `.run` for a custom location. Shortcuts and uninstallation use the product name **CyDoc Studio**.

Earlier packages proposed `CyDocStudio-CyInstaller`. Correcting the default does not move those installations. You can keep their current folder and continue updating normally. To change it, close Studio, back up its per-user data and external projects, uninstall while retaining configuration/data/user files, then install the corrected setup into the empty folder you chose. Reopen and check the same projects/settings. Do not rename the installed folder or alter its receipt. If the proposed destination already contains another installation or files, back them up and use its supported uninstaller first.
