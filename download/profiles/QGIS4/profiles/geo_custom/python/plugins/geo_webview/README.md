> **QGIS Live Harness のプラグイン** — [QGIS Live Harness](https://yamamoto-ryuzo.github.io/qgis_live_harness/) · [プラグイン一覧](https://yamamoto-ryuzo.github.io/qgis_live_harness/plugins.html) · [ドキュメント](https://github.com/yamamoto-ryuzo/qgis_live_harness/tree/master/qgis-plugin/geo_webview/docs) · [リポジトリ](https://github.com/yamamoto-ryuzo/qgis_live_harness)

# geo_webview — KASUGAI Canvas as QGIS's live viewer (multi-engine) + serverless web distribution

**📖 日本語ドキュメント: <https://github.com/yamamoto-ryuzo/qgis_live_harness/tree/master/qgis-plugin/geo_webview/docs>**
（インストール・使い方・仕様の詳細はこちら。パネルの `?` ボタンからも開けます）

## Core policy (QGIS↔Web collaboration)

**The QGIS project is the single source of truth; the web side is a
mapping (projection) of it and never re-implements editing.** This
plugin is the QGIS-side embodiment of that policy:

- Editing/authoring = QGIS, viewing/distribution = KASUGAI Canvas
- `.kasc`+`canvas_data/` is the engine-independent mapping format — the
  reason engines (Cesium/MapLibre/OpenLayers/Leaflet/GSI Maps/Navara) and
  distribution forms (local app / export with bundled `canvas-server.exe` /
  static hosting / CDN) are interchangeable
- The reverse direction is a round-trip, not re-editing: Canvas→QGIS is
  limited to `.kasc` write-back (KASC Import), so the source never forks.
  Even in live mode the truth stays in QGIS (`GET /live/kasc` is generated
  on demand — no export artifacts)
- Completeness of the collaboration is measured by **mapping fidelity**
  (QML/project reproduction rate) × **control reach** (AI verification
  coverage), prioritized over outer UI additions

The canonical statement of this policy lives in the workspace charter
(`C:\devin\AGENTS.md`, "コア方針 — QGIS↔Web 連携思想").

## Overview

Makes KASUGAI Canvas the **persistent live viewer of the open QGIS
project** — the primary role. `GET /live/kasc` generates the `.kasc` on
demand (no export files) and feeds a live session to an external
browser via the "Open Canvas Live View" action or the `liveView`
bridge (full WebGL/Cesium), with two-way sync of edits, selection and
camera. Canvas is therefore not only the web-distribution player for
QGIS but also the **fast main viewer for heavy content such as 3D
Tiles** — a two-window workflow where QGIS stays the editing/authoring
environment and Canvas does the viewing. (Embedded WebGL is unavailable
under QGIS 4.x, so the view is external-browser-only.)

It also exports the project as a `.kasc`+`canvas_data/` package playable
on the KASUGAI Canvas multi-engines (Cesium / MapLibre / OpenLayers /
Leaflet / GSI Maps / Navara) — the legacy serverless web distribution,
whose output runs on plain static hosting with no server-side code. Static
exports never enter live mode; live sync is exclusive to the explicit Live
View.

## Features

- **Live view of the open project without export (primary)**: `GET /live/kasc` +
  `/live/features`・`/live/style`・`/live/live.json` served on demand;
  "Open Canvas Live View" action / `liveView` bridge opens the session
  in an external browser (full WebGL/Cesium)
- Layer-tree export to `.kasc`+`canvas_data/` (GeoJSON / native GPKG・GeoJSON・
  GeoParquet・FlatGeobuf references, `.qml` styles, XYZ tiles)
- Serverless export packages include `canvas-server.exe`; exports immediately
  place the AI development workspace, UI-config sample, and engine runtime
  when available, while launcher pages keep fallback download buttons.
  Web-tab checkboxes control immediate acquisition and ZIP inclusion for
  the AI workspace and engine distribution (both default on); index.html
  keeps batch fallback download buttons even when they are off
- Register & switch projects on a running KASUGAI Canvas (port 8510)
- Embedded HTTP server (default 8089): `/kasugai` export entry,
  `/export-data/` static delivery, `/present`・`/screenshot` sharing,
  `/live/*` live two-way sync, permalink reception (`/qgis-map`)
- Permalinks that restore map state (center, scale, layers, themes)
- KASC Import UI (Integration tab with Canvas Live controls) plus AI bridge (`kasugaiExport` /
  `kascInspect` / `kascImport` / `liveView`) for manual or remote control
  via the panel / `geo_driver`; imports 3D Tiles and quantized-mesh terrain,
  with terrain-surface draping where supported by QGIS; imports also register the public Canvas DEM presets as hidden URL layers under a DEM group. The root DEM group is reserved for terrain sources: quantized-mesh layers there are exported as a `terrain:` row instead of regular `3dtiles:` rows, `terrain:` imports are applied to QGIS 3D terrain elevation, and an already registered terrain URL is reused instead of duplicated. Legacy `3dtiles: DEM/...` quantized-mesh rows are treated as terrain sources as well. KASC titles using `//` restore mutually-exclusive groups as separate QGIS group nodes even when a same-named regular group exists. The DEM and 背景図 groups are normalized to the bottom of the layer tree in top-down order 背景図 → DEM (bottom-up DEM → 背景図) so DEM cannot cover ordinary layers (register_dem=false disables this)
- Manual DEM preset registration from the Integration/Canvas tab's **Add DEM Presets** button (Re:Earth quantized-mesh terrain plus GSI reference DEM XYZ tiles). There is no startup/project-load automatic backfill; KASC Import still registers the presets by default. The `demPresets` bridge reports DEM state and `demPresets(force=True)` performs the same explicit registration

## Detailed documentation (EN)

- [SPEC.md](SPEC.md) — `.kasc` line spec, API and bridge reference
- [INTEGRATION.md](INTEGRATION.md) — external client integration policy
  (Re:Earth / ArcGIS)

## Links

- Documentation (JA): <https://github.com/yamamoto-ryuzo/qgis_live_harness/tree/master/qgis-plugin/geo_webview/docs>
- Changelog: [CHANGELOG.md](CHANGELOG.md)
- License: GPL-3.0 ([LICENSE](LICENSE))

## Disclaimer

This software was created and tested on a personal PC.
No liability is accepted for any damages arising from its use.

<p align="center">
  <a href="https://giphy.com/explore/free-gif" target="_blank">
    <img src="https://github.com/yamamoto-ryuzo/QGIS_portable_3x/raw/master/imgs/giphy.gif" width="500" title="avvio QGIS">
  </a>
</p>
