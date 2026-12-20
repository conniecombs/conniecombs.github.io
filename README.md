# The Archives of Fire, Blood & Grace

A reading room for [Dark Souls](https://conniecombs.github.io/FIRSTFLAME/), [Bloodborne](https://conniecombs.github.io/bloodborne-codex/) and [Elden Ring](https://conniecombs.github.io/ERDTREE-SHADOW/). The homepage connects the three independent static editions. Search all three, compare passages, or follow 122 chapters across 23 eras.

## Read locally

Keep the four checkout folders side by side under the names `conniecombs.github.io`, `DarkSouls`, `Bloodborne` and `EldenRing`. For a shared library use Python 3.10 or newer from the homepage folder.

```powershell
python -B scripts/preview.py --snapshot
```

Open [the preview](http://127.0.0.1:65191/). Stop with Ctrl+C. The snapshot reads the public files into memory once, which helps on a network drive. Restart to pick up edits. Omit `--snapshot` to read changes as you refresh. The preview listens only on this machine and serves a list of site assets. It does not expose Git metadata, build scripts, raw research, or other local media.

Opening `index.html` directly works offline, too. The footer lets you switch between sibling folders and the published editions in file mode. Browsers may keep separate storage for individual local files. Keep the same browser, host and port to return to a library.

## Reading and research

- Press Ctrl+K or / to start a search. Search covers names, aliases, speakers and selected excerpts. Use the full-text links to search the longer passages in each codex. Filters and the number of visible results are part of the link.
- Open a timeline event to see its people and sources. The nine essays under Comparative mythology connect three readings of a motif. They make no assumption of a shared in-game history.
- Open Tools in a codex for the archive switcher, relationship search, evidence guide and reading mode. Choose Compare on up to three sources. My library stores bookmarks, private notes, history and progress in this browser. Export a JSON copy before clearing browser data.
- Spoiler controls filter whole entries using selected releases and eras. They cannot remove every reference to a later event from a paragraph. Evidence levels are editorial judgments. The unused filter follows the archive’s annotations.

## Rebuild and verify

Rebuild the three codices first using their respective README instructions. From this repository run

```powershell
python -B scripts/build_portal_index.py
python -B scripts/build_portal_index.py --check
```

The generator reads the three sibling data directories and compiled story bundles. After editing the shared reader here, run the builder with `--sync-reader` to copy only `reader.css` and `reader.js` into each codex. The check verifies the generated index and shared copies without writing. The local preview uses an explicit allowlist in `scripts/preview.py`. Update it for new public assets.

## Media and sources

The 16 local stills come from the publisher galleries for [Dark Souls Remastered](https://store.steampowered.com/app/570940/), [Scholar of the First Sin](https://store.steampowered.com/app/335300/), [Dark Souls III](https://store.steampowered.com/app/374320/), [Bloodborne](https://store.playstation.com/en-us/product/UP9000-CUSA00900_00-BLOODBORNE000000), [Elden Ring](https://store.steampowered.com/app/1245620/) and [Shadow of the Erdtree](https://store.steampowered.com/app/2778580/). Each gallery provides the source page and the original image URL. The seven official trailers from PlayStation, PlayStation Europe and Bandai Namco Europe load through YouTube only on request. Use the direct channel links if local player restrictions prevent playback.

Exact source URLs, video IDs and credits live in `assets/media.js`. Game text, images and videos remain the property of their respective owners. Review redistribution terms before public release.

