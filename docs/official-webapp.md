# Official Hermes Webapp with OMH

The official Hermes Webapp is the normal browser interface for the configured workstation. It uses the same `workstation` profile, model route, OMH plugin, skills, memory and Hermes sessions as the local prototype. The existing OmniRoute instance remains external.

## Open the application

From this repository in PowerShell:

```powershell
.\start-hermes-webapp.ps1
```

`start-workstation.ps1 -Web` also opens the official web app. Without flags, `start-workstation.ps1` opens the required Omher application; `-Hermes` selects native Hermes Desktop instead. The web launcher sets `HERMES_HOME` to `.prototype/profiles/workstation` and `OMH_HOME` to `.prototype/omh` for this invocation, and restores the caller's environment afterwards. Hermes starts its own gateway and serves the app on http://127.0.0.1:9120. The named profile is selected by Hermes' launch link.

The first run builds the official browser bundle using Hermes' managed dependencies. Subsequent launches reuse the built bundle when current. There is no replacement frontend or custom chat backend on this path.

## Local sign-in

Use the browser tab opened by the launcher. Hermes creates a one-use sign-in link that lasts 60 seconds. Opening the bare address in a fresh tab may show sign-in instructions; run the launcher again to open a signed-in tab. Keep launch links private. No remote access, OAuth account or new password is needed for this loopback setup.

To check the official listener without opening another tab:

```powershell
.\start-hermes-webapp.ps1 -Status
```

The expected route in the workstation agent is `custom` → the existing OmniRoute `/v1` endpoint → `kc/nvidia/nemotron-3.5-lightning:free` on the tested installation. Use the workstation agent rather than an unconfigured default agent when starting chats. The instance's `balanced-free` combo now advertises a 2,048-token context window and is rejected by Hermes' 64K minimum after a fresh metadata lookup. The selected free route advertises a 1,000,000-token context window; no context guard is disabled or overridden.

## Original prototype

The earlier prototype UI remains available explicitly with `start-workstation.ps1 -Prototype`. Its task-monitor metadata belongs to that UI. The underlying Hermes sessions and the files they created remain on disk and are not removed when switching interfaces.

## Native Windows application

Run `start-hermes-desktop.ps1` (or `start-workstation.ps1 -Hermes`) to open the installed official Hermes Windows app with the `workstation` agent explicitly selected. This standard interface is distinct from the required [Omher visual application](omher.md). Existing packaged files are reused when present. The CLI installation and gateway remain native Windows processes; only the already-running OmniRoute service uses Docker.

`install-hermes-shortcut.ps1` creates a **Hermes OMH** desktop shortcut to that launcher, without replacing an existing shortcut or changing the machine's PowerShell policy.

## Verification

The terminal-only live test is `tests/smoke_official_gateway.py`. It runs a synthetic task through the official Hermes gateway, loads the installed OMH skill and uses a native delegated worker. The JSON and Markdown artifacts are independently checked against expected totals. Acceptance evidence belongs under `.prototype/official-webapp/`, ignored by Git. This test validates the shared runtime; it does not claim an automated browser-form test. Do not publish launch links, cookies or profile configuration files.

Official reference: [Hermes Desktop and Webapp](https://hermesagent.com/docs/user-guide/desktop#use-the-desktop-workspace-from-a-browser).
