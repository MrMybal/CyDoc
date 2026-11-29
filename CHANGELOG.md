# CyDoc Studio changelog

These are Studio application versions. Reader and installer engine versions are independent.
The entries describe application changes; distribution metadata states the verification policy of each release.

## [0.2.1] - 2026-11-29

- Packaging correction: default program folder is `CyDoc Studio`, with a custom location still available. Existing installations stay in place; the supported retained-data reinstall is documented. Application binaries and version are reused unchanged.
<!-- cyinstaller: severity=recommended -->

### Added
- Autonomous Windows/Linux portable archives with copy-local private data and updater.
- Native Debian/Ubuntu package with GitHub updates through verified local APT installation, without a publisher APT repository.
- Explicit retained-data reinstall migration from Ed25519 Studio 0.2.0 to GitHub-only verification.

### Changed
- Use the latest published compatible CyInstaller engine in explicit GitHub mode, HTTPS and SHA-256, without signing keys or update signatures.
- Portable updates and startup confirmation use the engine of that exact copy; relaunch arguments follow native platform quoting.

### Fixed
- Managed project pages remain readable and editable after moving a portable workspace; attached application folders retain their external locations.
- Bound the native Windows loopback HTTP worker pools to reduce startup thread creation on many-core machines.

## [0.2.0] - 2026-11-27
<!-- cyinstaller: severity=recommended -->

### Added
- Native Linux x64 shell with the CEF editor and embedded CyMCPSDK assistant on X11.
- Linux payload build, user data paths and CyInstaller lifecycle integration alongside Windows.
- Graceful Linux update closure through the editor's durable-save handshake.

### Fixed
- Visible assistant input borders in light themes and bounded connection fields with labels above them.
- The assistant uses the localized SDK status instead of a duplicate internal phase label.

## [0.1.5] - 2026-11-27
<!-- cyinstaller: severity=recommended -->

### Fixed
- Editor language preferences also update and persist the native shell and assistant language.
- Invalid appearance messages leave unrelated settings unchanged.

## [0.1.4] - 2026-11-27
<!-- cyinstaller: severity=recommended -->

### Fixed
- A page opened without edits no longer remains stuck on Saving or blocks normal closure.
- Save acknowledgements verify the text hash as well as the Yjs vector, including concurrent deletions.
- Ctrl+S waits for the service acknowledgement instead of forcing a saved label.
- Larger native controls, visible input borders in light themes and bounded settings layouts.

## [0.1.3] - 2026-11-27
<!-- cyinstaller: severity=recommended -->

### Added
- CyInstaller installation, update checks, startup confirmation and rollback handoff for Windows x64.
- Native CyMCPSDK assistant and shared CLI/MCP operations, with existing jobs and exports retained.
- Guided diagrams and tutorial steps, improved graph controls and documentation reading paths.

### Changed
- Studio update actions delegate to the installed CyInstaller engine.
- Preferences move into the existing data folder's `config/` subdirectory, with a preserved copy of earlier settings.
- Projects, working history, jobs and browser drafts keep their existing data locations.

## [0.1.2]

### Added
- Portable Windows editor with a bundled reader, local workspaces, optional Git and bilingual publication.
