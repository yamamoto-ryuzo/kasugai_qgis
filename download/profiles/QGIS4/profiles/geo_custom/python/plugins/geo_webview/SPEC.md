# geo_webview — Specification

[日本語: docs/spec.html](https://github.com/yamamoto-ryuzo/qgis_live_harness/blob/master/qgis-plugin/geo_webview/docs/spec.html)

This specification formalizes the features described in the repository README and CHANGELOG. It is organized to match the Japanese `docs/spec.html`: an **overview** first, then per-**panel-tab** sections (Web / Live / Layers / Filter / XYZ / Other, plus the panel footer), and finally cross-tab common specifications (HTTP API, CRS, security, testing, file mapping). It targets implementers, operators and testers of the `geo_webview` plugin.

Purpose and scope
- Purpose: Define the expected behavior of the `geo_webview` plugin for implementation, operation and testing.
- Scope: **serverless web distribution (main feature)** — exporting the open QGIS project as `.kasc`+`canvas_data/` for the KASUGAI Canvas multi-engine players (Cesium/MapLibre/OpenLayers/Leaflet/GSI Maps/Navara); Canvas Live View (`/live/*` bidirectional sync); the embedded HTTP server (`/kasugai`, `/export-data/`, `/present`, `/screenshot`, permalink reception) as the supporting side; permalink generation/navigation, theme application, site filter / XYZ tile baking / custom-layer tab, External Control behavior, CRS policy, and security/operational considerations.

## 0. Overview — the whole picture

`geo_webview` is the **bridge plugin between QGIS and KASUGAI Canvas** (a multi-engine WebGIS: Cesium/MapLibre/OpenLayers/Leaflet/GSI Maps/Navara). It provides two pillars for showing the current QGIS project in Canvas:

1. **Serverless web distribution (export)** — writes the project layer tree as a `.kasc`+`canvas_data/` package playable on any static host or the Canvas app (§1 Web tab).
2. **Canvas Live View (bidirectional sync)** — `GET /live/kasc` generates the .kasc on demand from the live project (no export needed), and edits/view/selection/visibility sync both ways (§2 Integration tab).

Canvas is not merely a web player for QGIS — it also serves as the **fast main viewer for heavy content such as 3D Tiles** (QGIS = edit/generate, Canvas = display). Since QGIS4's in-process WebView cannot run WebGL, the normal Live View uses an external browser. The experimental **Open Canvas Main View** instead starts a separate Qt WebEngine process and embeds its native window over the QGIS 2D canvas (or into a dock). That embedded mode must not hide QGIS dock panels; it only opens Canvas itself with `panel=collapsed`, and pauses the covered 2D map-canvas rendering while the overlay is active. In `panel=collapsed` mode the Canvas navigation toolbar is not fully collapsed: it remains in `compass-only` state (compass + minimize toggle) so the current heading stays visible while Canvas is used as the main monitor. Since v5.2.7 the out-of-process viewer strips inherited `QTWEBENGINE_REMOTE_DEBUGGING` (avoiding the fixed-port conflict), uses a named `QWebEngineProfile` with Disk HTTP cache for CDN assets, guards shared-profile use with a Win32 mutex, and writes its startup report through unique temporary files; `/live/file` permission rules are cached briefly instead of round-tripping to the GUI thread for every parallel data request.

When QGIS is launched through kasugai_qgis (detected via `KASUGAI_QGIS_LAUNCH=1`, with legacy `PORTAL_USERROLE` as a backward-compatible launcher marker), geo_webview connects DEM preset completion to `iface.projectRead`, `iface.newProjectCreated`, and `iface.initializationCompleted`. Each event schedules the same completion once after an 800 ms event-loop delay; overlapping events are coalesced by a pending flag. Directly launched QGIS sessions skip this automatic backfill. Before QGIS initialization has completed, an empty untitled scratch project is deliberately skipped, so a project launched from kasugai_qgis receives the presets after that project is loaded instead of dirtying the transient startup project and blocking the load with a save prompt. A file-backed project is eligible immediately after `projectRead`; after initialization has completed, an explicitly created blank project is also eligible. If no DEM layer exists in an eligible launcher session, geo_webview automatically adds the public DEM preset set as hidden layers: Re:Earth Terrain ellipsoid/elevation quantized-mesh endpoints (usable as QGIS 3D terrain elevation) and the reference GSI DEM5A/DEM5B/DEM5C/DEM10B/DEM1A XYZ tiles. Completion is idempotent at two levels: the scheduled pass skips projects that already have DEM content, and insertion reuses an existing layer with the same preset key/URL, so repeated signals do not duplicate layers. While the automatic insertion runs, `QgsProject.blockDirtying(project)` is held through the next event-loop turn; if the project was clean before insertion, the dirty flag is cleared after that release so first-layer CRS/canvas-bridge posted events do not leave the launched project marked modified. The automatic backfill can be disabled with QSettings `GeoWebView/geo_webview kasugai_auto_dem=false`; bridge `demPresets` reports the state and `demPresets(force=True)` runs the same completion explicitly. Whenever the import/backfill path creates or reuses the `背景図` and `DEM` groups, they are normalized to the bottom of the layer tree in top-down order `背景図` → `DEM` (bottom-up `DEM` → `背景図`) so DEM does not cover ordinary layers.

Both pillars share a single **embedded HTTP server** (default ports 8089-8099, bound to `0.0.0.0` for designed LAN sharing) that serves export files (`/export-data/`), the live API (`/live/*`), screen sharing (`/present`/`/screenshot`), permalink reception (`/qgis-map`) and the Canvas `web/` fallback (`/<engine>/`). See §8 for the endpoint list.

Panel tab layout (`panel_base.ui` `tabWidget_main`, tabs on the bottom edge; the Integration tab is generated in code and inserted right after Web):

| Tab | Role | Spec |
|---|---|---|
| **Web** | .kasc export, Canvas launch, HTTP server control (main serverless distribution UI) | §1 |
| **Integration** | Canvas Live View bidirectional controls (follow/selection/qgis_follow, Add to Canvas) + reverse import of `.kasc`+`canvas_data/` into QGIS | §2 |
| **Layers** | Per-layer .kasc options (site/order/list/opts) and the custom-layer tab | §3 |
| **Filter** | Apply a common attribute filter (subset string) to every layer of a site | §4 |
| **XYZ** | Vector→XYZ tile baking (auto/manual) and basemap groups | §5 |
| **Other** | Map themes, permalink generation/navigation, presentation sharing (`/present`), MAC auth | §6 |
| (footer, outside tabs) | External Control toggle, settings dialog (gear) | §7 |

## 1. Web tab — serverless web distribution (main feature)

The Web tab contains two groups:

- **Web Distribution (Serverless)** (`groupBox_webdist`) — `?` help, `Export` (files only), `ZIP` (download the export package), output-dir select/reset/open, **Format:** combo (native/recommended/geojson), **Visible data only** checkbox, **AI workspace** checkbox, **Engine distribution** checkbox, **CDN:** combo (stable/unstable/canvas/custom) + custom (URL/FILE) field + `…` browse, **Engine:** combo (6 engines), `▶ WebView` (export→launch in browser), `Install KASUGAI Canvas`, `Canvas Customize` (the app's `/admin/` UI settings screen).
- **HTTP Server** (`groupBox_server`) — server status, `Enable` toggle, port spinbox (default 8089), `:80`/`:443` presets, `Check` (reachability diagnostics + firewall rule).

Launch routes: panel (`Export` = files only / `▶ WebView` = export→resolve CDN mode→launch, following the `CDN:` combo: `stable`/`unstable` = hosted kasugai-canvas-web engine, `canvas` = running Canvas app :8510, `custom` = custom http(s) URL or local web/ folder served at `/<engine>/`), `GET /kasugai`, and bridge `kasugaiExport`, with the `via` fallback chain (Canvas registration → `qgis-http` static serving → `hosted` → output only). Details: JA mirror §1 below.

- Embedded HTTP server (supporting): provides `/kasugai` `/export-data/` `/present` `/present/state` `/screenshot` `/received` `/layouts` `/layout-pdf` `/live/state` `GET /live/mcp-discover` `POST /live/mcp` `POST /live/camera` `POST /live/selection` `POST /live/writeback` `POST /live/features` `POST /live/controls` `GET /live/file/<path>` (OGC services removed in v3.29.0).

### 1.x Hosting requirements (byte Range) and the bundled canvas-server.exe

Any server that hosts the export (public web server or local) **must support HTTP byte Range requests (`206 Partial Content`)**. FlatGeobuf / GeoParquet / PMTiles / COG read only the needed byte ranges; on a non-Range server they fall back to full-file downloads, which is slow for large data and strains browser memory. Production servers/CDNs (nginx, Apache, IIS, GitHub Pages, Cloudflare Pages) support it; simple dev servers such as `python -m http.server` often do not. Check with `curl -r 0-99 -D - -o /dev/null <URL>` — `206` + `Content-Range` means supported, `200` full-body means not.

Every export automatically bundles **`canvas-server.exe`** (~6.8 MB, standalone) in the output folder — a minimal static server with byte Range / HEAD / OPTIONS / CORS / Private Network Access support. Textual responses such as Markdown are served with an explicit UTF-8 charset so files like AGENTS.md do not mojibake in WebView2 or Japanese-locale browsers. Double-clicking it serves its own folder with `index.html` as the default document and opens that page in a **WebView2 window**; closing the window exits the process and releases the port, so it works like a small local app (when the engine is not present in the folder, launchers redirect to the hosted CDN engine while data is served locally). Default port 8090 (auto-increments when busy); options `--port N` / `--root <dir>` / `--headless` (server only, no window). It is independent of the full KASUGAI Canvas app and can be redistributed with the export package. The binary is located from the plugin bundle, an installed Canvas, or a download cache in that order; if none is available the export still succeeds with a warning.

When the Web tab **AI workspace** checkbox is enabled (QSettings `kasugai_developer_workspace`, default ON; bridge override `emit_developer_workspace`), the export copies the AI development workspace immediately: `AGENTS.md`, files under `.agents/` (skills, manifest, and template-state metadata), and `canvas_data/plugins/README.md`. The template source is an installed/development Canvas `web/developer-workspace/` first, then the plugin-bundled `bin/canvas-developer-workspace.zip`, with the hosted distribution as an additional fallback. Template-state sha256 tracking updates files the user has not edited while preserving user edits and deletions. When launchers are emitted, `ui.config.sample.json` is also copied at export time if absent, from the local Canvas distribution, the plugin-bundled copy, or the hosted distribution. Acquisition failure does not fail the export; it is reported in `warnings`, and the launcher keeps fallback download buttons. `index.html` has two primary fallback buttons, one for the engine and one for the AGENTS workspace, plus a UI-config sample button in the administrator section. When served by the bundled `canvas-server.exe`, those buttons use `POST /api/setup-engine`, `POST /api/setup-developer-workspace`, and `POST /api/setup-ui-config`; the small workspace/UI-config assets also have embedded fallbacks in the server, and manual links use the local `GET /api/.../download` endpoints. The workspace API remains whitelist-only and never overwrites existing files. Because immediate acquisition is the default, newly generated export ZIPs normally contain these files while the option is enabled. When disabled, immediate acquisition and ZIP inclusion are suppressed, but `index.html` still keeps the AGENTS fallback download section so the workspace can be installed later; existing files in the output folder are not deleted.

The Web tab **Engine distribution (canvas-engine.zip)** checkbox (QSettings `kasugai_engine_distribution`, default ON; bridge override `emit_engine_distribution`) controls immediate local engine distribution. When enabled, the export copies the engine runtime before ZIP packaging: `cesium/`, `maplibre/`, `openlayers/`, `leaflet/`, `gsimaps/`, `navara/`, `shared/`, and the service-worker/favicon support files. The source is a local Canvas `web/` tree or `canvas-engine.zip` first, then the hosted `canvas-engine.zip`. The export-root `index.html` is owned by the project launcher, so the engine ZIP/web portal page is never extracted over it during export. If acquisition fails, the export still succeeds with a warning and both `index.html` and `<engine>.html` retain canvas-server `/api/setup-engine` fallback buttons/manual ZIP links. When disabled, immediate acquisition and ZIP inclusion are suppressed. `index.html` still keeps one batch `canvas-engine.zip` fallback button (not per-engine buttons), while individual `<engine>.html` setup sections are omitted; existing files are not deleted, a previously downloaded engine can still be used locally, and hosted-CDN engine links remain available. This is a distribution/packaging switch, not a switch that disables engine playback. `web/developer-workspace/` is excluded from `canvas-engine.zip`, so AI workspace distribution remains controlled independently by its own checkbox/API.

## 2. Integration tab — Canvas Live View and KASC reverse import

The Integration tab (`panel.py: _build_live_tab` + `_build_kasc_import_group`, inserted after Web) combines two groups in one place. The **Canvas Live** group holds the engine combo + `Open Live View`, `Follow QGIS canvas` / `Show QGIS selection` / `Follow Canvas view` checkboxes (`live.controls`, source of truth = QSettings), a layer combo + `Add to Canvas`, and a status label. The **KASC Import (.kasc → QGIS)** group (`groupBox_kasc_import`) holds the `.kasc` path/URL input + `…` browse, `Inspect` (dry-run analysis), `Import` (rebuild layers/styles/scale visibility/groups/themes/camera into the current QGIS project), `Replace previous import` (default on), `Visible rows only`, `Apply camera` (default on), and a status label.

The KASC panel controls are only a front end; processing is delegated to the Python/backend module `kasc_import.py`, shared with bridge `kascInspect`/`kascImport`. Reverse import routes are the Integration tab's `Inspect`/`Import` buttons for manual operation, and bridge `kascInspect`/`kascImport` for AI/API automation. The bridge remains the canonical machine-control route.

- **Explicit Live View sync (v4.36.0 contract)**: live synchronization is tied only to the explicit Live View (`Open Live View` / bridge `liveView`, or bridge `liveSyncStart` for API-driven sessions). Normal `Export` / `▶ WebView` / `kasugaiExport` output is **static**: it never emits a `live:` line or `live.json`, and the legacy exported-WebView sync setting `kasugai_live_sync` is removed at startup. `GET /live/kasc` is the only live `.kasc` route and does include `live: <base URL> | follow` so Canvas enters live mode there. While a Live View is active, `LiveSyncController` (`live_sync.py`) debounces layer edits/style/tree changes (1.2s) and updates only the server-side `/live/live.json` rev/changed state — no export files are rewritten. Canvas polls `/live/live.json` or receives a `liveSync` push and re-reads `/live/kasc` plus on-demand data/style endpoints. Reverse direction: `POST /live/camera` (Canvas view → canvas center/scale/rotation; accepts {lon,lat,zoom|scale|height,heading} or {bbox}; applied only while `live.controls.qgis_follow` is on — "Follow Canvas view" panel checkbox, default on — otherwise returns {applied:{enabled:false}}) and `POST /live/selection` (Canvas pick → QGIS layer select by ids/bbox/point+buffer_m), `POST /live/writeback` (Canvas visibility/filter/theme → QGIS project), `POST /live/features` (GeoJSON → scratch layers). `follow` (QGIS → Canvas) and `qgis_follow` (Canvas → QGIS) are mutually exclusive to prevent camera echo loops. The Live View engine URL (`Open Canvas Live View` / bridge `liveView` → `plugin.py:_live_url`) follows the Web tab `CDN:` combo mode: hosted modes (`stable`/`unstable`/custom http(s) URL) open the hosted engine + `/live/kasc` (no Canvas install needed); `canvas` uses the running Canvas app directly (:8510); a local **web/ folder path (FILE mode)** makes this server statically deliver that tree at `/<engine>/` (development / closed networks). `GET /live/state` returns sync state + canvas state (+ `live.qgis_selection` pushed on QGIS-side selection). On-demand GET APIs: `GET /live/layers` (catalog with kasc titles), `GET /live/features` (GeoJSON by layer/bbox/pt/limit — default 10000, max 20000, `offset=` paging), `GET /live/selection` (QGIS selection as GeoJSON), `GET /live/render` (EPSG:4326 bbox → PNG), `GET /live/style` (.qml on demand), `GET /live/file/<path>` (native source files).
- **Live camera coordinate contract (v4.36.1)**: `GET /live/state` `canvas.lon/lat` is the ground point at the center of the 2D QGIS canvas (EPSG:4326), while Canvas URL/static `cam:` coordinates remain the 3D camera position. In live follow mode only, Canvas treats the QGIS center as a ground target and back-computes the camera position from the current pitch/heading; static WebView/export camera interpretation is unchanged. `canvas.mpp3857` is measured along the rotation-aware horizontal centerline via `mapToPixel` and converted to EPSG:3857 m/px, avoiding the artificial zoom jump caused by the axis-aligned bbox of a rotated extent. Reverse `POST /live/camera` uses `latitude/longitude` as the screen-center ground point (optionally separated from `camera_latitude/camera_longitude`), converts zoom through the current `scale/mpp3857` ratio when available, and maps camera heading back to QGIS rotation as `rotation=(-heading) mod 360` (a directly supplied legacy `rotation` key is not sign-flipped).
- **Reverse authoring / data injection (v4.11.0)**: `POST /live/writeback` applies Canvas inspector state back to the project — `{layers:[{title,visible,where?}], theme?}`; `title` resolves via the same kasc-title normalization as selection, `visible` toggles the layer-tree node check (ancestors enabled when showing), `where` updates the vector provider subsetString, and `theme` applies a same-named map theme when present. Applied inside `LiveSyncController.suppress()` so the writeback does not trigger a redundant live rev round-trip. `POST /live/features` injects `{name, geojson: FeatureCollection|Feature[], replace?}` as memory scratch layer(s) — mixed geometry types are split, properties become fields via `QgsJsonUtils`, layers are tagged with custom property `kasugai_live_name` and added under a top "Canvas" layer-tree group; `replace` (default true) removes previously injected layers of the same name. The same logic is exposed to AI as bridge `liveWriteback(payload)` / `liveAddFeatures(name, geojson, replace)`.
- **Live Driver MCP relay (v4.12.0)**: `live_mcp.py`. Lets the CDN-hosted KASUGAI Canvas AI chat reach the QGIS Live Driver MCP tools (`qgis_pyeval` / `qgis_bridge_call` / `qgis_screenshot` …, including Processing analysis and other plugins' bridge methods) without the :8510 local app — the driver's `/mcp` itself is CORS-less + Bearer-protected and cannot be fetched directly from a browser. `GET /live/mcp-discover` scans the `~/.qgis-live/` registry and returns the relay URL to register (`http://127.0.0.1:<port>/live/mcp`); `POST /live/mcp` resolves the session on every request (auto-follows QGIS restarts) and forwards the JSON-RPC with the registry token attached server-side, propagating `Mcp-Session-Id` both ways (`Access-Control-Expose-Headers` added to the CORS response). Because `pyeval` is arbitrary code execution, the relay accepts **loopback TCP peers only** (unlike the other `/live/*` endpoints); browser-originated traffic is additionally constrained by the existing CORS allowlist.

## 3. Layers tab — custom-layer and per-layer options

Per-layer .kasc options editable in the layer table (`treeWidget_kasugai_layers`), persisted as layer customProperties and emitted as `| key=value` on each layer line: `site` (`kasugai_site` → `site=<name>`; group name auto-applied while the **Custom layers tab** checkbox is on), `order` (`kasugai_order` → `order=<n>`, set via the VIEW-mode ▲▼ buttons), `list` (`kasugai_list` → `list=off` hides the row from layer lists while still drawing the map), `opts` (`kasugai_opts` → arbitrary `key=value` additions such as `opacity=0.5 heat=on` or `legend_order=`). EDIT/VIEW buttons switch the table between option editing and output-preview/ordering.

When the **Custom layers tab** checkbox (QSettings `kasugai_site_control`, default OFF) is on, every `site=` layer additionally triggers a `plugin: custom-layer` line + `canvas_data/custom-layer.js` copy. On Canvas, `site=` layers are grouped into a dedicated custom tab (shown as "レイヤ") with per-group on/off and per-symbol legend toggles, while the standard tab keeps all layers (renamed "System layers"; use `list=off` to hide rows there). The `plugin:` line also carries the Filter tab selection as `filter_*` options (§4), which becomes the Canvas "フィルタ" tab's initial selection. Switch routes: panel checkbox / settings dialog (persistent), bridge `kasugaiExport(site_control=…)` (per-call). Details: JA mirror §3.

## 4. Filter tab — site common filter

The Filter tab (`panel.py: _init_kasugai_filter_ui`) applies a **common attribute filter (subset string) to all vector layers of a site** — sites resolved by the same rule as the Layers tab (`kasugai_site` customProperty / auto group names; ungrouped layers go to "その他"). The filter affects both the map display and exported data (a subsetString is carried to `where=` in .kasc rows).

- **Site:** combo lists site names (refreshed whenever the tab opens).
- **Field:** combo lists only attribute fields **common to all member layers** (numeric-in-all is suffixed `(num)`); shows `No common field` when none.
- **Condition row (auto-switched):** numeric fields get operators `= != < <= > >=` + a number input; text fields get `= !=` + a value combo of existing values. The **Multiple selection** checkbox switches to `IN`/`NOT IN` + a checklist of values (with select-all/none buttons).
- **Auto-apply:** the filter is applied as soon as site+field+value are complete (no apply button; text input is debounced 350 ms). An empty `IN` selection becomes the constant-false `1=0` (excludes everything); empty `NOT IN` clears the filter. Incomplete selections never apply.
- **Clear** removes the subset string from all site layers.
- **Export integration:** the selection state is continuously synced to `kasugai_export.set_filter_panel_state()` and emitted as `filter_*` options on the `plugin: custom-layer` line — the Canvas "フィルタ" tab's initial selection (see §3).

## 5. XYZ tab — tile baking and basemap groups

Three groups:

- **Vector → XYZ tile bake** — `XYZ tiles (faster display)` checkbox (QSettings `kasugai_xyz_tiles`, default ON) + zoom `zmin`/`zmax` (`kasugai_xyz_zmin`/`kasugai_xyz_zmax`, default 1-15): during .kasc export, vector layers that would be too heavy (large/feature-dense or complex styles) are baked to XYZ tile images by the QGIS renderer into `<slug>_xyz/` ({z}/{x}/{y}.png + index.html) under canvas_data/ and emitted as `xyz:` rows. Per-layer override: layer customProperty `kasugai_render` (`xyz` = always bake / `vector` = never bake / `auto`·blank = automatic). The zoom range is intersected with layer scale-visibility and clamped by a tile-count cap. Note: Canvas-side filters (`where=`/attribute filtering) do not affect the baked tile image.
- **Basemap Groups** — `lineEdit_xyz_basemap_groups` (QSettings `kasugai_basemap_groups`, comma-separated): additional layer-tree group names whose XYZ layers are all emitted as `base:` rows (basemap candidates), in addition to the built-in 背景図/ベースマップ/basemap names.
- **Standalone XYZ export** — `Export XYZ` bakes the layers selected in the QGIS Layers panel to `<output dir>/xyz_tiles/<layer>/` + index.html (empty tiles skipped; each also viewable at `/export-data/xyz_tiles/<slug>/index.html`). `Add baked tiles to the project as XYZ layers` (default ON) registers each tile tree as a `type=xyz` `file://` raster layer for canvas verification; `📁` opens the `xyz_tiles/` root.

## 6. Other tab — theme, permalink, share

- **Theme group** — theme combo (`comboBox_themes`, incl. `-- No Theme (Position Only) --`) selects the map theme applied on navigation; `Save Theme` stores current layer visibility/styles as a new theme. The `theme` permalink parameter applies a named theme on navigation and is exported as `.kasc` `theme:` lines without altering the project; missing themes fall back to no-theme (position only).
- **Permalink group** — `Generate Permalink` builds an HTTP permalink for the current view (center `x`/`y`, `scale`, `rotation`, `theme`) on the `/qgis-map` path; `URLCopy` copies it; `Navigate` jumps QGIS to a pasted permalink. `/qgis-map` returns no HTML — it is the URL path used for reception history and External Control navigation (built-in viewers removed in v3.24.0). Recommended params: `x` (longitude or projected X), `y` (latitude or Y), `scale` (preferred over `zoom`), `crs` (default EPSG:4326), `rotation`, `theme`. Example: `http://localhost:8089/qgis-map?x=139.01234&y=35.12345&scale=1000.0&rotation=0.00`. Short form (`x=139&y=35`) is allowed.
- **Share group** (`groupBox_sharing`, added dynamically into `tab_share`) — `Presentation Share` opens the `/present` canvas-mirror page and copies the LAN URL; the received-permalink combo shows the latest 10 received links and copies a selection into the navigate field; `MAC address authentication` + the MAC list restrict HTTP server access to registered client MACs (empty = deny all). `Allow localhost without MAC authentication` (default ON) exempts loopback clients on the same machine, so only remote clients need a registered MAC.
- **`/screenshot` rendering contract** — renders the current canvas MapSettings via `QgsMapRendererParallelJob` (canvas rotation included); `w`/`h` clamped to 4096 px; serialized by `_render_lock`, 30 s timeout. Viewer zoom (per-client, stateless): `extent=` literal setExtent range; `screen=` on-screen region (inverse-rotated under canvas rotation); `bbox=cx,cy,fw,fh` fraction-of-image zoom of a base render (`base=`+`bw`/`bh` for chained zoom); `rot=` explicit render rotation. Response headers `X-Map-Extent` and `X-Map-Corners`. `/present` requests `rot=0` renders and reproduces canvas rotation as view rotation (re-render on `moveend`).

## 7. Panel footer (outside tabs) — External Control & settings

- **External Control** (`checkBox_external_control`) — when enabled, URLs received from outside (e.g. `/qgis-map` links) are parsed per the permalink format (§6) and QGIS is navigated via `navigate_from_http`; a URL received before panel startup may auto-apply depending on settings. Security: keep the explicit ON/OFF toggle and log source/timestamp.
- **Settings dialog** (gear button, `settings_dialog.py`) — KASUGAI Canvas install dir, hosted channel (`kasugai_hosted_channel`/`kasugai_hosted_value`), HTTP Server Access Control (`mac_auth_enabled`/`mac_auth_allow_loopback`/`mac_auth_allowed`), Basemap Groups (`kasugai_basemap_groups`), Vector Export Format (`kasugai_vector_format` + Visible data only); all read/write the same QSettings as the panel controls.

## 8. HTTP API reference

- `GET /kasugai` — `.kasc`+`canvas_data/` export + Canvas registration. Accepts `engine=` (cesium|maplibre|openlayers|leaflet|gsimaps|navara, default cesium) and `install=1` (fetch distribution ZIP when not found). JSON response `{ok,url,via,dir,layers,tiles,engine}` (§1).
- `GET /live/*` — Live View API (`/live/kasc` `/live/features` `/live/file/` `/live/style` `/live/render` `/live/live.json` `/live/state` `/live/controls` `/live/camera` `/live/selection` `/live/writeback` `/live/mcp-discover` `/live/mcp`; §2).
- `GET /export-data/<rel>` — serves files under the latest export directory (.kasc/canvas_data/, launcher HTMLs, xyz_tiles/). ZIP responses always include `index.html` and the six `<engine>.html` launchers (backfilled when missing). If the optional AI development workspace (`AGENTS.md` + `.agents/`) and engine runtime were already placed by immediate export acquisition or a later canvas-server download, they are included as ordinary existing files while their respective options are enabled; ZIP generation does not fetch or copy those assets by itself. ZIP generation is serialized against running exports.
- `GET /<engine>/...` — statically serves the installed KASUGAI Canvas `web/` (fallback resolution for non-endpoint paths).
- `GET /present` `/present/state` `/screenshot` — window-share page, canvas state JSON, canvas PNG (§6).
- `GET /layouts` — project print layout list JSON `{ok,layouts:[{name,pages,w_mm,h_mm}]}` (used by the KASUGAI Canvas print dialog).
- `GET /layout-pdf` — exports a print layout to PDF via `QgsLayoutExporter` (`layout=<name>` optional, defaults to first layout; `dpi=` 72–600, default 300). Runs on the GUI thread via a queued invoker; serialized by `_layout_lock`.
- `GET /received` — received permalink history HTML.
- `GET /qgis-map` — permalink URL path. Returns no HTML; used for reception history and External Control navigation (§6/§7).
- `HEAD /export-data/` and `/<engine>/` — engine auto-detection probes of launcher HTMLs (static serving only).
- `OPTIONS` — CORS + Private Network Access preflight (for hosted engine https→localhost fetches).

Common behavior:
- The server attempts ports in the default range `8089-8099` to bind.
- The server binds to `0.0.0.0`, so LAN sharing is a designed use case. URLs shown to the user — the Presentation Share button, the panel server-status label, the server-start message, and bridge `openPresent`/`serverStatus`/`startServer` responses (`network_url`) — prefer `http://<LAN-IP>:<port>` so external PCs can connect directly; `localhost` is only the fallback when no LAN IP is found. The share button also copies the URL to the clipboard. If an external PC cannot reach the port, use Check Access diagnostics / the firewall-rule button.
- POST is only accepted under `/live/`; `OPTIONS` is answered as CORS + Private Network Access preflight.

## 9. Removed features

- **Built-in generated viewers (removed in v3.24.0)** — former `/qgis-map`, `/maplibre`, `/map3d` HTML viewers; viewing is consolidated into KASUGAI Canvas (§1).
- **OGC services (removed in v3.29.0)** — WMS/WMTS・XYZ/WFS/`/maplibre-style` endpoints and internals (`wms_service.py`, `wmts_service.py`, `wfs_service.py`, `sld_renderer.py`, `maplibre/`, ANGLE pipeline, WFS/WMTS caches). See git history.
- **Google Maps / Earth integration (removed in v3.30.0)** — URL generation/parsing (`_build_google_maps_url`, `_build_google_earth_url`, `_parse_google_maps_at_url`, `_parse_google_earth_url`), panel external-launch buttons, bridge `googleMapsUrl`/`googleEarthUrl`/`openExternal` Google support. Google Earth links now live on the KASUGAI Canvas basemap control. See git history.

## 10. CRS policy

- `.kasc` vector exports are normalized to `EPSG:4326` (native GPKG/Parquet/FGB references are handled client-side).
- Default permalink CRS when omitted is `EPSG:4326`.
- Coordinate conversion uses `QgsCoordinateTransform`; some projects may need external proj definitions.

## 11. Security and operations

- Default design allows external access; production deployments must restrict access via firewall or reverse proxy (the Share group/settings dialog MAC authentication is also available, §6). With MAC auth enabled, `mac_auth_allow_loopback` (default ON) still permits same-machine loopback clients; remote clients require a registered MAC.
- `External Control` allows remote navigation; limit to trusted networks or require explicit approval flows.
- Enforce size limits on `/screenshot` requests (clamped to 4096 px per side).
- Keep logs with source IP, timestamp and action.

## 12. Test & QA

Automated test candidates
- Unit tests for `server_manager.py` (port selection & binding behavior) and URL parsing.

Manual test steps
1. Install plugin in QGIS.
2. `Export` writes `.kasc`+`canvas_data/`; choose the engine in the panel `Engine:` combo and press `▶ WebView` to verify the browser opens that engine (export→launch in one shot, same fallback as `/kasugai`; an export prompt appears when nothing was exported).
3. Enable `External Control` and, from another host (or the same host), request `/qgis-map?x=...&y=...&scale=...` — confirm QGIS navigates.
4. Confirm `/screenshot` returns a canvas PNG and `/present` opens the share page.

CI note: QGIS modules (`qgis.core`, `PyQt6`) will not be available in typical CI; mock them where needed.

## 13. Implementation-file mapping

- `plugin.py` — main plugin logic, permalink/navigation, panel event wiring.
- `panel.py` — panel UI (web distribution group, Integration tab generation, Layers/Filter/XYZ tabs, sharing group, External Control toggle).
- `panel_base.ui` — Qt Designer UI (tabWidget_main: Web/Layers/Filter/XYZ/Other + footer External Control).
- `server_manager.py` — embedded HTTP server start/stop and routing (`/kasugai` `/export-data/` `/live/*` `/present` `/present/state` `/screenshot` `/received` `/layouts` `/layout-pdf` `/<engine>/` …).
- `http_server.py` — low-level HTTP response helpers.
- `kasugai_export.py` — `.kasc`+`canvas_data/` generation, XYZ baking, launcher HTML, project registration, command sending, fallback URL building.
- `live_kasc.py` `live_sync.py` `live_mcp.py` — Live View on-demand .kasc, edit-delta detection, MCP relay.
- `kasc_import.py` — `.kasc` → QGIS project reconstruction (bridge `kascInspect`/`kascImport`).
- `scale_zoom.py` — scale/zoom conversion.
- `settings_dialog.py` — settings dialog (KASUGAI install dir, hosted channel, Basemap Groups, Vector Export Format).
- `bridge.py` — AI/external control bridge (`kasugaiExport` etc.).

## 14. Changelog highlights

- V2.x → V3.x changes summarize theme and rotation support.
- v3.24.0 removed the built-in generated viewers (`/qgis-map`/`/maplibre`/`/map3d` HTML).
- v3.29.0 removed the OGC services (WMS/WMTS/XYZ/WFS, `/maplibre-style`).
- v3.30.0 removed Google Maps / Earth integration.
- v4.30.0+ added the resident Canvas Live View (`/live/kasc` on-demand generation, no export needed); v4.31 removed the embedded dock.

Notes
- After making server-side code changes, restart QGIS or the plugin process to reload module code; long-running Python processes do not auto-reload.

This file mirrors the Japanese `docs/spec.html`. If you modify the Japanese spec again, regenerate this English file to keep both versions in sync.

---
## §1 Web タブ — KASUGAI Canvas 連携（送出）詳細

QGIS プロジェクトのレイヤツリーを、KASUGAI Canvas のプロジェクト
（`.kasc` + `canvas_data/`）として書き出す機能。実体は `kasugai_export.py`。

### 起動経路

| 経路 | 呼び出し | 用途 |
|---|---|---|
| パネルボタン | `▶ WebView` ボタン (`plugin.py: on_kasugai_launch_clicked('hosted')`) | 人手操作。エクスポート→route 変換→ブラウザ起動まで一発。パネルの `Engine:` コンボで起動エンジンを選択（QSettings `kasugai_engine` に保存）。`CDN:` コンボでエンジン供給元モードを選択（`stable`/`unstable`=ホスト版 kasugai-canvas-web・`canvas`=稼働中 Canvas アプリ(:8510)・カスタム http(s) URL・web/ フォルダのファイルパス=FILE モード（本サーバがそのツリーを /<engine>/ 配信）。QSettings `kasugai_hosted_channel` に保存・設定ダイアログと共通）。`Install KASUGAI Canvas` ボタンは常時インストール専用、`Canvas Customize` はアプリの /admin/ UI設定画面を開く |
| パネルボタン | `Export` ボタン (`plugin.py: on_kasugai_export_clicked`) | 人手操作（ファイル出力のみ。Canvas 起動・登録はしない。ZIP は生成しない） |
| パネルボタン | `ZIP` ボタン (`plugin.py: on_kasugai_zip_clicked`) | エクスポート物一式を `kasugai_canvas_<チャンネル>.zip` としてブラウザダウンロード。`/export-data/` がオンデマンドで ZIP を生成して返す（要 HTTP サーバー稼働）。CDN コンボのチャンネルがファイル名に反映される |
| HTTP | `GET http://localhost:8089/kasugai` (server_manager._handle_kasugai) | 外部アプリ・AI からの一発起動。`?engine=` で起動エンジン指定可。応答は `{ok,url,via,dir,layers,tiles,engine}` JSON |
| Bridge | `bridge_call` の `kasugaiExport(output_dir, open_app, native_formats, hidden_as_off, emit_themes, emit_bookmarks, emit_launchers, engine, install, route, use_existing, emit_atlas, link_files, vector_format, visible_data_only, progress_cb, site_control, emit_developer_workspace, emit_engine_distribution)` | Live Driver 経由の AI 制御（MCP `qgis_bridge_call` / REST `/api/cmd` / JSONL）。`use_existing=True` で再エクスポートせず既存の `.kasc` のみ使用（未出力なら `code=not_exported`） |

### .kasc 逆取り込み（Canvas タブ）

パネルには Web タブの直後へ動的挿入される **Canvas** タブがあり、Canvas Live グループに続いてコード生成の **KASC Import (.kasc → QGIS)** グループ（`groupBox_kasc_import`）を持つ。`.kasc` パス/URL 入力・`…` 参照・`Inspect`（プロジェクト非変更の dry run）・`Import`（QGIS プロジェクトへの再構成）・`Replace previous import`（同じ source の前回取込分を除去。既定 ON）・`Visible rows only`（`| off` 行を除外）・`Apply camera`（`cam:` 行をキャンバスへ適用。既定 ON）・ステータス表示で構成する。

UI は入力とオプション指定だけを担い、実処理は Python/backend の `kasc_import.py` へ委譲する（WebView/JS 側には実装しない）。AI/API からは同じ backend を使う bridge `kascInspect`/`kascImport` が正規経路。復元対象は `xyz:`/`base:`/`wms:`/`geojson:`/`gpkg:`/`geoparquet:`/`flatgeobuf:`/`duckdb:`/`mvt:`/`3dtiles:`/`geotiff:` 等のレイヤ行、`style=` の QML、`minScale=`/`maxScale=`、`opacity=`、`where=`、`attr=`、タイトル `/` のグループ、`group:`、`theme:`、`bookmark:`、`cam:`、`terrain:`、`scene3d:`、`light:`、`legendnode:`、プロジェクトタイトルの `title:`、プロジェクトカスタム変数の `var:`。`base:` 行は正規グループ「背景図」へ集約し、タイトル由来のサブグループを保ったまま各グループを排他選択(mutually exclusive)として復元する（複数の表示候補があっても最初に読み込めた表示候補だけを ON）。レイヤタイトル中の `//` は排他グループ指定として扱い、同名の通常グループとは別の QGIS グループノードへ復元する（例: `A/B/レイヤ` の `B` と `A/B//レイヤ` の `B` は同居する別ノード）。`base:`/`DEM` の固定グループも regular/exclusive 種別を区別して再利用し、レイヤツリー末尾の固定順は上から `背景図` → `DEM`（末尾から見て `DEM` → `背景図`）として base/DEM グループの作成・再利用時に正規化する。ルート `DEM` グループは terrain ソース専用の特別グループで、内部の quantized-mesh は通常表示レイヤではなく地形ソースとして扱う。

`pmtiles:` 行は PMTiles v3 header の tileType/compression を先読みして Canvas と同じ分類で振り分ける。MVT アーカイブは QGIS vector tile provider ではなく GDAL/OGR PMTiles driver の通常ベクターレイヤ(タイル地物展開・EPSG:3857)として開き、`|option:ZOOM_LEVEL_AUTO=YES` を使う。`layers=` の先頭または metadata の先頭 source layer を `|layername=` で選択し、複数 source layer の1レイヤ化は未対応として警告する。raster PMTiles(PNG/JPEG/WebP)は GDAL 3.14+ の raster PMTiles driver で開き、GDAL が古い場合・AVIF raster・MLT・brotli 圧縮は未対応として明示警告する。

`Replace previous import` で前回取込分を削除する場合は、削除対象レイヤを先に開いている3Dビューとレイアウト内3Dマップの `Qgs3DMapSettings` から外し、DEM terrain の標高レイヤ参照も flat terrain へ置換する。`Qgs3DMapSettings` は2Dレイヤツリーと独立した参照を持つため、この事前解除が無いと削除済みレイヤ参照の解体時に QGIS 本体が access violation で落ちる。あわせて2Dキャンバスの実行中描画は `stopRendering` でキャンセルする。

`3dtiles:` 行は Cesium 3D Tiles なら QGIS の `cesiumtiles` プロバイダ、quantized-mesh 地形タイルなら `quantizedmesh` プロバイダで開く。provider は `provider=quantizedmesh` で明示できるほか、末尾が `layer.json` の参照は quantized-mesh と推定する。http(s) は `url=<percent-encoded>` URI、ローカルディレクトリは `tileset.json` または `layer.json` へ解決する。取り込んだ tiled scene レイヤには `QgsTiledSceneLayer3DRenderer` を明示設定し、既存または新規の QGIS 3D View で立体表示できるようにする。`cam:QGIS3D` 行は同名の 3D キャンバスがあればその注視点・距離・ピッチ・方位へ `QgsCameraPose` を適用し、無ければ 3D キャンバスを作成する。`crs=` はシーンCRSを指定する。 既存3Dキャンバスを再利用する場合は SIP 上の削除済み参照と `mapSettings()` 取得可否を確認し、close/delete 途中や未初期化の canvas へは3Dシーンを適用しない。

Import では既定で、Canvas の地形設定にある公開 DEM プリセットをレイヤツリーの `DEM` グループへ非表示 URL レイヤとして登録する。Re:Earth Terrain の2件は `layer.json` へ解決した QGIS `quantizedmesh` レイヤで、terrain elevation として使用できる。地理院 5m+10m メッシュは実際のフォールバック構成どおり DEM5A/DEM5B/DEM5C/DEM10B の4URL、地理院 1m メッシュは DEM1A の URL として登録するが、これらは地理院独自 RGB 標高 PNG であり QGIS 標準の Terrain-RGB 変換対象ではないため参考用 XYZ ラスタ扱いとし、terrain elevation へは自動使用しない。`terrain: ... | url=<quantized-mesh endpoint>` がありプリセットに無い URL は `DEM` グループへ追加登録し、`layer.json` 省略形も QGIS 用に index URL へ補正する。この登録を抑止する場合は bridge/import API の `register_dem=False` を使う。`terrain:` は単なる DEM グループ登録ではなく、3D View へ terrain generator として適用される。同じ quantized-mesh URL が DEM プリセット・`DEM` グループ・または開いている3D View の terrain elevation に既登録済みなら、重複レイヤは追加せず既存 terrain ソースを再利用する。旧形式/手書きの `3dtiles: DEM/... quantizedmesh` 行も表示レイヤではなく terrain ソースとして解釈し、terrain 行が無ければ先頭候補から合成する。 逆方向の QGIS → Canvas エクスポート/Live KASC では、ルート `DEM` グループ内の quantized-mesh を通常の `3dtiles:` 行へ出さず、quantized-mesh terrain の source endpoint/複製参照を Canvas 解釈可能な `terrain: url=`(末尾 `layer.json` を除く endpoint 形式)へ保持する。保存済み3Dビューに terrain 設定が無い場合も、DEM グループの quantized-mesh から `terrain:` 行を合成するため、非表示の DEM レイヤが layer 行として出ない場合でも endpoint 種別を往復できる。

`terrain:` 行は QGIS 3D View の `Qgs3DMapSettings` へ反映し、`generator=flat|dem|online|mesh|quantizedmesh`、DEM/quantized-mesh テレインの `elevation=` 標高レイヤ参照、`layers=` のドレープ対象レイヤ一覧、垂直誇張・オフセット・解像度・スカート・テクスチャ・地形誤差を復元する。quantized-mesh は `3dtiles: ... | provider=quantizedmesh`（または末尾 `layer.json`）で取り込み、`terrain: ... | generator=quantizedmesh | elevation=<レイヤ名> | layers=<2Dレイヤ一覧>` とすると、QGIS でラスタ/2Dベクターをその地形面へドレープできる。`elevation=` 省略時は `url=` 一致を優先し、無ければプリセット以外の取込済み quantizedmesh が1枚だけならそれを自動選択、それも無ければ Canvas 既定の Re:Earth Terrain(楕円体高/WGS84)を使う。標高レイヤを解決できない場合・無効/異種プロバイダの場合は terrain 設定自体を適用しない(layer 未設定の quantized-mesh terrain settings は QGIS 4.4 で native crash し得るため、空の generator で既存 terrain を置換しない)。`maxterrainerror` 未指定時は quantized-mesh に限り安全側既定値 50 を用いる(明示指定は尊重)。既に同一の terrain settings が適用済みなら再設定をスキップする。`scene3d: globe=on` の EPSG:4978 変更は terrain 生成より先に行う。terrain/scene3d/light/camera は開いている全ての有効な 3D View へ適用する(terrain 設定は 3D View ごとに独立しており、1ビューだけの適用では flat terrain の別ビューに地形が出ないため)。なお `DEM` グループへの登録は terrain ソースの置き場所であり、実際に地形へ使うには各 3D View の terrain 設定が必要である点に注意。`generator=` 省略で `url=` だけがある `terrain:` 行は quantized-mesh 指定とみなす。なお QGIS 4.4 では、建物・写真測量モデル等の通常の Cesium 3D Tiles メッシュ自体へ 2D レイヤを直接ドレープする API はなく、ドレープ先は terrain surface に限られる。任意メッシュへの `CLAMP_TO_3D_TILE` 相当は Canvas(Cesium) 側では可能でも QGIS 側では未対応である。`scene3d:` は背景色・スカイボックス・EDL・SSAO・影、`light:` は平行光源の方向・強度・色へ変換する。`legendnode:` は凡例ノードの表示順・ユーザー表示名・凡例タイトルを `QgsMapLayerLegendUtils` 経由で復元する。

`style=` で参照される `.qml` は可能な限り `QgsMapLayer.loadNamedStyle(..., categories=AllStyleCategories)` で適用し、シンボロジだけでなくラベリング・3Dシンボロジ・フォーム/フィールド設定・属性テーブル設定・カスタムプロパティ・地図チップ・時間/標高設定・条件付きスタイルを含むエクスポート済み QML 設定をラウンドトリップさせる。`.qml` 内のローカルシンボル画像参照は canvas_data/ 内の複製ファイルへ解決し、http(s) 参照はそのまま使う。`.qml` が欠損・非対応カテゴリの場合は警告に記録し、可能な範囲だけを適用する。未対応オプションは応答の `skipped`/`warnings` に列挙する。

`plugin:`/`info:`/`legend:`/`default_style:`/`live:`/`background:`/`searchtab:` 等の QGIS 属性へ対応しないメタ行は、import 時に `kasc/meta`（プロジェクト customProperty）へ元の行文字列を `meta_lines` として保持し、再エクスポート（`kasugaiExport`）と `/live/kasc` の両方で `_preserved_kasc_meta_lines` が行単位で再送出する。`terrain:`/`scene3d:`/`light:`/`cam:`/`theme:`/`group:`/`legendnode:`/`bookmark:`/`fly_geojson:` は QGIS 状態から再導出されるため対象外で、既に出力済みの行（同一行文字列・同名 `plugin:` 行）は重複送出しない。`/live/kasc` は自前出力の `live:`/`title:` を追加で除外する。

### 出力フォルダ構成

```
<out_dir>/                    # 既定: <ドキュメント>/kasugai_canvas_qgis
                              # qgis-native/link 参照時は保存済み .qgs の隣が既定
├─ kasugai_canvas.kasc        # インスペクタ設定(外部プロジェクト登録対象)
├─ project.json               # {"title": ...}
├─ index.html + <engine>.html # 起動ランチャ(emit_launchers 時)
├─ bookmarks.xml              # qgis_bookmarks 形式(emit_bookmarks 時)
├─ ui.config.sample.json      # 任意: Export時に配置する UI 設定サンプル
├─ AGENTS.md                  # 任意: Export時に配置する AI 開発ワークスペース指示書
├─ .agents/                   # 任意: Export時に配置する AI 開発スキル
   ├─ manifest.json           # テンプレートの file list
   └─ skills/                 # canvas-plugin-development / verification / distribution
└─ canvas_data/
   ├─ *.geojson               # geojson モード変換 / 変換失敗時の最終フォールバック(EPSG:4326)
   ├─ *.fgb                   # recommended 変換 / ネイティブ参照の FGB(複製)
   ├─ *.gpkg                  # ネイティブ参照の GPKG(複製)
   ├─ *.parquet               # ネイティブ参照の Parquet(複製) / FGB ドライバ無し時の変換先
   ├─ *.shp + sidecars        # ネイティブ参照(.dbf/.shx/.prj 等を一式複製)
   ├─ *.csv / *.tsv           # duckdb: 参照の区切りテキスト(複製)
   ├─ *.gpx/.kml/.topojson 等 # その他ネイティブ参照の複製(_NATIVE_KINDS)
   ├─ *.tif / *.tiff          # geotiff: 行のローカル GeoTIFF/COG(複製)
   ├─ *.png                   # image: 行のラスタ焼き付け PNG(非 GeoTIFF・再現不能レンダラ)
   ├─ <dir>/                  # ローカル 3D Tiles / ローカル XYZ タイルの複製(1GiB 上限)
   ├─ <slug>_xyz/             # 大規模・複雑スタイルのベクター焼き付け XYZ({z}/{x}/{y}.png + index.html、§5)
   ├─ anim3d_*.geojson        # 3D ビューアニメーションのカメラ軌道(fly_geojson: 行)
   ├─ atlas_*.geojson         # アトラス巡回パス(fly_geojson: 行)
   ├─ *.qml                   # 各ベクターの QGIS スタイル(<slug>__<theme>.qml = テーマ別名付きスタイル)
   ├─ *.svg / *.png 等        # .qml が参照するシンボル画像(QGIS 内蔵SVG・ローカル画像の複製)
   ├─ plugins/README.md       # ユーザー作成プラグインの推奨配置の説明
   └─ custom-layer.js         # site= 出力時の custom-layer プラグイン JS(§3)
```

AI 開発ワークスペース（`AGENTS.md`+`.agents/skills/`）は、Web タブの
**AI workspace** チェック（QSettings `kasugai_developer_workspace`、既定 ON。
bridge では `emit_developer_workspace` で呼出し上書き）が有効なら Export 時点で
即時配置する。正本は Canvas 側 `web/developer-workspace/` で、インストール済み/
開発用 Canvas のテンプレートを優先し、無ければプラグイン同梱
`bin/canvas-developer-workspace.zip` を使う。ホスト版配布は追加 fallback である。コピーはテンプレート状態の sha256
を使い、ユーザーが編集・削除したファイルを保護しながら未編集ファイルだけを
テンプレート更新へ追従させる。`ui.config.sample.json` もランチャー出力時の
Export で未存在の場合だけ配置する。取得に失敗しても Export 自体は成功させ、
`warnings` に残す。失敗時・再取得時の fallback として、ランチャー `index.html`
にはエンジン取得と AGENTS 取得の2つのボタンを用意し、管理者向け節には
`ui.config.sample.json` 取得ボタンも残す。これらのボタンは同梱
`canvas-server.exe` 経由で `POST /api/setup-engine` /
`POST /api/setup-developer-workspace` / `POST /api/setup-ui-config` を呼ぶ。
小型アセットは canvas-server.exe 埋め込みフォールバックもあり、CDN 未同期・
オフライン・到達不能でも workspace/UI 設定サンプルは後取得できる。canvas-server
経由の手動リンクも `GET /api/.../download` を使う（通常の静的 HTTP 配信では
CDN リンク）。AI workspace の ZIP 展開は `AGENTS.md`・`.agents/`・
`canvas_data/plugins/README.md` のホワイトリスト限定で、既存ファイルは上書きしない。
`ui.config.sample.json` も既存時は上書きしない。Export 時に配置済みなら、生成 ZIP
には有効時は通常ファイルとして同梱される。OFF 時は即時配置と ZIP 同梱だけを
抑制し、`index.html` の AGENTS 後取得ボタンは残す。新規 ZIP からは
`AGENTS.md`/`.agents/`/テンプレート由来の
`canvas_data/plugins/README.md` を除くが、既に出力先にあるファイル自体は削除しない。
GIS データとスタイルの正本は QGIS プロジェクトなので、AI には生成物の直接編集ではなく
`canvas_data/plugins/` でのプラグイン開発を指示させる構成である。

エンジン配布は Web タブの **Engine distribution (canvas-engine.zip)**
チェック（QSettings `kasugai_engine_distribution`、既定 ON。bridge では
`emit_engine_distribution` で呼出し上書き）で制御する。有効なら Export 時点で
エンジン本体（`cesium/`・`maplibre/`・`openlayers/`・`leaflet/`・`gsimaps/`・
`navara/`・`shared/` と service-worker/favicon 補助ファイル）を即時配置し、
後続 ZIP へ含める。取得元はローカル Canvas `web/`・ローカル `canvas-engine.zip`
を優先し、無ければホスト版 `canvas-engine.zip` から取得する。Export 側の root
`index.html` はプロジェクトランチャー専用なので、engine ZIP/web/ に入っている
エンジン単独利用向け portal の root `index.html` は Export 配置へ展開しない。
取得失敗時は Export を成功扱いのまま `warnings` に記録し、`index.html` と
`<engine>.html` の両方に canvas-server `/api/setup-engine` を呼ぶ後取得ボタンと
手動 ZIP リンクを残す。OFF 時は即時配置と ZIP 同梱を抑制するが、
`index.html` にはエンジン個別ではなく `canvas-engine.zip` 一括の後取得ボタンを残す。
個別 `<engine>.html` の setup 節だけは省略する。既存ファイルは削除せず、配置済み
エンジンのローカル再生と CDN ホスト版エンジンへのリンクは残る。つまりエンジン
再生を禁止するスイッチではなく、配布・同梱を制御するスイッチである。
`web/developer-workspace/` は engine ZIP に含めず、AI workspace は独立した
チェック/API で配布する。

qgis-native（内部値 `qgis`）では上記のうち原本参照できるローカルデータは
canvas_data/ へ複製せず、`.kasc` から見た `../…` を含む相対パスで参照する。
このため出力フォルダは「配布パッケージ」ではなく「QGIS プロジェクトのビュー定義」
として振る舞い、フォルダ単体の移動・配布では原本参照が解決できない。

起動 HTML（`index.html`・`<engine>.html`）は `?kasc=<.kasc URL>` 付きで対応
エンジンへ転送し、エンジン本体を `./ ../ ../../ /` の順に自動探索
（`CANVAS_BASE` で差し替え可。エンジン未検出時は `HOSTED_BASE` のホスト版
エンジンへ誘導）。

### .kasc 行の生成規則

| QGIS 側 | .kasc 行 | 備考 |
|---|---|---|
| GPKG ソース(地理座標系) | `gpkg: グループ/名 | canvas_data/x.gpkg | on | table=<表> | style=canvas_data/x.qml` | ファイルを canvas_data/ へ複製。複数テーブルは1ファイルを共有 |
| GeoJSON/Parquet/FGB ソース | `geojson:` / `geoparquet:` / `flatgeobuf:` 参照行 | ローカルは複製、http(s) は URL をそのまま記述 |
| CSV/TSV(delimitedtext・ogr) | `duckdb: 名 | canvas_data/x.csv | on | format=csv | lon=<列> | lat=<列>` | ジオメトリ列は `geom=`。delimitedtext は URI の xField/yField/wktField を引き継ぎ、ogr CSV はヘッダから推定。delimitedtext で非地理座標系の場合は FlatGeobuf 変換(フォールバック時 GeoJSON) |
| フィルタ(subsetString)付き GPKG | `gpkg: … | where=<フィルタ>` | ネイティブ参照のままフィルタ維持(SQL 評価) |
| フィルタ付き GeoJSON/FGB・URL Parquet | `geojson:`/`flatgeobuf:`/`geoparquet:` … `| where=<フィルタ>` | Canvas 側 where-eval.js のクライアント評価(OGR SQL WHERE句準拠・`||` 連結対応)。評価器が扱えない式(単独 `|`・`%` 等)は FlatGeobuf 変換でフィルタを地物へ焼き込む(フォールバック時 GeoJSON) |
| フィルタ付き Parquet(ローカル) | `duckdb: 名 | canvas_data/x.parquet | on | format=parquet | where=<フィルタ>` | duckdb: へ切替えて SQL 評価 |
| 3D Tiles レイヤ(QgsTiledSceneLayer) | `3dtiles: グループ/名 | <tileset.json URL or canvas_data/x/tileset.json> | on` | http(s) は URL 参照、ローカルはディレクトリごと canvas_data/ へ複製(1GiB 上限・超過は skipped)。例外としてルート `DEM` グループ内の quantized-mesh は terrain ソース専用のため `3dtiles:` 行へ出さず、後述の `terrain:` 行へ集約する |
| XYZ タイルラスタ | `xyz:` 行。表示中の**最下段**のみ `base:` 行（既定ベースマップとして既定群の先頭に置く）。「背景図」「ベースマップ」「basemap」名のグループ内にある XYZ は位置・表示状態に関わらず全て `base:` 行（ベースマップ候補）として登録し、グループ名はタイトルから外す（配下のサブグループは残し、Canvas のベースマップ選択でグループ化表示される）。非表示の候補は `| off` 付きで出力。グループ名は XYZ タブの Basemap Groups（QSettings `kasugai_basemap_groups`・カンマ区切り、§5）で追加可能 | zmin/zmax → minZoom=/maxZoom=。不透明度は opacity=、限定範囲は bbox=西経,南緯,東経,北緯。縮尺表示は minScale=/maxScale= |
| XYZ ローカルテンプレート | `xyz:` 行(canvas_data/<dir>/{z}/{x}/{y}.png) | `file:///…/{z}/{x}/{y}.png` はタイルツリーごと canvas_data/ へ複製(1GiB 上限・超過は skipped) |
| WMS/WMTS ラスタ(type=xyz 以外) | `wms:`/`wmts: グループ/名 | <エンドポイントURL> | on | layers= or layer=, styles=/style=, format=` | QGIS の WMS 接続 URI から url=/layers=/styles=/format= を抽出。Canvas 側が GetMap/GetTile を 256px タイルへ分解して要求。Lizmap/QGIS Server の URL では CORS 非対応でも Canvas ローカルアプリの /api/fetch 経由で表示できるよう既定 `proxy=on` を付け、import 済み行の `proxy=off` 等は customProperty 側を優先する |
| その他ベクター(SHP/PostGIS/WFS/メモリ等)・非地理座標系 | FlatGeobuf(EPSG:4326・空間インデックス付き)へ変換して canvas_data/ へ `flatgeobuf:` 行 | ドライバ非搭載時は Parquet、変換失敗時は GeoJSON へフォールバック。再投影は warnings に記録 |
| 属性テーブルのみ(NoGeometry)・ローカルラスタ・ベクタータイル・メッシュ・点群・アノテーション等 | 出力せず `skipped` に種別/理由付きで記録 | |
| 非表示レイヤ | `hidden_as_off=True` またはマップテーマ存在時に `| off` 付きで出力。`visible_data_only=True`（QSettings `kasugai_visible_data_only`、既定 ON）ではレイヤ行を一切出力せず skipped（背景図グループの `base:` 候補のみ従来通り出力・高速化）。`visible_data_only=False` で `| off` 行として全データを変換・複製する従来動作 | 既定(visible_only=True)では除外 |
| キャンバス | `cam:` 行(中心座標+概算高度+回転) | |
| 保存済み3Dビュー(ローカル/グローブ) | `cam:QGIS3D <名>|lat|lon|h=|p=|d=` 行(注視点+dist/pitch/yaw→ENUオフセットでカメラ位置逆算: 高さ=dist·cos(pitch)・水平=dist·sin(pitch)・視線方位=360-yaw・p=pitch-90) + `terrain:` 行(`generator=`/DEM参照レイヤ/`layers=`ドレープ/垂直誇張/オフセット/解像度/スカート/陰影等) + `scene3d:` 行(背景色/スカイボックス/影/SSAO/EDL・グローブは globe=on) + `light:` 行(平行光源の方位・仰角・強度・色) | 3Dビューが存在する場合のみ出力。`terrain:` の `layers=` は3Dシーンへドレープする2Dレイヤのタイトル一覧、DEM/quantized-mesh テレインの `elevation=` は標高レイヤのタイトル(いずれも `%` エンコード)、`url=` は末尾 `layer.json` を除いた quantized-mesh endpoint。シーンCRSはビューごとの `<qgis3d><crs>` を解決し、地心系(QGIS4グローブ・EPSG:4978等)はECEF→測地変換で対応。既定値相当の項目は省略。3Dビューが無い/terrain 未設定でも、ルート `DEM` グループに quantized-mesh があれば terrain ソース専用グループから `terrain:` 行を合成する |
| 3Dビューのアニメーション(`<animation3d>`キーフレーム) | `fly_geojson: QGIS3D <名> | canvas_data/anim3d_<slug>.geojson | speed=<m/s> | view=camera | step=<m>` 行 + カメラ軌道の LineString GeoJSON | 各キーフレーム(注視点+dist/pitch/yaw+時刻)のカメラ位置を計算してカメラ軌道にする。speed=軌道3D総延長÷アニメ時間。キーフレーム2個未満は出力しない |
| ベクターの3Dレンダラ(立ち上げ) | ベクター行へ `| extrude=<m>`(立ち上げ高さ)・`| z=<m>`(基準高さオフセット) を付与 | QgsVectorLayer3DRenderer のポリゴン/ラインシンボル。Canvas(Cesium)側で polygon の height/extrudedHeight へ反映 |
| ブックマーク | `bookmarks.xml`(qgis_bookmarks形式・EPSG:4326正規化) + `bookmark:` 行(プロジェクト+アプリケーション両方) | `emit_bookmarks=False` で抑制。Canvas 側が XML を読み込みカメラプリセットへ展開する |
| プロジェクトタイトル | `title: <タイトル>` 行(ヘッダ部) | `QgsProject.title()` を優先し、未設定時はプロジェクトファイル名。Canvas のパネル/ブラウザタブ表示名になり、KASC Import ではプロジェクトタイトル未設定時のみ `QgsProject.setTitle()` へ書き戻す |
| プロジェクトカスタム変数 | `var: <名前> \| <値>` 行(ヘッダ部・名順) | Canvas では QML 式の `@<名前>`・`var('<名前>')` として解決。KASC Import では QgsProject customVariables へ書き戻す(既存変数は残し同名のみ上書き)。値に `\|` を含められる |
| アトラス有効な印刷レイアウト | `fly_geojson: Atlas: <レイアウト名> | canvas_data/atlas_<slug>.geojson | speed= | pitch=-85 | height=0 | view=camera | step=` 行 | `emit_atlas=False` で抑制(v4.8.0〜)。各アトラスページの表示範囲(参照地図 extent)を巡回するプレゼン用フライパス。座標Z値にページを収めるカメラ高(楕円体高)を焼き込み、`properties.heightReference="MSL"` で地形加算を抑止、ページ名一覧は `properties.pages` へ。地図回転付きは warnings に記録のみ |

その他: `attr=` に QGIS レイヤの出典(attribution)を引き継ぐ。
`where=` は行の**最終オプション**で、値は改行までが式
(`||` 連結・`'a|b'` リテラル等の `|` を含んでよい)。
where-eval.js は `||` 連結に対応済み(単独 `|`・`%` は非対応)。
`off` や他の `key=value` は `where=` より前に置く。
`view:` の `;where=` は行内トークンのため対象外(値に `|` は書けない)。
全レイヤ行で `minScale=`/`maxScale=` に QGIS の「縮尺による表示」
(minimumScale=引き側限界・maximumScale=寄り側限界)を出力する。
Canvas 側は同じ範囲で表示/非表示を切り替える。
`.qml` のフィールド設定は Canvas 側の属性表示へも反映される。`configurationFlags` の `HideFromWms`/`HideFromWfs`（旧 `<excludeAttributesWMS/WFS>` を含む）は、クリック地物識別(WMS 相当)・属性テーブル/データ公開面(WFS 相当)でそれぞれ列を除外し、aliases・列順・hidden・previewExpression・mapTip と併用される。
`.qml` 書き出し後、シンボルレイヤが参照する画像(SvgMarker/RasterMarker/
SVGFill/RasterFill 等の `name`/`imageFile`/`svgFile`/`file`)を実ファイルへ
解決して canvas_data/ へ複製し、.qml 内の参照を canvas_data/ 内のファイル名へ書き換える
(QGIS 内蔵SVGの `transport/…` 等の相対名は `QgsApplication.svgPaths()` で
解決。http(s)/data/base64: 参照はそのまま維持。解決不能は warnings 記録)。
`sql:` 行は QGIS 側に対応する任意クエリソースが無いため出力しない
（クエリ系は `duckdb:` の宣言的オプションで網羅する）。

### ベクター出力形式（qgis-native / native / recommended / geojson）

ベクターレイヤの出力方針を切り替える「推奨形式スイッチ」
（QSettings `kasugai_vector_format`、既定 `native`）。
切替は4経路あり、パネル/設定ダイアログは永続設定を読み書きし、
URL/bridge は当該エクスポートだけの一時上書き（いずれも相互に同期）:

- パネルの **Format:** コンボ
  （`qgis-native (relative refs, no copy)` / `native (copy files as-is)` / `recommended (convert to FlatGeobuf)` / `geojson (convert for WebGIS interop)`）— 永続
- 設定ダイアログの **Vector Export Format** コンボ — 永続
- `GET /kasugai?fmt=recommended|native|qgis|geojson` — そのリクエストのみ上書き
  （応答 JSON に `vector_format` を含む）
- bridge `kasugaiExport(vector_format='recommended'|'native'|'qgis'|'geojson')` — 呼出しのみ上書き

既定出力先は `output_dir` / QSettings `kasugai_output_path` の明示指定が常に優先される。未指定時は **qgis-native のみ**保存済みプロジェクトファイルの隣を既定とし、`native` / `recommended` / `geojson` は Canvas インストール先の `QGIS_projects/<project>`（Canvas 未検出なら `<Documents>/kasugai_canvas_qgis`）を既定とする。`link_files=True` は後方互換用の明示 API オプションであり、指定した場合のみ従来どおりプロジェクトファイルの隣を既定化する。

| モード | ベクターの扱い |
|---|---|
| `qgis-native`（内部値 `qgis`） | 完全ネイティブ参照。保存済み `.qgs` プロジェクトがある場合は出力先既定をプロジェクトファイルと同じ階層に切替え、参照可能なローカルベクター/GeoTIFF/3D Tiles/ローカル XYZ タイルを複写せず、`.kasc` からの深さ制限なし相対パスで参照する。別ドライブや UNC 等で相対化できない場合のみ `file:` URL へフォールバック。元データと同じ場所にある `.qml` 側車スタイルも直接参照できる場合は canvas_data/ へ複写しない。ローカル Canvas アプリ（`dir` メタ付き外部プロジェクト + `/api/local-file` 解決）での再生を前提とし、静的ホスティングや ZIP 配布では原本参照は再生できない。変換が必要な形式・メモリ/DB/WFS・ラスタ焼き付け PNG・シンボル画像等は従来どおり canvas_data/ へ置く |
| `native`（既定） | 読めるソースはそのまま参照（`gpkg:`/`geojson:`/`shp:`/`wfs:`/`duckdb:`/`flatgeobuf:`/`geoparquet:` 行）。ローカル原本は canvas_data/ へ複製し、非ネイティブ形式のみ変換（上表のフォールバック） |
| `recommended` | FlatGeobuf/GeoParquet 以外の全ソースを FlatGeobuf（EPSG:4326・空間インデックス付き）へ変換し canvas_data/ へ `flatgeobuf:` 行で配置。既に FlatGeobuf/GeoParquet のソースは参照を維持（`flatgeobuf:`/`geoparquet:`/`duckdb:+format=parquet` 行）。subsetString・fields/where/limit は変換データへ焼き込み。Canvas 側では `bbox=auto` の範囲読みが効く（`flatgeobuf:` は空間インデックス+Range、`geoparquet:` は covering.bbox 列または行グループ geospatial statistics による部分読み。いずれも無いファイルは全件へフォールバック） |
| `geojson`（WEB連携） | 全ベクター（FlatGeobuf/GeoParquet ソース含む・WFS/メモリ等も）を GeoJSON（EPSG:4326）へ変換し canvas_data/ へ `geojson:` 行で配置。canvas_data/ がオープン標準の GeoJSON のみになるため、KASUGAI Canvas 以外の WebGIS・GIS ツールでもそのまま読み込める相互運用向けモード |

変換ドライバは FlatGeobuf が第1候補（非搭載環境は Parquet）で、
変換失敗時は GeoJSON(EPSG:4326) へフォールバックする（native モードの非ネイティブ変換と同じ経路）。
`geojson` モードは GeoJSON 固定（ドライバ切替なし）。

### 非表示レイヤの出力省略（表示中のみ変換）

非表示レイヤ（`hidden_as_off=True` またはマップテーマ存在時に
`| off` で出力されるレイヤ）を .kasc のレイヤ行へ一切出力しない
高速化スイッチ（QSettings `kasugai_visible_data_only`、既定 ON）。
Canvas のレイヤ一覧に非表示レイヤが並ばず、データ変換・
canvas_data/ へのコピー・スタイル書き出しのコストも掛からない。
背景図グループ内の XYZ タイルなど `base:` 候補のみ従来通り
`| off` 付きで出力する（ベースマップ選択の候補）。スキップされた
レイヤは Canvas で表示に切り替えられない（`skipped` に理由付きで
記録）。`theme:` 行は実際に出力されたレイヤのみを対象とする。
OFF で従来通り非表示レイヤも `| off` 行として全データを変換・
複製する（プロジェクトの丸ごと引越し用途）。

切替経路（パネル/設定ダイアログは永続設定を読み書き、
bridge/API 引数は当該エクスポートだけの一時上書き）:

- パネルの **Visible data only (faster)** チェック — 永続
- 設定ダイアログの **Vector Export Format** 内にある同名チェック — 永続
- bridge `kasugaiExport(visible_data_only=True|False)` — 呼出しのみ上書き
- `export_kasugai_project(visible_data_only=…)` — 呼出しのみ上書き

### エクスポート進捗（progress_cb）

`export_kasugai_project` / bridge `kasugaiExport` に
`progress_cb(done, total, name)` を渡すと、レイヤツリー走査の
各レイヤ処理開始時に「何件目/全何件・対象名」を通知する
（全件完了時は `(total, total, '')`）。パネルのエクスポート/
起動ボタンは QProgressDialog に「レイヤーを変換中 N/M: 名前」
とバーを表示し、Cancel 押下で `ExportCancelled` を送出して
中断できる（bridge は `code: 'cancelled'` で返す）。
`GET /kasugai` 経路は GUI を持たないため同形式の進捗を
QgsMessageLog へ記録する。

### .qml スタイル出力

スタイル（.qml）はベクターデータ形式とは**独立**で、
native/recommended/geojson のどのモードでも同じ扱い:

- 出力される全ベクターレイヤについて `layer.saveNamedStyle()` で
  `canvas_data/<slug>.qml` を書き出し、.kasc 行へ
  `| style=canvas_data/<slug>.qml` を付与する。
  ネイティブ参照行（`gpkg:`/`flatgeobuf:` 等）でも
  変換行（`flatgeobuf:`/`geojson:`）でも付き方は同じ
- .qml の中身は `<renderer-v2>`（シンボル）・
  `<labeling>`/`<text-style>`（ラベル）・時間設定等の QGIS レンダラ定義。
  Canvas 側は `qml-style.js`+`<engine>/qml-render.js` が
  これをエンジン描画へコンパイルする（データ形式ではなくスタイル再現の責務）
- ユーザー定義関数（geo_userfunc の `@qgsfunction`）を含む式属性は
  書き出し時に宣言式へ展開する（配布物を組込み関数のみにする）
- シンボル画像（SvgMarker/RasterMarker/SVGFill/RasterFill 等）の参照は
  canvas_data/ へ複製し .qml 内パスを書き換える（前述「その他」の通り）
- 差分エクスポート（`changed`）では style 変更のあったレイヤのみ
  .qml を再書き出しし、未変更レイヤは既存 .qml を再利用する

スタイルの配布経路は `.qml`+`style=` の1系統に統一
（v4.21.0 で GPKG `layer_styles` への書き込み経路
`embed_gpkg_style` は廃止）。

### KASUGAI 側への反映

起動中の KASUGAI ローカルサーバー（`KASUGAI_CANVAS_PORT`、既定 8510）が
あれば `POST /api/projects/register` で外部プロジェクト登録し、
`POST /api/command` の `switchProject` で表示を切り替える。

Canvas が使えない場合は次の順でフォールバックする
（`/kasugai`・`kasugaiExport` とも応答の `via` で供給元を返す）:

| `via` | 条件 | URL |
|---|---|---|
| `kasugai` | Canvas 稼働（or exe/関連付けで起動成功） | `http://127.0.0.1:8510/<engine>/?project=<id>` |
| `qgis-http` | Canvas 未起動だが **インストール済み** `web/` あり | `http://localhost:<port>/<engine>/?kasc=<export-data URL>` |
| `hosted` | Canvas **未インストール**（要インターネット） | `https://yamamoto-ryuzo.github.io/kasugai-canvas-web/<channel>/<engine>/?kasc=<export-data URL>` |
| `null` | いずれも不可 | 出力のみ成功 |

- `qgis-http`: geo_webview の HTTP サーバーが **エンドポイントに一致しなかった
  パスをインストール済み Canvas の `web/` 配下へ静的解決**する
  （`find_kasugai_web_dir()`）。同一オリジンのため混在コンテンツ問題なし
- `hosted`: エンジン本体は `kasugai-canvas-web`（GitHub Pages）から取得し、
  `.kasc`+`canvas_data/` は本サーバーの `/export-data/` から読む。https→localhost
  の fetch は Chrome Private Network Access 対象のため、サーバーは
  `OPTIONS` プリフライトに `Access-Control-Allow-Private-Network: true` で
  応答する。モードは設定 `kasugai_hosted_channel`
  （`stable`/`unstable`/カスタムURL、既定 `stable`）で、
  パネルの `CDN:` コンボ（stable/unstable/canvas/custom + 「カスタム（URL/FILE）」欄の実値 `kasugai_hosted_value`）または設定ダイアログから変更する
- エンジン起動HTML は `HEAD` メソッドで `<engine>/index.html` を自動探索する
  ため、サーバーは `HEAD`（静的配信のみ）にも応答する

### AI からの操作

- Live Driver の `qgis_bridge_call`（MCP/REST/JSONL）で
  `kasugaiExport` を呼ぶ — 推奨（引数制御可能・JSON 応答）
- または `GET /kasugai` を直接 HTTP で呼ぶ
- KASUGAI 側の WebView プラグイン `qgis-import`
  （kasugai_canvas `web/PLUGIN/`）の「QGISから取り込み」ボタンも
  同じ `/kasugai` を呼ぶ薄い実装

---
## §3 Layers タブ — カスタムレイヤタブとレイヤ別オプション

レイヤごとの .kasc オプションを設定するタブ。値はレイヤ customProperty へ
保存され、エクスポート時にレイヤ行の `| key=value` として出力される
（グレー表示=自動値、空欄に戻すと自動値へ復帰）。

| 列 | customProperty | .kasc 出力 |
|---|---|---|
| site | `kasugai_site` | `site=<箇所名>`（`-`/空=強制未割当。空欄＋チェックONでグループ名を自動付与） |
| order | `kasugai_order` | `order=<数値>`（同一 site 内の順序。小さいほど最前面。VIEW モードの ▲▼ ボタンで設定） |
| list | `kasugai_list` | `list=off`（レイヤ一覧から非表示・標準/カスタムとも。地図は描画） |
| opts | `kasugai_opts` | 任意の `key=value` を空白/パイプ区切りで追加（例 `opacity=0.5 heat=on`）。`legend_order=asc|desc|reverse|ラベル列挙` でカスタムタブの凡例順を変更可 |

**Custom layers tab** チェック（QSettings `kasugai_site_control`、既定 OFF）
を ON にすると、レイヤツリーのグループ名を `site=<グループ階層>` として
グループ内全レイヤへ自動付与する。`site=` 付きレイヤが1件でも出力されれば
`assets/custom-layer.js` を `canvas_data/` へ複製して
`plugin: custom-layer | name=レイヤ | url=canvas_data/custom-layer.js | before=layers-panel`
行を書く（チェックOFFでも customProperty 指定の site= だけは有効かつ
プラグイン行が出る）。`plugin:` 行には Filter タブの選択状態が
`filter_*` オプションとして付記される（§4）。

---
## §4 Filter タブ — サイト共通フィルタ

site（Layers タブの site= 解決規則と同一、グループ無しは「その他」）内の
**全ベクターレイヤへ共通の属性フィルタ（subset string）を一括適用**する。
地図表示とエクスポートデータ（subsetString は `where=` へ引き継がれる）の
両方に反映される。

- **Site:** コンボ — site 名の一覧（タブを開くたび最新化）
- **Field:** コンボ — メンバー全レイヤに共通する属性フィールドのみ列挙
  （全レイヤで数値型は `(num)` 付記）。無ければ `No common field`
- **条件行（自動切替）** — 数値型は `= != < <= > >=`＋数値入力、
  文字列型は `= !=`＋値コンボ。**Multiple selection** で
  `IN`/`NOT IN`＋値チェックリスト（全選択/全解除）へ切替
- **自動適用** — site+field+値（複数選択時はチェック1件以上）が揃った
  時点で即適用（テキスト入力は 350ms デバウンス）。0件の `IN` は
  常偽式 `1=0`、0件の `NOT IN` はフィルタ解除
- **Clear** — サイト内全レイヤの subset string を解除
- **エクスポート連携** — 選択状態は
  `kasugai_export.set_filter_panel_state()` へ随時同期され、
  `plugin: custom-layer` 行の `filter_site=`/`filter_field=`/`filter_multi`/
  `filter_op=`/`filter_value=`/`filter_values=` として出力
  （Canvas 側「フィルタ」タブの初期選択）

---
## §5 XYZ タブ — タイル焼き付け・ベースマップ

- **Vector → XYZ tile bake** — `XYZ tiles (faster display)` チェック
  （QSettings `kasugai_xyz_tiles`、既定 ON）＋ Zoom zmin/zmax
  （`kasugai_xyz_zmin`/`kasugai_xyz_zmax`、既定 1-15）: .kasc エクスポート時に
  大規模・複雑スタイルのベクターを QGIS レンダラで `<slug>_xyz/`
  へ焼き付け `xyz:` 行で出す。レイヤ customProperty `kasugai_render`
  （`xyz`=必ず / `vector`=しない / `auto`・空=自動）で個別指定可。
  Canvas 側フィルタ（`where=`）は焼き付け画像に反映されない
- **Basemap Groups** — `kasugai_basemap_groups`（カンマ区切り）で
  ベースマップ候補グループ名を追加。該当グループ内の XYZ は全て
  `base:` 行として出力
- **Standalone XYZ export** — `Export XYZ` がレイヤパネルで選択中の
  レイヤを `<出力先>/xyz_tiles/<layer>/` へ別経路で焼き付け
  （index.html ビューア付き）。`Add baked tiles to the project`（既定 ON）
  で `type=xyz` ラスタレイヤとしてプロジェクトへ追加。`📁` で
  `xyz_tiles/` を開く

---
## §6 Other タブ — テーマ・パーマリンク・共有

- **Theme** — テーマ選択コンボと `Save Theme`。`theme` パラメータは
  ナビゲーション時に適用（プロジェクト自体は変更しない）し、
  `.kasc` へ `theme:` 行として出力。未存在テーマは No Theme
  （位置のみ適用）へフォールバック
- **Permalink** — `Generate Permalink`/`URLCopy`/`Navigate`。
  パラメータは `x`/`y`/`scale`/`crs`(既定 EPSG:4326)/`rotation`/`theme`
  （`scale` 優先、`zoom` は内部推定）。`/qgis-map` は HTML を返さず
  受領記録・External Control ナビゲートの URL パス
- **Share** — `Presentation Share`（`/present` ページ + URL コピー）、
  受領履歴コンボ（最新10件、`/received`）、MAC 認証
- **/screenshot** — `w`/`h`（4096px クランプ）・`extent`/`screen`/`bbox`/
  `rot` の視聴者ズーム。`X-Map-Extent`/`X-Map-Corners` 応答ヘッダ。
  `_render_lock` 直列化・30秒タイムアウト

---
## §7 パネル下部 — External Control・設定

- `External Control` チェックが有効なら、外部から受信した URL を
  自動適用して QGIS をナビゲート（`navigate_from_http`）。
  パラメータは §6 のパーマリンク形式に準じる。ON/OFF トグルを持ち、
  受信元・実行時刻のログ記録を推奨
- 設定ダイアログ（歯車）— KASUGAI インストール先・ホスト版チャンネル・
  Basemap Groups・Vector Export Format（＋Visible data only）を管理。
  パネル側と同じ QSettings を読み書き

---
## §10 セキュリティ・運用上の注意
- デフォルトで外部アクセスを許す設計だが、公開環境ではファイアウォールやプロキシでアクセス制御を厳格に行うこと。
- `External Control` を有効にしていると任意の外部URLで QGIS の表示が書き換わるため、信頼できるネットワーク内または追加の承認フローを用いることを強く推奨。
- ログを適切に出力し、受信元IP・タイムスタンプ・実行アクションを残す運用を推奨。

---
## §11 テスト・QA 手順
自動テスト候補:
- `server_manager.py` のユニットテスト: ポート選定・バインド挙動のモックテスト。
- URL パーサ（内部形式）の単体テスト（複数フォーマットのケース）。

手動テスト手順（QGIS 実環境）:
1. QGIS を起動しプラグインをインストール。
2. `Export` で `.kasc`+`canvas_data/` を出力し、パネルの `Engine:` でエンジンを選び `▶ WebView` を押してブラウザでそのエンジンが開くことを確認（出力→ブラウザ起動まで一発。未出力時はエクスポートを促すメッセージが出る）。
3. `External Control` を ON にして、別ホスト（または同一ホスト）から `/qgis-map?x=...&y=...&scale=...` にアクセスして QGIS がジャンプすることを確認。
4. `/screenshot` でキャンバス PNG が返ることを確認。
5. `/present` ページがブラウザで開くことを確認。

テスト注意:
- CI 環境では `qgis.core` や `PyQt6` が無いため、これらをモックするかローカルでの手動確認が必要。

---
## §12 実装ファイルと責務マッピング
- `plugin.py` — メインプラグインロジック、パーマリンク/ナビゲート、パネルイベント配線。
- `panel.py` — パネル UI 実装（Web配信グループ、Canvas タブ動的生成、Layers/Filter/XYZ 各タブ、共有グループ、外部制御トグル等）。
- `panel_base.ui` — Qt Designer の UI 定義（tabWidget_main: Web/Layers/Filter/XYZ/Other + 下部 External Control）。
- `server_manager.py` — 組み込み HTTP サーバーの起動/停止・ルーティング（`/kasugai` `/export-data/` `/live/*` `/present` `/present/state` `/screenshot` `/received` `/layouts` `/layout-pdf` `/<engine>/` 等）。
- `http_server.py` — HTTP 応答の低水準送信ユーティリティ。
- `kasugai_export.py` — KASUGAI Canvas 連携（`.kasc`+`canvas_data/` 生成、XYZ 焼き付け、起動HTML生成、プロジェクト登録、コマンド送信、フォールバックURL構築）。
- `live_kasc.py` `live_sync.py` `live_mcp.py` — Live View の .kasc オンデマンド生成・編集差分検出・MCP リレー。
- `kasc_import.py` — .kasc → QGIS プロジェクト再構成（bridge `kascInspect`/`kascImport`）。
- `scale_zoom.py` — スケール/ズーム換算。
- `settings_dialog.py` — 設定ダイアログ（KASUGAI インストール先・ホスト版チャンネル・Basemap Groups・Vector Export Format）。
- `bridge.py` — AI/外部制御用ブリッジ（`kasugaiExport` 等）。

---
## §13 変更履歴の要約（V2/V3 ハイライト）
- V2.0.0: WMS サポートと外部アクセス（0.0.0.0 バインド）を追加。
- V2.6.0: 投影定義と軸順情報を生成 HTML に埋め込み、座標表示の精度向上。
- V2.8.0: External Control の自動ナビゲート追加。
- V2.10.0: Google Earth `y` トークン対応とスケール推定の改善。
- V2.12.0: テーマ対応 WMS 出力（仮想マップビュー）。
- V2.13.0: WMTS タイルエンドポイント、MapLibre 改善（pitch トグル、zoom clamp 解除）。
- V3.0.0: MapLibre WFS + QGIS スタイル注入の安定化、ベーススタイルの相対URL化、ブラシ無しポリゴンの正しい境界線表示、単位正規化（mm/pt→px）を確立。

- V3.1.0: WMTS キャッシュ導入
  - サーバ側で WMTS タイルのキャッシュを有効化しました。キャッシュは各 "identity" ごとに分離され、identity は表示中のレイヤ識別子（layer ID）と各レイヤに適用されるスタイル識別子（style ID）を決定的に組み合わせた JSON を sha1 ハッシュ化し、その先頭 12 文字（short hash）を採用して生成されます。
  - GetCapabilities の ResourceURL / ServiceMetadataURL に `?v=<identity_short>` を付与することで、クライアントが現在サーバ側で有効な identity を検出できるようにしました。
  - クライアント（MapLibre）は画面移動（moveend）時に GetCapabilities を再取得し、identity が変化していれば WMTS タイルソースのみを差し替えて新しいタイルを取得する挙動を推奨します（WFS やスタイル全体の再読み込みは不要）。
  - この仕組みにより、サーバ側で表示用レイヤやスタイルが変更された際に WMTS のみを効率的に更新・無効化でき、WFS の重複登録や全スタイル再適用に起因する副作用を避けられます。

---
## 付録: 代表的なサンプル URL
- パーマリンク（位置）:
  `http://localhost:8089/qgis-map?x=139.7594&y=35.6837&scale=1000.0`
- キャンバスPNG:
  `http://localhost:8089/screenshot`
- KASUGAI エクスポート:
  `http://localhost:8089/kasugai?engine=cesium`
