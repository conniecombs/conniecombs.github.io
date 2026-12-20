#!/usr/bin/env python3
r"""
Builds V:\Lore Sites\conniecombs.github.io\assets\portal_index.js
by reading the three verified primary-source JSON corpora in:
  - V:\Lore Sites\DarkSouls\data\   (https://conniecombs.github.io/FIRSTFLAME/)
  - V:\Lore Sites\Bloodborne\data\  (https://conniecombs.github.io/bloodborne-codex/)
  - V:\Lore Sites\EldenRing\data\   (https://conniecombs.github.io/ERDTREE-SHADOW/)
All three sub-site folders are read strictly read-only.
"""

import json
import os
import re
from urllib.parse import quote

PORTAL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LORE_ROOT = os.path.dirname(PORTAL_DIR)
OUT_JS = os.path.join(PORTAL_DIR, "assets", "portal_index.js")


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def clean_snip(text: str, limit: int = 165) -> str:
    if not text:
        return ""
    if isinstance(text, list):
        text = " ".join(str(x) for x in text if x)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", str(text))
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0]
    return cut + "…"


def check_initial_item_route(site_folder: str, pattern: str) -> bool:
    app_js = os.path.join(LORE_ROOT, site_folder, "assets", "app.js")
    txt = open(app_js, "r", encoding="utf-8").read()
    return pattern in txt


