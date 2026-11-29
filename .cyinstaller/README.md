# CyDoc Studio distribution

This configuration applies only to the optional Studio editor. The reader library stays version 0.2.0. Studio 0.2.1 keeps application ID `mrmybal.cydocstudio` and the existing installed settings, jobs, workspace and browser-profile locations.

## Installation folder

Keep `app.name` as `CyDoc Studio`. Omit `install.default_dir` so CyInstaller uses `{programs}/{app.name}` for the existing user scope; keep `install.allow_custom_dir: true`. This preserves the parent location and allows another writable empty destination. Shortcuts/uninstall labels use `{app.name}`. Existing receipts keep their actual install root; never rename a managed folder or edit its registry/receipt to relocate it. Use retained-data uninstall/reinstall when a user explicitly changes location. The native `.deb` keeps its fixed APT-managed location.

## Verification policy and migration

The manifest explicitly selects `"signing": {"mode":"github"}`. The configured public repository `MrMybal/CyDoc`, HTTPS, asset sizes and SHA-256 are the verification boundary. No update signature, signing key, `--key` option, remote verifier or signing workflow is used. Windows Authenticode is not configured.

Studio 0.2.0 adopted Ed25519 and must reject a normal update to GitHub-only metadata. Follow [the bilingual retained-data reinstall procedure](MIGRATION.md). Never modify a trusted receipt or manufacture a portable registration to bypass that refusal. Keep old public trust documents available for history; never read or copy the old publisher private key into a build.

## Matching CyInstaller tools

Use the current compatible published CyInstaller `v0.1.0` engine archives, verified before extraction/execution against the official `SHA256SUMS.txt` and GitHub asset digests:

- Windows x64 archive: `d7101dea81fcc572ceb12033638ec3a2367d02dc5f28fe80424b25193e2ae43d`.
- Linux x64 archive: `139e5720dc2ce44e4664db1a3dc7f549908bbeb104bcd263be435118ae92edd6`.

Obtain the matching engines from the official CyInstaller release, with access appropriate to that repository's visibility. Studio distributes its matching engines through the public application release, so installed/portable Studio updates do not need a GitHub token. Never embed the maintainer's access token.

## Native builds and packaging

Build Windows with `studio/desktop/build.ps1` and Linux with `build-linux.py` on the existing WSL Ubuntu 24.04 environment. Use the pinned CyMCPSDK revision and matching CyUI/CEF runtime. Build work and payload directories must be separate and fresh. Raw payloads never contain a fabricated `_cyinstall/` directory.

On each target OS run:

```text
python studio/desktop/package-release.py --payload BUILT_PAYLOAD --engine-dir MATCHING_CYINSTALLER_DIRECTORY --out FRESH_NATIVE_STAGE
```

The real native engine produces setup, online bootstrap, installed payload, user `*-portable.zip`, updater `*-portable-payload.zip`, matching engine archive, manifest, `update.json` and checksums. Linux also produces `.run` and `.deb`; APT installs a verified local GitHub `.deb`, with no publisher APT repository. `release.ps1` and `pack-linux.py` are convenience entry points. `--previous` is only for an existing GitHub-mode release; the signed 0.2.0 feed is not a compatible ordinary-update predecessor.

Merge the matching native stages with `merge-release.py --windows WINDOWS_STAGE --linux LINUX_STAGE --engine CYINSTALL --out FRESH_COMBINED_STAGE`. It checks platform hashes, identity, manifest and verification policy, uses hard links where possible to avoid duplicate build storage, regenerates common metadata and checksums, and takes no key. Then run `node studio/desktop/verify-release.mjs --release COMBINED_STAGE --report PRIVATE_REPORT.json`.

For a packaging-only correction, reuse the verified payload with `package-release.py --reuse-payload` (or `release.ps1 -ReusePayload`). Refresh only the required documentation explicitly, verify every native runtime hash is unchanged, keep the application version, and replace the coherent asset set of the existing release after validation. Do not rebuild Studio or move existing Git tags.

## Portable layout and lifecycle

CyInstaller generates `_cyinstall/portable.json`, `app-install.json`, receipt/state and the copy-local CLI/UI. Studio validates their identity and paths before opening data. Its whole `UserData/` tree is preserved: config, workspace, jobs, browser profile, logs and cache. A portable update uses only that copy's engine. Moving the complete folder keeps it autonomous. Raw historical ZIPs used per-user data; copying those into a new portable `UserData/` is an explicit user migration, never a silent move.

All update actions delegate to the same process adapter. Startup confirmation follows actual editor/data initialization. Normal closure waits for the durable-save renderer handshake, drains the service, and only then permits replacement/relaunch with `--cy-updated-from`. Relaunch arguments use the native OS quoting and portable relaunch discovers the current copy's data instead of persisting its old absolute path.

## Validation and publication

Run reader/Studio suites, actual SDK/MCP tests, frozen payload inspection and a bilingual consumer export. Exercise the real native setup, update/relaunch, refusal of corrupted payloads, data retention and rollback. Test two portable copies next to a managed installation, move one and update it, then move again and roll back; the other copies must remain unchanged. Test the application's update action and CyInstaller's Later/accept workflow, rather than only an isolated updater executable. Test Debian installation/update through APT in an isolated Linux container.

Use `test-native-windows.py` on its invisible private Windows desktop and `test-release-github-linux.py`, `test-portable-linux.py` and `test-migration-linux.py` on private Linux Xvfb displays while the user reserves desktop control. Never run the older active-desktop `test-installer.py` in that situation. The older Ed25519 fixture helpers are not the current validation path. Keep reports, account databases and credentials outside distributable payloads.

Publication requires an explicit user request. When authorized, build and publish locally without Actions: review all triggers, use `[skip ci]`, verify draft asset hashes before publication, and keep the last verified release until its replacement is public and tested. Remove only requested older Studio releases, preserving Git history/tags and necessary public trust records. Clean temporary build trees after success while keeping the latest deliverables.
