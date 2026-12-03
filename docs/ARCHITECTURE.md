# Architecture and small milestones

## Decision for v0.1

Start with an independent companion rather than a large fork. This gives us an inspectable first milestone and uses chiaki-ng's existing keyboard-to-controller transport on both operating systems. No Windows virtual-controller driver or macOS equivalent is necessary at this stage.

```text
Editor → binding JSON → copied chiaki-ng INI → chiaki-ng → Remote Play → PS5
            ↓
      Local input preview
```

- `fc_bridge/model.py`: validated profiles and held-input preview, without Qt or networking.
- `fc_bridge/app.py`: native Qt Widgets editor and foreground-only keyboard test.
- `fc_bridge/chiaki.py`: Qt INI adapter. Copies a user-selected settings export, replaces key mappings, and selects a separate named profile. No account data is logged or transmitted.
- `tests/`: profile validation, simultaneous inputs, Qt event handling, focus loss, repeat events, credential-type preservation and non-overwrite checks.

All controller buttons are mapped explicitly so an inherited default cannot conflict with an FC key. Escape is reserved for stopping the editor's test; the PS button defaults to F12. Action labels are guidance rather than separate attack/defence logic. The game interprets buttons in context.

The editor's preview tracks opposing directions as cancellation and displays a direction dot. It is not a replacement implementation of chiaki-ng's stick processing. Real gameplay uses upstream input handling, including its existing limitations. Hold duration is preserved by upstream key-down/key-up handling, not by timing macros in this app.

## Upstream integration contract

Inspected on 2026-12-03:

- [settings.cpp](https://github.com/chiaki-ng/chiaki-ng/blob/main/gui/src/settings.cpp), blob `8b5b94901bd2cfc5a271a80b5437b707f2328454`: English keymap names, version-2 export/import, named-profile selection, keyboard and mouse-touch flags.
- [settings.h](https://github.com/chiaki-ng/chiaki-ng/blob/main/gui/include/settings.h), blob `be03e9e6f347ff9c33bdbd5372c6c3a62f4500cb`: exposed settings contract.

The adapter uses Qt QSettings rather than a generic INI parser to retain Qt-specific values such as QByteArray registration keys. It checks a version-2 export, a current-profile field and at least one registered console. This is a structural check, not validation that a registration key is usable. No upstream source code is bundled.

## Roadmap

1. **v0.1 — edit, preview and export.** Local app with source-install instructions and Windows/macOS CI. Requires first user-run PS5 validation.
2. **v0.2 — first-match feedback.** Reproduce and fix any mapping, focus or hold issues; validate actual Windows and Apple Silicon Mac gameplay. Decide if upstream patches are needed before adding features.
3. **v0.3 — mouse exploration.** Prototype a right-stick mouse mode, sensitivity and return-to-neutral behavior inside a transport-capable client. This cannot be achieved by the current static keyboard settings export alone.
4. **v0.4 — simpler installation.** Package Windows and macOS builds, document signing/notarization status and publish tested release artifacts.
5. **Later — integrated connection.** Decide whether to contribute upstream, maintain a chiaki-ng fork, or integrate its protocol library. Review upstream licensing before distributing combined software.

We will commit working milestones to `touseefhasan/ps5-keyboard`. No automated scheduled work or autonomous background development is configured.

## Verification limits

Automated tests establish local input behavior and settings serialization. They cannot prove console authentication, game-specific behavior, real latency, online acceptability, or compatibility with every keyboard. Those require the documented first-match hardware test.