def main():
    ds_item_param = check_initial_item_route("DarkSouls", "state.params.item")
    bb_item_param = check_initial_item_route("Bloodborne", 'params.get("id")')
    print(f"Route check -> DS state.params.item={ds_item_param}, BB params.get('id')={bb_item_param}")

    records = []

    # =========================================================================
    # 1. DARK SOULS TRILOGY (FIRSTFLAME)
    # =========================================================================
    ds_root = os.path.join(LORE_ROOT, "DarkSouls", "data")
    ds_items_j = load_json(os.path.join(ds_root, "items", "items_master.json"))
    ds_dial_j = load_json(os.path.join(ds_root, "dialogue", "dialogue_master.json"))
    ds_story_j = load_json(os.path.join(ds_root, "lore", "story_chronicle.json"))
    ds_end_j = load_json(os.path.join(ds_root, "lore", "endings.json"))
    ds_cos_j = load_json(os.path.join(ds_root, "lore", "cosmology_factions.json"))
    ds_c1 = load_json(os.path.join(ds_root, "lore", "characters_trilogy_and_ds1.json"))["characters"]
    ds_c2 = load_json(os.path.join(ds_root, "lore", "characters_ds2.json"))["characters"]
    ds_c3 = load_json(os.path.join(ds_root, "lore", "characters_ds3.json"))["characters"]
    ds_chars = ds_c1 + ds_c2 + ds_c3
    ds_endings = ds_end_j["endings"] if isinstance(ds_end_j, dict) and "endings" in ds_end_j else ds_end_j

    ds_game_short = {
        "Dark Souls": "DS1",
        "Dark Souls II": "DS2",
        "Dark Souls III": "DS3",
    }

    for ch in ds_chars:
        games = ch.get("games") or [ch.get("primary_game", "Dark Souls")]
        g_badge = " · ".join(ds_game_short.get(g, g) for g in games)
        records.append({
            "u": "darksouls",
            "t": "Character",
            "g": g_badge,
            "title": ch["name"],
            "aliases": (ch.get("aliases") or [])[:4],
            "sub": ch.get("category", "Character Dossier"),
            "snip": clean_snip(ch.get("summary", "")),
            "h": f"#characters?id={quote(ch['id'])}",
        })

    for era in ds_story_j.get("eras", []):
        for chap in era.get("chapters", []):
            games = chap.get("games") or era.get("games") or ["Dark Souls"]
            g_badge = " · ".join(ds_game_short.get(g, g) for g in games)
            records.append({
                "u": "darksouls",
                "t": "Chronicle",
                "g": g_badge,
                "title": chap["title"],
                "aliases": [],
                "sub": era.get("title", "Historical Chronicle"),
                "snip": clean_snip(chap.get("summary", "")),
                "h": f"#story?chapter={quote(chap['id'])}",
            })

    for m in ds_story_j.get("mysteries_resolved", []):
        games = m.get("games") or ["Dark Souls", "Dark Souls II", "Dark Souls III"]
        g_badge = " · ".join(ds_game_short.get(g, g) for g in games)
        clean_title = re.sub(r"^\d+\.\s*", "", m["title"])
        records.append({
            "u": "darksouls",
            "t": "Mystery",
            "g": g_badge,
            "title": clean_title,
            "aliases": [],
            "sub": "Cross-Trilogy Mystery Resolved",
            "snip": clean_snip(m.get("question", "")),
            "h": f"#mysteries?id={quote(m['id'])}",
        })

    for e in ds_endings:
        g = e.get("game", "Dark Souls")
        records.append({
            "u": "darksouls",
            "t": "Ending",
            "g": ds_game_short.get(g, g),
            "title": e["name"],
            "aliases": [e.get("age_ushered", "")] if e.get("age_ushered") else [],
            "sub": f"{g} Ending",
            "snip": clean_snip(e.get("summary", "")),
            "h": f"#endings?id={quote(e['id'])}",
        })

    for f in ds_cos_j.get("outer_gods_and_divine_forces", []):
        records.append({
            "u": "darksouls",
            "t": "World",
            "g": "DS1 · DS2 · DS3",
            "title": f["name"],
            "aliases": [],
            "sub": "Cosmic Force & Lord Soul",
            "snip": clean_snip(f.get("domain", "") or f.get("lore", "")),
            "h": "#world?tab=forces",
        })

    for fac in ds_cos_j.get("factions_and_orders", []):
        games = fac.get("games") or ["Dark Souls"]
        g_badge = " · ".join(ds_game_short.get(g, g) for g in games)
        records.append({
            "u": "darksouls",
            "t": "World",
            "g": g_badge,
            "title": fac["name"],
            "aliases": [],
            "sub": "Covenant, Kingdom & Order",
            "snip": clean_snip(fac.get("philosophy", "") or fac.get("history", "")),
            "h": "#world?tab=factions",
        })

    for reg in ds_cos_j.get("regions", []):
        g = reg.get("game", "Dark Souls")
        records.append({
            "u": "darksouls",
            "t": "World",
            "g": ds_game_short.get(g, g),
            "title": reg["name"],
            "aliases": [],
            "sub": f"Region · {g}",
            "snip": clean_snip(reg.get("overview", "")),
            "h": "#world?tab=regions",
        })

    # Index landmark Dark Souls items (Boss Souls/Cinders, Key Items/Covenants, Rings, Spells, Cross-Trilogy Weapons)
    ds_priority_cats = {
        "Lord Souls, Boss Souls & Cinders",
        "Key Items, Covenants, Embers & Tomes",
        "Rings",
        "Sorceries",
        "Miracles",
        "Pyromancies",
        "Hexes & Dark Magic",
    }
    seen_ds_cont = set()
    for it in ds_items_j.get("items", []):
        cat = it.get("category", "")
        cg = it.get("continuity_group", "")
        keep = (cat in ds_priority_cats) or (cat == "Weapons" and (cg or it.get("dlc") != "Base Game"))
        if not keep:
            continue
        if cg and cat == "Weapons":
            key = (it.get("game"), it["name"])
            if key in seen_ds_cont:
                continue
            seen_ds_cont.add(key)
        g = it.get("game", "Dark Souls")
        item_hash = f"#items?item={quote(it['id'])}" if ds_item_param else f"#search?q={quote(it['name'])}"
        records.append({
            "u": "darksouls",
            "t": "Relic",
            "g": ds_game_short.get(g, g),
            "title": it["name"],
            "aliases": [it["variant_label"]] if it.get("variant_label") else [],
            "sub": f"{cat} · {g}",
            "snip": clean_snip(it.get("caption", "")),
            "h": item_hash,
        })

    # =========================================================================
    # 2. BLOODBORNE (bloodborne-codex)
    # =========================================================================
    bb_root = os.path.join(LORE_ROOT, "Bloodborne", "data")
    bb_items_j = load_json(os.path.join(bb_root, "items", "items_master.json"))
    bb_dial_j = load_json(os.path.join(bb_root, "dialogue", "dialogue_master.json"))
    bb_story_j = load_json(os.path.join(bb_root, "lore", "story_chronicle.json"))
    bb_end_j = load_json(os.path.join(bb_root, "lore", "endings.json"))
    bb_cos_j = load_json(os.path.join(bb_root, "lore", "cosmology_factions.json"))
    bb_c1 = load_json(os.path.join(bb_root, "lore", "characters_cosmic_dlc.json"))
    bb_c2 = load_json(os.path.join(bb_root, "lore", "characters_hunters_yharnam.json"))
    bb_chars = (bb_c1["characters"] if isinstance(bb_c1, dict) else bb_c1) + (
        bb_c2["characters"] if isinstance(bb_c2, dict) else bb_c2
    )
    bb_endings = bb_end_j["endings"] if isinstance(bb_end_j, dict) and "endings" in bb_end_j else bb_end_j

    for ch in bb_chars:
        dlc = ch.get("dlc", "Base Game")
        g_badge = "Old Hunters" if dlc == "The Old Hunters" else "Bloodborne"
        records.append({
            "u": "bloodborne",
            "t": "Character",
            "g": g_badge,
            "title": ch["name"],
            "aliases": (ch.get("aliases") or [])[:4],
            "sub": ch.get("category", "Character Dossier"),
            "snip": clean_snip(ch.get("summary", "")),
            "h": f"#characters?id={quote(ch['id'])}",
        })

    for era in bb_story_j.get("eras", []):
        for chap in era.get("chapters", []):
            records.append({
                "u": "bloodborne",
                "t": "Chronicle",
                "g": "Bloodborne",
                "title": chap["title"],
                "aliases": [],
                "sub": era.get("title", "Historical Chronicle"),
                "snip": clean_snip(chap.get("summary", "")),
                "h": f"#story?era={quote(era['id'])}",
            })

    for m in bb_story_j.get("mysteries_resolved", []):
        records.append({
            "u": "bloodborne",
            "t": "Mystery",
            "g": "Bloodborne",
            "title": m["title"],
            "aliases": [],
            "sub": "Central Mystery Resolved",
            "snip": clean_snip(m.get("central_question", "") or m.get("question", "")),
            "h": "#mysteries",
        })

    for e in bb_endings:
        dlc = e.get("dlc", "Base Game")
        records.append({
            "u": "bloodborne",
            "t": "Ending",
            "g": "Old Hunters" if dlc == "The Old Hunters" else "Bloodborne",
            "title": e["name"],
            "aliases": [],
            "sub": e.get("classification", "Canonical Ending"),
            "snip": clean_snip(e.get("summary", "")),
            "h": "#endings",
        })

    for f in bb_cos_j.get("outer_gods_and_divine_forces", []):
        records.append({
            "u": "bloodborne",
            "t": "World",
            "g": "Bloodborne",
            "title": f["name"],
            "aliases": [],
            "sub": "Great One & Eldritch Force",
            "snip": clean_snip(f.get("domain", "") or f.get("lore", "")),
            "h": "#world",
        })

    for fac in bb_cos_j.get("factions_and_orders", []):
        records.append({
            "u": "bloodborne",
            "t": "World",
            "g": "Bloodborne",
            "title": fac["name"],
            "aliases": [],
            "sub": "Faction, Workshop & Order",
            "snip": clean_snip(fac.get("philosophy", "") or fac.get("history", "")),
            "h": "#world?tab=factions",
        })

    for reg in bb_cos_j.get("regions", []):
        records.append({
            "u": "bloodborne",
            "t": "World",
            "g": "Bloodborne",
            "title": reg["name"],
            "aliases": [],
            "sub": "Region of Yharnam & Nightmare",
            "snip": clean_snip(reg.get("overview", "")),
            "h": "#world?tab=regions",
        })

    # Bloodborne has 462 items — include ALL 462 Bloodborne items!
    for it in bb_items_j.get("items", []):
        dlc = it.get("dlc", "Base Game")
        item_hash = f"#items?id={quote(it['id'])}" if bb_item_param else f"#search?q={quote(it['name'])}"
        records.append({
            "u": "bloodborne",
            "t": "Relic",
            "g": "Old Hunters" if dlc == "The Old Hunters" else "Bloodborne",
            "title": it["name"],
            "aliases": [it["variant_label"]] if it.get("variant_label") else [],
            "sub": it.get("category", "Relic"),
            "snip": clean_snip(it.get("caption", "")),
            "h": item_hash,
        })

    # =========================================================================
    # 3. ELDEN RING (ERDTREE-SHADOW)
    # =========================================================================
    er_root = os.path.join(LORE_ROOT, "EldenRing", "data")
    er_items_j = load_json(os.path.join(er_root, "items", "items_master.json"))
    er_dial_j = load_json(os.path.join(er_root, "dialogue", "dialogue_master.json"))
    er_story_j = load_json(os.path.join(er_root, "lore", "story_chronicle.json"))
    er_end_j = load_json(os.path.join(er_root, "lore", "endings.json"))
    er_cos_j = load_json(os.path.join(er_root, "lore", "cosmology_factions.json"))
    er_c1 = load_json(os.path.join(er_root, "lore", "characters_royals_dlc.json"))
    er_c2 = load_json(os.path.join(er_root, "lore", "characters_tarnished_world.json"))
    er_chars = (er_c1["characters"] if isinstance(er_c1, dict) else er_c1) + (
        er_c2["characters"] if isinstance(er_c2, dict) else er_c2
    )
    er_endings = er_end_j["endings"] if isinstance(er_end_j, dict) and "endings" in er_end_j else er_end_j

    for ch in er_chars:
        dlc = ch.get("dlc", "Base Game")
        g_badge = "Shadow of the Erdtree" if "Shadow" in str(dlc) else "Elden Ring"
        records.append({
            "u": "eldenring",
            "t": "Character",
            "g": g_badge,
            "title": ch["name"],
            "aliases": (ch.get("aliases") or [])[:4],
            "sub": ch.get("category", "Character Dossier"),
            "snip": clean_snip(ch.get("summary", "")),
            "h": f"#characters/{quote(ch['id'])}",
        })

    for era in er_story_j.get("eras", []):
        for chap in era.get("chapters", []):
            records.append({
                "u": "eldenring",
                "t": "Chronicle",
                "g": "Elden Ring",
                "title": chap["title"],
                "aliases": [],
                "sub": era.get("title", "Historical Chronicle"),
                "snip": clean_snip(chap.get("summary", "")),
                "h": f"#story/{quote(era['id'])}/{quote(chap['id'])}",
            })

    for m in er_story_j.get("mysteries_resolved", []):
        records.append({
            "u": "eldenring",
            "t": "Mystery",
            "g": "Elden Ring",
            "title": m["title"],
            "aliases": [],
            "sub": "Central Mystery Resolved",
            "snip": clean_snip(m.get("question", "") or m.get("central_question", "")),
            "h": f"#mysteries/{quote(m['id'])}",
        })

    for e in er_endings:
        records.append({
            "u": "eldenring",
            "t": "Ending",
            "g": "Elden Ring",
            "title": e["name"],
            "aliases": [],
            "sub": e.get("classification", "Canonical Ending"),
            "snip": clean_snip(e.get("summary", "")),
            "h": f"#endings/{quote(e['id'])}",
        })

    for f in er_cos_j.get("outer_gods_and_divine_forces", []):
        records.append({
            "u": "eldenring",
            "t": "World",
            "g": "Elden Ring",
            "title": f["name"],
            "aliases": [],
            "sub": "Outer God & Divine Principle",
            "snip": clean_snip(f.get("domain", "") or f.get("lore", "")),
            "h": "#world/gods",
        })

    for fac in er_cos_j.get("factions_and_orders", []):
        records.append({
            "u": "eldenring",
            "t": "World",
            "g": "Elden Ring",
            "title": fac["name"],
            "aliases": [],
            "sub": "Faction, Dynasty & Order",
            "snip": clean_snip(fac.get("philosophy", "") or fac.get("history", "")),
            "h": f"#world/factions/{quote(fac['id'])}",
        })

    for reg in er_cos_j.get("regions", []):
        records.append({
            "u": "eldenring",
            "t": "World",
            "g": "Elden Ring",
            "title": reg["name"],
            "aliases": [],
            "sub": "Region of the Lands Between & Shadow",
            "snip": clean_snip(reg.get("overview", "")),
            "h": f"#world/regions/{quote(reg['id'])}",
        })

    # Landmark Elden Ring items (Great Runes, Remembrances, Key Items, Spells, Talismans, Legendary/Signature Weapons)
    er_priority_keywords = (
        "remembrance", "great rune", "mending rune", "moon", "erdtree", "miquella",
        "malenia", "radahn", "marika", "radagon", "messmer", "maliketh", "godwyn",
        "ranni", "rykard", "mohg", "morgott", "godfrey", "placidusax", "bayle",
        "frenzied", "destined death", "black knife", "blasphemous", "sacred relic",
        "golden order", "carian", "haligtree", "scadutree", "st. trina", "trina",
        "midra", "romina", "rellana", "gaius", "putrescent", "melina", "vyke",
    )
    for it in er_items_j.get("items", []):
        cat = it.get("category", "")
        nm_low = it["name"].lower()
        cap_low = (it.get("caption") or "").lower()
        is_key_cat = any(k in cat.lower() for k in ("key", "rune", "remembrance", "sorcer", "incant", "talisman"))
        is_named_relic = any(k in nm_low for k in er_priority_keywords) or ("legendary armament" in cap_low)
        if not (is_key_cat or is_named_relic):
            continue
        dlc = it.get("dlc", "Base Game")
        er_aliases = ["Moonlight Greatsword"] if it["name"] == "Dark Moon Greatsword" else []
        records.append({
            "u": "eldenring",
            "t": "Relic",
            "g": "Shadow of the Erdtree" if "Shadow" in str(dlc) else "Elden Ring",
            "title": it["name"],
            "aliases": er_aliases,
            "sub": cat or "Relic",
            "snip": clean_snip(it.get("caption", "")),
            "h": f"#search?q={quote(it['name'])}",
        })

    # =========================================================================
    # SUMMARY STATS
    # =========================================================================
    ds_item_total = len(ds_items_j.get("items", [])) + len(ds_items_j.get("loading_screens", []))
    bb_item_total = len(bb_items_j.get("items", [])) + len(bb_items_j.get("loading_screens", []))
    er_item_total = len(er_items_j.get("items", [])) + len(er_items_j.get("loading_screens", []))

    ds_lines = ds_dial_j["meta"]["total_lines"]
    bb_lines = bb_dial_j["meta"]["total_lines"]
    er_lines = er_dial_j["meta"]["total_lines"]

    ds_chaps = sum(len(e.get("chapters", [])) for e in ds_story_j.get("eras", []))
    bb_chaps = sum(len(e.get("chapters", [])) for e in bb_story_j.get("eras", []))
    er_chaps = sum(len(e.get("chapters", [])) for e in er_story_j.get("eras", []))

    ds_myst = len(ds_story_j.get("mysteries_resolved", []))
    bb_myst = len(bb_story_j.get("mysteries_resolved", []))
    er_myst = len(er_story_j.get("mysteries_resolved", []))

    ds_lin = len(ds_cos_j.get("lineage_graph", {}).get("nodes", []))
    bb_lin = len(bb_cos_j.get("lineage_graph", {}).get("nodes", []))
    er_lin = len(er_cos_j.get("lineage_graph", {}).get("nodes", []))

    payload = {
        "generated_for": "https://conniecombs.github.io/",
        "totals": {
            "games": 5,
            "expansions": 9,
            "codices": 3,
            "eras": len(ds_story_j["eras"]) + len(bb_story_j["eras"]) + len(er_story_j["eras"]),
            "chapters": ds_chaps + bb_chaps + er_chaps,
            "mysteries": ds_myst + bb_myst + er_myst,
            "characters": len(ds_chars) + len(bb_chars) + len(er_chars),
            "items_and_origins": ds_item_total + bb_item_total + er_item_total,
            "dialogue_lines": ds_lines + bb_lines + er_lines,
            "endings": len(ds_endings) + len(bb_endings) + len(er_endings),
            "lineage_nodes": ds_lin + bb_lin + er_lin,
            "indexed_portal_entries": len(records),
        },
        "codices": {
            "darksouls": {
                "id": "darksouls",
                "title": "The First Flame Codex",
                "subtitle": "Dark Souls · Dark Souls II: SotFS · Dark Souls III & All Six Expansions",
                "github_url": "https://conniecombs.github.io/FIRSTFLAME/",
                "local_url": "../DarkSouls/index.html",
                "repo_url": "https://github.com/conniecombs/FIRSTFLAME",
                "eras": len(ds_story_j["eras"]),
                "chapters": ds_chaps,
                "mysteries": ds_myst,
                "characters": len(ds_chars),
                "items": ds_item_total,
                "dialogue_lines": ds_lines,
                "speakers": len(ds_dial_j.get("speakers", [])),
                "endings": len(ds_endings),
                "lineage_nodes": ds_lin,
            },
            "bloodborne": {
                "id": "bloodborne",
                "title": "The Paleblood Codex",
                "subtitle": "Bloodborne · The Old Hunters · Subterranean Chalice Labyrinths",
                "github_url": "https://conniecombs.github.io/bloodborne-codex/",
                "local_url": "../Bloodborne/index.html",
                "repo_url": "https://github.com/conniecombs/bloodborne-codex",
                "eras": len(bb_story_j["eras"]),
                "chapters": bb_chaps,
                "mysteries": bb_myst,
                "characters": len(bb_chars),
                "items": bb_item_total,
                "dialogue_lines": bb_lines,
                "speakers": len(bb_dial_j.get("speakers", [])),
                "endings": len(bb_endings),
                "lineage_nodes": bb_lin,
            },
            "eldenring": {
                "id": "eldenring",
                "title": "The Codex of the Erdtree & Shadow",
                "subtitle": "Elden Ring · Shadow of the Erdtree · Complete Lands Between Archive",
                "github_url": "https://conniecombs.github.io/ERDTREE-SHADOW/",
                "local_url": "../EldenRing/index.html",
                "repo_url": "https://github.com/conniecombs/ERDTREE-SHADOW",
                "eras": len(er_story_j["eras"]),
                "chapters": er_chaps,
                "mysteries": er_myst,
                "characters": len(er_chars),
                "items": er_item_total,
                "dialogue_lines": er_lines,
                "speakers": len(er_dial_j.get("speakers", [])),
                "endings": len(er_endings),
                "lineage_nodes": er_lin,
            },
        },
        "records": records,
    }

    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, "w", encoding="utf-8") as out:
        out.write("window.PORTAL_DATA = ")
        json.dump(payload, out, ensure_ascii=False, separators=(",", ":"))
        out.write(";\n")

    sz_kb = os.path.getsize(OUT_JS) / 1024.0
    print(f"Compiled {OUT_JS} ({sz_kb:.1f} KB, {len(records):,} cross-universe records)")
    print("Grand totals:", json.dumps(payload["totals"], indent=2))


if __name__ == "__main__":
    main()
