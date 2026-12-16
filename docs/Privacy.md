# Who gets to see what?

## Keep three spaces separate

| Space | Contents | Intended access |
|---|---|---|
| Workshop | Originals, full conversations, edit decisions, notes and temporary files | Owner and explicitly selected tools |
| Living room | Approved titles, artwork, intros and catalog | Everyone with access to the device or USB drive |
| Public | Original code, synthetic scenes, reviewed measurements and separately approved works | Anyone |

Make the most important decision before copying. Someone holding an unencrypted USB drive can open files in another program. Hiding a menu item or signing a catalog cannot prevent this. A signature detects changes to the catalog. The Android app checks media sizes. Run `dadflix.py verify` on a computer to compare the complete files with their expected hashes.

## What the public edition protects

The [renderer](../dadflix.py) processes only entries with `"audience":"family"`. It works outside the repository and strips inherited metadata and chapters when encoding edits. The title, description, subtitles, picture and sound can still reveal sensitive information. Review the entire result before distribution.

The [HTTP server](../server.py) binds to loopback and serves specific files only. It has no user authentication. Other users on the same machine may reach it while it runs. Keep it off public proxies, tunnels and router forwarding rules. Favorites and progress live in the current browser. The share flag controls the interface and provides no copy protection.

## Extending the server with household profiles

The [policy model](../policy/access.py) and [tests](../policy/test_access.py) run independently. The public demo server does not enforce those rules. A networked family service must check the current session on every request.

The [PIN example](../policy/pin.py) uses a different random salt per record and checks the paired device and administrator profile. The session starts locked. A service must authorize enrollment, keep records private, limit attempts, expire sessions and invalidate them when access changes. The [setup wizard](https://github.com/Mcgee1704/DADFLIX/wiki/Household-setup) is a proposal for a future release.

- Start with a profile chooser. Use the last choice for focus. A private title is visible only to the administrator, even when earlier grants exist.
- Children start with an empty library. Approve individual episodes after review. Keep child-only films available to the selected children and the administrator. Block sharing of these films and their excerpts.
- Pair the device, authorize its profiles and protect administration with a PIN. Never accept role claims from a form.
- Apply the same decision to search results, previews, recommendations, subtitles, progress, complete files and each byte range. Hide empty seasons and series.
- After revocation, check pending jobs, refresh sessions and caches, and recover offline copies. An offline device cannot receive an immediate revocation.
- Keep passwords, keys, household APKs, logs with real titles, private screenshots and workshop history local. Use the generated demo for public illustrations.

[Sharing outside the household](Sharing.md) · [Project overview](../README.md)
