# Cowabunga Lite Windows — Simplified Chinese Patch

**English** · [简体中文](README.md)

An offline localization of [Cowabunga Lite](https://github.com/Avangelista/CowabungaLiteUniversal)
for Windows: **183 UI strings** turned into Simplified Chinese, plus the patch script that did it
and a one-command restore.

## Download (ready to run)

**[⬇ Cowabunga Lite Chinese Edition 1.0.2.zip](https://github.com/jin-shuo/cowabunga-lite-zh/releases/latest)**
(~29 MB, Windows x64)

Unzip and double-click `CowabungaLite.exe` — no Python required. The archive also contains the
original English executable (rename to switch back), the patch script, and a readme.

This is a modified build of a GPL-3.0 program; see **[NOTICE.md](NOTICE.md)** for upstream
source, the exact scope of changes, and how to reproduce them.

## Why there is no "language pack" for this app

The application actually carries i18n hooks (`QTranslator::load` + `:/i18n/` +
`installTranslator`), but the directory argument is hard-coded to the Qt **resource** path
`:/i18n/`, and the executable never bundles a single `.qm` resource. That translation path has
been dead since the day it was written — which is why the author never shipped a language pack.

So we take the other road: every UI string in this app sits in the executable's `.rdata`
section as plain UTF-8. Replace them in place.

## How it works

| Case | Handling |
|---|---|
| Chinese is shorter than English (most strings) | overwritten in place, trailing bytes zero-filled |
| Chinese is longer (`Apply`, `Theme`, `Phone`, `Sure?`, `Done!` — 5 words) | the longest dialog translation is shortened to free a contiguous zero region, the new string is written there, and the **6** `lea reg,[rip+disp32]` instructions that referenced the old address are repointed |

File length, section table and pointer tables stay untouched, so nothing has to be rebuilt and
the PE layout never breaks. Total: **177** in-place replacements + **6** relocated references —
**183** strings.

## Usage

Drop `汉化.py` next to `CowabungaLite.exe`, then:

```bash
python 汉化.py            # localize (auto-backs up CowabungaLite.exe.bak on first run)
python 汉化.py --check    # dry run: report unmatched / over-long entries, write nothing
python 汉化.py --restore  # revert to the original English build
```

Requires Python 3.8+, zero dependencies. No Python at all? Just rename
`CowabungaLite.exe.bak` back to `CowabungaLite.exe`.

The script is idempotent — it always rebuilds from `.bak`, so re-running never compounds changes.

## Screenshots

| Status Bar | Internal Options |
|---|---|
| ![status bar](screenshots/status-bar.png) | ![internal options](screenshots/internal-options.png) |

## Left in English on purpose

- `VPN` and the cellular-radio enums (`GPRS` / `4G` / `LTE` / `5G`) — translating them only hurts readability
- The product name `Cowabunga Lite`, device names, paths, URLs, plist keys
- `Theme` has one unreferenced duplicate copy in the binary; it never reaches the screen

## Common errors

**`Restore Failed (Error Code 211)` / `Find My iPhone must be disabled before restoring`**

Not a bug in this patch and not a bug in the app — it is an iOS restore precondition: while
Find My iPhone (Activation Lock) is enabled, iOS refuses **any** backup restore.

Fix: on the iPhone go to `Settings → [your Apple ID] → Find My → Find My iPhone` and turn it
off (Apple ID password required). With Stolen Device Protection on, this may require waiting an
hour or being at a familiar location. Then press "Apply Changes" again, and re-enable Find My
afterwards — Activation Lock is inert while it is off, so do not lose the phone in that window.

> These messages are emitted verbatim by the Windows MobileDevice framework, not by the app's
> own UI strings, so this patch does not translate them.

**A red "error" dialog whose body reads `Restore Successful.` means success**

The app pastes the output of its bundled CLI tool `idevicebackup2.exe` into a message box that
is styled as an error (title + red cross). Judge the result by the **body text**, not by the
title or the icon.

Those two lines come from `idevicebackup2.exe` and are intentionally left untranslated: the
application uses that output to decide whether the restore worked, so editing it could turn a
success into a reported failure.

## Caveats

- Only UI text is touched. No logic, no parameter names, no plist keys.
- The patched executable differs byte-wise from the original (~6 KB of 1.68 MB). If your setup
  validates hashes or has an allow-list, re-whitelist it. The app itself carries no digital
  signature.
- The tool writes system preferences to a connected iPhone (carrier text, status bar,
  supervision, …). **Make an encrypted backup first**, and note it has no guaranteed support on
  recent iOS versions.

## Maintaining the translations

All strings live in the `T` dict inside `汉化.py`, keyed by the exact English source text.
Edit a value and re-run — the script re-checks byte lengths and refuses to write anything that
would overflow.

> Note: the Chinese value must be no longer in **bytes** than the English source (one CJK
> character is 3 bytes in UTF-8). For words that cannot fit, move the entry into the `R` dict —
> that path relocates and repoints and has no length limit.

## License

The distribution as a whole is released under **GNU GPL v3.0** (see [LICENSE](LICENSE)), since it
bundles a modified binary of an upstream GPL-3.0 program. `汉化.py` and the docs are original work
of this repository's author, licensed MIT (GPL-3.0 compatible).

Upstream: **Cowabunga Lite for Windows 1.0.2** from
[Avangelista/CowabungaLiteUniversal](https://github.com/Avangelista/CowabungaLiteUniversal)
(tag `1.0.2`); the original macOS app is by [leminlimez](https://github.com/leminlimez).
Scope of modification, date and reproduction steps: [NOTICE.md](NOTICE.md).
Not affiliated with or endorsed by the upstream authors.
