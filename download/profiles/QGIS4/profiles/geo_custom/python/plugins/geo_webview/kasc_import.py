# -*- coding: utf-8 -*-
"""KASUGAI Canvas プロジェクト(.kasc)の QGIS への逆取り込み。

`kasugai_export.py` が送出する .kasc 行形式を解析し、QGIS の
レイヤツリー・スタイル(.qml)・縮尺表示・グループ・カメラを復元する。
「既存 WebGIS(.kasc+canvas_data/) → QGIS」経路の実体で、再送出
(kasugaiExport)と組み合わせると WebGIS → Canvas の変換に使える。

- ``parse_kasc(text)`` — .kasc テキストを構造化 dict へ。
  KASUGAI Canvas 側 web/shared/kasc.js と同じ規則
  (``type: タイトル | URL | on/off | key=value | 出典``)で解釈する。
  stdlib のみで動作(pytest 対象)
- ``inspect_kasc(source)`` — パース+参照解決のみ(副作用なし・dry run)
- ``import_kasc(source, ...)`` — QGIS プロジェクトへレイヤを再構成。
  PyQGIS 依存は関数内importに閉じ込め、本モジュールは stdlib のみで
  import 可能
"""

import json
import os
import re
import tempfile
import unicodedata
import urllib.parse
import urllib.request

# doc.layers に入る行タイプ(web/shared/kasc.js と同一集合)
_LAYER_TYPES = frozenset([
    "xyz", "tile", "geojson", "layer", "geoparquet", "parquet",
    "flatgeobuf", "fgb", "gpkg", "geopackage", "csv", "tsv", "duckdb",
    "sql", "ogrsql", "wms", "wmts", "kml", "kmz", "wfs", "shp", "shapefile",
    "gpx", "topojson", "czml", "esrijson", "arcgis",
    "geojsonl", "ndjson", "jsonl", "geojsonseq", "fgseq", "geojson-seq",
    "wkt", "wkb", "igc", "polyline", "gml",
    "image", "mvt", "pmtiles", "geotiff", "tiff", "cog", "3dtiles",
    "fly_geojson", "model", "pointcloud", "ept", "copc",
])

# 解析はするが QGIS レイヤ化しないメタ行(報告用)
_META_TYPES = frozenset([
    "cam", "background", "info", "legend", "theme", "legendnode",
    "bookmark", "cloud", "plugin", "yahooappid", "title", "var", "projectvar",
    "group", "terrain", "scene3d", "light", "live",
    "default_style", "defaultstyle",
    "view", "html", "portal", "link",
])

_BOOL_RE = re.compile(r"^(on|off|true|false)$", re.IGNORECASE)
_KV_RE = re.compile(r"^([A-Za-z_][\w.-]*)\s*=\s*(.*)$")


def is_kasugai_qgis_launch(environ=None):
    """kasugai_qgis ランチャー経由の QGIS プロセスかを返す。

    現在のランチャーは明示マーカー ``KASUGAI_QGIS_LAUNCH=1`` を
    子プロセスへ設定する。従来のランチャーはロール制御用の
    ``PORTAL_USERROLE`` だけを設定していたため、後方互換の検出に使う。
    どちらも通常の QGIS 直接起動では設定されない。
    """
    env = os.environ if environ is None else environ

    def _truthy(value):
        value = str(value or "").strip().lower()
        return value not in ("", "0", "false", "no", "off")

    marker = env.get("KASUGAI_QGIS_LAUNCH")
    if marker is not None:
        return _truthy(marker)
    return bool(str(env.get("PORTAL_USERROLE", "") or "").strip())


def should_auto_backfill_dem_presets(project=None):
    """初期化完了前の自動 DEM 補完を現在プロジェクトへ行ってよいかを返す。

    QGIS をプロジェクト付きで起動した場合でも、プラグイン初期化直後の
    プロジェクトは一時的な「無題かつ空」の scratch project であることがある。
    ここへ DEM プリセットを先に追加すると、起動対象プロジェクトを開く前に
    scratch project の保存確認が出てしまう。初期化完了前の自動補完はファイルを持つ
    プロジェクト、またはユーザーが既にレイヤを入れた無題プロジェクトに限定し、
    無題かつ空の起動直後プロジェクトへは追加しない。初期化完了後に
    明示的に作成された空の新規プロジェクトは、この起動時 scratch 判定を
    適用せず補完対象にする。
    """
    if project is None:
        from qgis.core import QgsProject
        proj = QgsProject.instance()
    else:
        proj = project
    try:
        file_name = str(proj.fileName() or "").strip()
    except Exception:  # nosec B110  # 非QGISテスト double を許容
        file_name = ""
    if file_name:
        return True
    try:
        return bool(proj.mapLayers())
    except Exception:  # nosec B110  # 非QGISテスト double を許容
        return False


# http(s)/プロトコル参照とみなす接頭辞(相対解決しない)
_ABS_RE = re.compile(
    r"^(https?://|file://|/vsicurl/|data:|cloud:|localfs:|pmtiles://|"
    r"qgis-map|\\\\|[A-Za-z]:[\\/])", re.IGNORECASE)


def _split_kasc_tail(tail):
    """``|`` 分割 + ``where=`` 行末規約。

    ``where=`` は行の最終オプション(値は行末まで)なので、先頭が
    ``where=`` のフィールド以降を ``|`` で結合して1フィールドにする
    (式中に ``|`` を含んでよい)。
    """
    raw = tail.split("|")
    for i, part in enumerate(raw):
        if re.match(r"^\s*where\s*=", part, re.IGNORECASE):
            return [p.strip() for p in raw[:i]] + [
                "|".join(raw[i:]).strip()]
    return [p.strip() for p in raw]


def _classify_parts(parts, item):
    """kasc.js classifyParts 相当。

    on/off/true/false → visible、key=value → opts(キー小文字化)、
    それ以外の最初のトークン → attr(出典)、残り → opts['extra']。
    """
    item["opts"] = {}
    item["attr"] = ""
    item["visible"] = True
    for part in parts:
        if not part:
            continue
        if _BOOL_RE.match(part):
            item["visible"] = not re.match(
                r"^(off|false)$", part, re.IGNORECASE)
            continue
        kv = _KV_RE.match(part)
        if kv:
            item["opts"][kv.group(1).lower()] = kv.group(2)
            continue
        if not item["attr"]:
            item["attr"] = part
        else:
            extra = item["opts"].get("extra")
            item["opts"]["extra"] = (extra + " | " + part
                                     if extra else part)
    return item


def _parse_cam(parts):
    """cam:名|緯度|経度|h=高さ|p=ピッチ|d=方位 → dict。"""
    cam = {"name": parts[0] if parts else "",
           "latitude": _f(parts[1]) if len(parts) > 1 else None,
           "longitude": _f(parts[2]) if len(parts) > 2 else None}
    for part in parts[3:]:
        kv = _KV_RE.match(part)
        if not kv:
            continue
        key, val = kv.group(1).lower(), _f(kv.group(2))
        if key == "h":
            cam["height"] = val
        elif key == "p":
            cam["pitch"] = val
        elif key == "d":
            cam["heading"] = val
        elif key == "dist":
            cam["dist"] = val
        elif key == "crs":
            cam["crs"] = urllib.parse.unquote(kv.group(2))
    return cam


def _f(v):
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return None


def parse_kasc(text):
    """.kasc テキストを構造化 dict へ変換する(stdlib のみ)。

    戻り値: ``{layers, bases, cams, bookmarks, themes, groups,
    title, background, info, legends, live, terrain, scene3d, lights,
    default_styles, legendnodes, plugins, unsupported, meta_lines}``。

    - ``layers``/``bases`` は出現順(order)を保持
    - レイヤ行は ``{type,title,url,visible,opts,attr,line}``
    - 未対応・メタ行は ``unsupported`` へ種別付きで記録
    - ``meta_lines`` はレイヤ行/base: 以外の全行の元文字列を出現順に
      保持(再エクスポート往復用。``_store_kasc_metadata`` が
      kasc/meta へ保存する)
    """
    doc = {"layers": [], "bases": [], "cams": [], "bookmarks": [],
           "themes": [], "groups": [], "title": None,
           "background": None, "info": None, "legends": [],
           "live": None, "terrain": None, "scene3d": None,
           "lights": [], "default_styles": {}, "legendnodes": [],
           "plugins": [], "unsupported": [], "meta_lines": [],
           "project_variables": {}}
    order = 0
    for raw in str(text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        sep = line.find(":")
        if sep < 0:
            continue
        ltype = line[:sep].strip().lower()
        # encodedpolyline: は polyline: の明示別名(shared/kasc.js と同一規則)。
        # 内部型は正規形へ揃え、元の行文字列は item["line"] が保持する
        if ltype == "encodedpolyline":
            ltype = "polyline"
        # レイヤ行/base: 以外は純メタ行として元行をそのまま保持する。
        # import 時に kasc/meta へ保存し、再エクスポートで往復させる
        # (plugin:/info:/legend:/default_style:/live:/background:/
        #  searchtab: 等の QGIS 属性へ対応しない行)
        if ltype != "base" and ltype not in _LAYER_TYPES:
            doc["meta_lines"].append(line)
        parts = _split_kasc_tail(line[sep + 1:])

        if ltype == "cam":
            doc["cams"].append(_parse_cam(parts))
            continue
        if ltype == "background":
            doc["background"] = parts[0] if parts else None
            continue
        if ltype == "info":
            doc["info"] = ("|".join(parts[1:]) or parts[0]) if parts else None
            continue
        if ltype == "legend":
            doc["legends"].append({
                "title": parts[0] if len(parts) > 1 else None,
                "url": parts[1] if len(parts) > 1 else parts[0]})
            continue
        if ltype == "bookmark":
            doc["bookmarks"].append({
                "title": parts[0] if len(parts) > 1 else None,
                "url": parts[1] if len(parts) > 1 else parts[0]})
            continue
        if ltype == "theme":
            layers, styles = [], {}
            for tok in parts[1:]:
                if not tok:
                    continue
                semi = tok.find(";style=")
                if semi >= 0:
                    t = tok[:semi]
                    rel = tok[semi + len(";style="):].strip()
                    layers.append(t)
                    if t and rel:
                        styles[t.strip()] = rel
                else:
                    layers.append(tok)
            doc["themes"].append({"name": parts[0] if parts else "",
                                  "layers": layers, "styles": styles,
                                  "line": line})
            continue
        if ltype == "group":
            check = None
            for p in parts[2:]:
                m = re.match(r"^checked\s*=\s*(.+)$", p, re.IGNORECASE)
                if m:
                    check = m.group(1).strip().lower()
            doc["groups"].append({
                "path": parts[0] if parts else "",
                "collapsed": bool(
                    parts and re.match(
                        r"^(collapsed|off|false)$", parts[1] or "",
                        re.IGNORECASE)),
                "check": check, "line": line})
            continue
        if ltype == "title":
            doc["title"] = line[sep + 1:].strip() or None
            continue
        if ltype in ("var", "projectvar"):
            # var: 変数名 | 値 — QGIS プロジェクトカスタム変数。
            # 値に | を含められるため最初の区切りだけで分解する
            rest = line[sep + 1:]
            vsep = rest.find("|")
            name = (rest if vsep < 0 else rest[:vsep]).strip()
            value = "" if vsep < 0 else rest[vsep + 1:].strip()
            if name:
                doc["project_variables"][name] = value
            continue
        if ltype == "live":
            doc["live"] = {"url": parts[0] if parts else "",
                           "follow": any(
                               re.match(r"^follow$", p, re.IGNORECASE)
                               for p in parts[1:]),
                           "line": line}
            continue
        if ltype in ("terrain", "scene3d", "light"):
            item = _classify_parts(
                parts[1:], {"type": ltype,
                            "title": parts[0] if parts else "",
                            "url": "", "line": line})
            if ltype == "terrain":
                doc["terrain"] = item
            elif ltype == "scene3d":
                doc["scene3d"] = item
            else:
                doc["lights"].append(item)
            continue
        if ltype == "legendnode":
            item = {"title": parts[0] if parts else "", "opts": {},
                    "line": line}
            for kv in parts[1:]:
                m = _KV_RE.match(kv)
                if m:
                    item["opts"][m.group(1).lower()] = m.group(2)
            doc["legendnodes"].append(item)
            continue
        if ltype == "plugin":
            item = _classify_parts(
                parts[1:], {"type": ltype,
                            "title": parts[0] if parts else "",
                            "url": "", "line": line})
            doc["plugins"].append(item)
            continue
        if ltype in ("default_style", "defaultstyle"):
            if parts:
                spec = {"kind": parts[0], "values": {}}
                for kv in parts[1:]:
                    m = _KV_RE.match(kv)
                    if m:
                        spec["values"][m.group(1).lower()] = m.group(2)
                doc["default_styles"][spec["kind"]] = spec["values"]
            continue

        item = _classify_parts(
            parts[1:] if ltype in ("sql", "ogrsql") else parts[2:],
            {"type": ltype,
             "title": parts[0] if parts else "",
             "url": ("|".join(parts[1:]) if ltype in ("sql", "ogrsql")
                     else (parts[1] if len(parts) > 1 else "")),
             "line": line})
        # sql:/ogrsql: には出典スロットが無い(kasc.js と同規則。
        # クエリ断片を attr へ誤記録しない。出典は attr= オプションで指定)
        if ltype in ("sql", "ogrsql"):
            item["attr"] = ""
        item["_idx"] = order
        order += 1
        if ltype == "base":
            mode = parts[1].lower() if len(parts) > 1 else ""
            if mode in ("transparent", "none"):
                item["mode"] = mode
            doc["bases"].append(item)
            continue
        if ltype in _LAYER_TYPES:
            doc["layers"].append(item)
            continue
        # レイヤ行でも既知メタ行でもないものは unsupported へ
        item["reason"] = ("未知/メタ行タイプ" if ltype not in _META_TYPES
                          else "メタ行(QGISレイヤ化対象外)")
        doc["unsupported"].append(item)
    return doc


def _read_source(source, timeout=15):
    """.kasc を読み (text, base_dir) を返す。base は canvas_data/ 相対解決用。"""
    src = str(source or "").strip()
    if re.match(r"^https?://", src):
        req = urllib.request.Request(
            src, headers={"User-Agent": "geo_webview-kasc_import"})
        with urllib.request.urlopen(req, timeout=timeout) as r:  # nosec B310
            text = r.read().decode("utf-8", "replace")
        return text, src.rsplit("/", 1)[0] + "/"
    path = os.path.abspath(src)
    if not os.path.isfile(path):
        raise FileNotFoundError(f".kasc が見つからない: {src}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read(), os.path.dirname(path)


def resolve_ref(ref, base):
    """canvas_data/x.gpkg 等の相対参照を base(.kasc の所在)から絶対化する。

    Canvas の ``pmtiles://`` は MapLibre 由来のスキームで、アーカイブ実体は
    内側の URL/パス。QGIS/GDAL 側ではスキームを1重だけ剥がして解決する
    (``pmtiles://https://…`` だけでなく ``pmtiles://canvas_data/x.pmtiles``
    の相対ラップも .kasc 所在から解決できるようにする)。
    """
    r = str(ref or "").strip()
    if not r:
        return ""
    pm = re.match(r"^pmtiles://(.+)$", r, re.IGNORECASE)
    if pm:
        return resolve_ref(pm.group(1), base)
    if _ABS_RE.match(r):
        if r.lower().startswith("file:///"):
            return urllib.parse.unquote(r[8:])
        return r
    if base and re.match(r"^https?://", base):
        return urllib.parse.urljoin(base, r)
    # Exported .kasc paths percent-encode UTF-8 characters; decode only local
    # relative refs so remote URLs keep their URL-encoded path semantics.
    r = urllib.parse.unquote(r)
    return os.path.normpath(os.path.join(base or "", r))


def _is_remote(ref):
    return bool(re.match(r"^https?://", str(ref or "")))


def _ogr_source(ref):
    """ogr 用ソース文字列。http(s)は /vsicurl/ 経由。"""
    if _is_remote(ref):
        return "/vsicurl/" + ref
    return ref


def _read_pmtiles_header_info(ref, timeout=5):
    """PMTiles v3 header の圧縮・tileType・zoom を先頭127Bから読む。

    vector/raster の provider 振り分けと、GDAL が扱えない圧縮の明示警告に
    使う。Range 非対応サーバでも先頭だけ読んで切断すれば全件ダウンロードは
    避けられる。判定できない場合は None を返し、読み出し例外は呼び出し側へ
    回さない。
    """
    try:
        if _is_remote(ref):
            req = urllib.request.Request(
                ref, headers={
                    "User-Agent": "geo_webview-kasc_import",
                    "Range": "bytes=0-126",
                })
            urlopen = urllib.request.urlopen
            with urlopen(req, timeout=timeout) as r:  # nosec B310
                data = r.read(127)
        elif os.path.isfile(ref):
            with open(ref, "rb") as f:
                data = f.read(127)
        else:
            return None
        if len(data) >= 102 and data[:7] == b"PMTiles" and data[7] == 3:
            return {
                "internal_compression": data[97],
                "tile_compression": data[98],
                "tile_type": data[99],
                "min_zoom": data[100],
                "max_zoom": data[101],
            }
    except (OSError, urllib.error.URLError):
        return None
    return None


def _read_pmtiles_tile_type(ref, timeout=5):
    """PMTiles v3 header の tileType(byte 99)。判定不可時は None。"""
    info = _read_pmtiles_header_info(ref, timeout=timeout)
    return info.get("tile_type") if info else None


def _gdal_version_number():
    """GDAL バージョンを 3140000 形式の整数で返す。取得不可時は0。"""
    try:
        from osgeo import gdal
        candidates = [
            str(getattr(gdal, "__version__", "") or ""),
            str(gdal.VersionInfo() or ""),
        ]
        for text in candidates:
            m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
            if m:
                return (int(m.group(1)) * 1000000
                        + int(m.group(2)) * 10000
                        + int(m.group(3) or 0) * 100)
        # VersionInfo() は環境により 3130300 形式の数値文字列を返す。
        # その場合は GDAL_VERSION_NUM としてそのまま使う(3.13.3→3130300)。
        digits = re.sub(r"\D", "", candidates[-1])
        return int(digits) if len(digits) >= 7 else 0
    except Exception:  # nosec B110  # GDAL非初期化環境を許容
        return 0


def _ogr_vector_layer_names(src):
    """OGR vector dataset のサブレイヤ名一覧。失敗時は空配列。"""
    try:
        from osgeo import gdal
        ds = gdal.OpenEx(src, gdal.OF_VECTOR)
        if not ds:
            return []
        return [ds.GetLayerByIndex(i).GetName()
                for i in range(ds.GetLayerCount())]
    except Exception:  # nosec B110  # layer名列挙不可時は既定経路へ
        return []


_PMTILES_RASTER_TYPES = {2: "PNG", 3: "JPEG", 4: "WebP", 5: "AVIF"}


def _tiledscene_provider(ref, opts=None):
    """3D Tiles 行の QGIS provider キーを推定する。

    Cesium 3D Tiles は ``cesiumtiles``、quantized-mesh 地形タイルは
    ``quantizedmesh``。QGIS では両方 ``QgsTiledSceneLayer`` だが provider は
    別で、layer.json を cesiumtiles へ渡しても invalid になる(QGIS 4.4実機)。
    明示指定は ``provider=quantizedmesh`` / ``format=quantizedmesh``、
    指定がなければ末尾 ``layer.json`` を quantized-mesh とみなす。
    """
    o = opts or {}
    explicit = str(o.get("provider") or o.get("format") or "").lower()
    if explicit in ("quantizedmesh", "quantized-mesh", "qm"):
        return "quantizedmesh"
    if explicit in ("cesiumtiles", "cesium", "3dtiles"):
        return "cesiumtiles"
    path = urllib.parse.unquote(str(ref or "")).split("?", 1)[0]
    if path.rstrip("/").lower().endswith("layer.json"):
        return "quantizedmesh"
    return "cesiumtiles"


def _tiledscene_source_uri(ref, provider="cesiumtiles"):
    """3D Tiles参照を QGIS tiled-scene provider 用URIへ変換する。

    QGIS の cesiumtiles/quantizedmesh プロバイダは、ローカル索引ファイルは
    生パス、http(s) は QgsDataSourceUri 形式の ``url=<percent-encoded>`` を
    期待する。生の http(s) URL や ``tiledscene`` プロバイダキーでは
    初期化されない(QGIS 4.4 で確認)。ローカルディレクトリ指定は
    cesiumtiles なら ``tileset.json``、quantizedmesh なら ``layer.json``
    へ解決する。
    """
    r = str(ref or "").strip()
    if not r:
        return ""
    if r.lower().startswith("ion://"):
        return r
    if _is_remote(r):
        return "url=" + urllib.parse.quote(r, safe="")
    if os.path.isdir(r):
        index_name = ("layer.json" if provider == "quantizedmesh"
                      else "tileset.json")
        tileset = os.path.join(r, index_name)
        if os.path.isfile(tileset):
            return tileset
    return r


def inspect_kasc(source, timeout=15):
    """.kasc を解析し参照を解決した一覧を返す(QGIS副作用なし)。"""
    text, base = _read_source(source, timeout=timeout)
    doc = parse_kasc(text)
    counts = {}
    for it in doc["layers"] + doc["bases"]:
        counts[it["type"]] = counts.get(it["type"], 0) + 1
    return {
        "ok": True, "source": source, "base": base,
        "title": doc["title"], "counts": counts,
        "layers": [{
            "type": it["type"], "title": it["title"],
            "ref": resolve_ref(it["url"], base),
            "visible": it["visible"], "opts": it["opts"],
            "attr": it["attr"]} for it in doc["layers"]],
        "bases": [{
            "title": it["title"], "ref": resolve_ref(it["url"], base),
            "visible": it["visible"], "mode": it.get("mode")}
            for it in doc["bases"]],
        "groups": [g["path"] for g in doc["groups"]],
        "cams": doc["cams"],
        "themes": [{"name": t["name"], "layers": t["layers"]}
                   for t in doc["themes"]],
        "bookmarks": [b["url"] for b in doc["bookmarks"]],
        "project_variables": dict(doc.get("project_variables") or {}),
        "unsupported": [{"type": it["type"], "title": it["title"],
                         "reason": it.get("reason", "")}
                        for it in doc["unsupported"]],
    }


# ---------------------------------------------------------------------------
# QGIS 依存部(以下は全て関数内importに閉じ込め)
# ---------------------------------------------------------------------------

def _split_title_parts(title):
    """タイトルを ``(要素名, 直後の区切り)`` 列へ分解する。

    KASC/Canvas の排他グループ指定 ``//`` は1つの区切りとして扱い、
    通常の ``/`` と区別できるよう連続スラッシュを潰さず保持する。
    """
    raw = str(title or "")
    pieces = []
    separators = []
    pos = 0
    for match in re.finditer(r"[\\/]+", raw):
        pieces.append(raw[pos:match.start()])
        separators.append(match.group(0))
        pos = match.end()
    pieces.append(raw[pos:])
    items = []
    for i, piece in enumerate(pieces):
        name = piece.strip()
        sep = separators[i] if i < len(separators) else ""
        if name:
            items.append((name, sep))
    return items


def _title_group_specs(title):
    """タイトルのグループ階層を ``(名前, 排他フラグ)`` 列で返す。

    ``A/B//C`` では ``B`` の直後が二重スラッシュなので
    ``[(A, False), (B, True)]``。``C`` はリーフ名なので含まない。
    """
    items = _split_title_parts(title)
    return [(name, len(sep) >= 2) for name, sep in items[:-1]]


def _title_leaf(title):
    """'g1/g2/名' → リーフ名。'//' (排他グループ) も分割対象。"""
    items = _split_title_parts(title)
    if items:
        return items[-1][0]
    return str(title or "layer")


def _norm_title(s):
    """タイトル照合用の正規化(NFKC + 連続空白を1つへ)。"""
    return re.sub(r"\s+", " ",
                  unicodedata.normalize("NFKC", str(s or ""))).strip()


def _source_key(source):
    """replace 判定用の正規化キー(ローカルは絶対パスを小文字化)。"""
    src = str(source or "").strip()
    if _is_remote(src):
        return src
    return os.path.normcase(os.path.abspath(src))


def _title_groups(title):
    """'g1/g2/名' → ['g1','g2']。"""
    return [name for name, _exclusive in _title_group_specs(title)]


def _exclusive_groups(title):
    """'g1//g2/名' → 排他扱いの親グループ名一覧(//直前の末端名)。"""
    return [name for name, exclusive in _title_group_specs(title)
            if exclusive]


# ---------------------------------------------------------------------------
# ogrsql: 行 — OGR SQL SELECT を QGIS 内の GDAL で実行し memory レイヤー化。
# web/shared/qgis-ogr.js (PY_RUNNER) と同じ方針:
#   FROM 参照を Memory データソースへ積み上げ、クエリ内の 'name' を "name" へ
#   書き換えて ExecuteSQL(dialect="OGRSQL") する。結果は memory プロバイダの
#   QgsVectorLayer として返す(一時ファイルを残さない)。
# ---------------------------------------------------------------------------

# sql:/ogrsql: 行のクエリ末尾オプション(web/shared/vector-load.js SQL_TAIL_RE)
_SQL_TAIL_RE = re.compile(
    r"\|\s*(off|false|attr(?:ibution)?\s*=[^|]*|cluster\s*=\s*[a-z0-9]+|"
    r"heat(?:map)?\s*=\s*[a-z0-9]+|render\s*=\s*[a-z]+|style\s*=\s*[^|]*|"
    r"time(?:_end|_span)?\s*=\s*[^|]*)\s*$", re.IGNORECASE)

# FROM/JOIN のテーブル参照(クォート外のみ)。'name'/"name"/name + 任意で
# '.layer'/"layer"/layer を続ける('ds'.'layer' 形式)
_OGR_TABLE_RE = re.compile(
    r"(?:'([^']*)'|\"([^\"]*)\"|([A-Za-z_][\w.\-]*))"
    r"(?:\s*\.\s*(?:'([^']*)'|\"([^\"]*)\"|([A-Za-z_][\w.\-]*)))?")

_PATHISH_RE = re.compile(
    r"([/\\]|^[a-z][a-z0-9+.\-]*://|"
    r"\.(geojson|json|fgb|flatgeobuf|parquet|geoparquet|gpkg|kml|kmz|"
    r"zip|shp|dbf|csv|tsv|sqlite|db)$)", re.IGNORECASE)


def _strip_sql_tail(query):
    q = str(query or "")
    while True:
        m = _SQL_TAIL_RE.search(q)
        if not m:
            return q
        q = q[:m.start()].strip()


def _ogrsql_refs(query):
    """FROM/JOIN 参照を [(source|None, name)] で返す。
    文字列リテラル('..' / "..")内の from/join 綴りは参照とみなさない。"""
    sql = str(query)
    refs = []
    i, n = 0, len(sql)
    in_s = in_d = False
    while i < n:
        ch = sql[i]
        if in_s:
            in_s = ch != "'"
            i += 1
            continue
        if in_d:
            in_d = ch != '"'
            i += 1
            continue
        if ch == "'":
            in_s = True
            i += 1
            continue
        if ch == '"':
            in_d = True
            i += 1
            continue
        m = re.match(r"(?i)(from|join)\b", sql[i:])
        if not m:
            i += 1
            continue
        j = i + m.end()
        tm = _OGR_TABLE_RE.match(sql[j:].lstrip())
        if not tm:
            i = j
            continue
        lead = len(sql[j:]) - len(sql[j:].lstrip())
        first = tm.group(1) or tm.group(2) or tm.group(3)
        second = tm.group(4) or tm.group(5) or tm.group(6)
        if second is not None:
            refs.append((first, second))          # 'ds'.'layer'
        elif first:
            refs.append((None, first))
        i = j + lead + tm.end()
    return refs


def _fc_from_qgs_layer(lyr):
    """QgsVectorLayer → GeoJSON dict(QGIS4 互換・手動構築)。"""
    import json as _json
    from qgis.core import (QgsCoordinateReferenceSystem,
                           QgsCoordinateTransform, QgsProject)
    wgs = QgsCoordinateReferenceSystem("EPSG:4326")
    tr = None
    if lyr.crs().isValid() and lyr.crs() != wgs:
        tr = QgsCoordinateTransform(lyr.crs(), wgs, QgsProject.instance())
    fields = [f.name() for f in lyr.fields()]
    feats = []
    for f in lyr.getFeatures():
        attrs = f.attributes()
        props = {nm: (attrs[i] if i < len(attrs) else None)
                 for i, nm in enumerate(fields)}
        props = {k: (v if v is None or isinstance(v, (str, int, float, bool))
                     else str(v)) for k, v in props.items()}
        g = f.geometry()
        if g is not None and not g.isNull():
            if tr is not None:
                g.transform(tr)
            geom = _json.loads(g.asJson())
        else:
            geom = None
        feats.append({"type": "Feature", "id": f.id(),
                      "geometry": geom, "properties": props})
    return {"type": "FeatureCollection", "features": feats}


def _exec_ogrsql(query, base):
    """ogr.ExecuteSQL を実行し (field_names, features) を返す。
    features = [{wkb: bytes|None, props: {...}}]"""
    import json as _json
    from osgeo import ogr as _ogr
    from qgis.core import QgsProject
    q = _strip_sql_tail(query)
    refs = _ogrsql_refs(q)
    ds = _ogr.GetDriverByName("Memory").CreateDataSource("mem")
    missing = []
    for source, name in refs:
        lyr = None
        if source is not None:
            sds = _ogr.Open(_ogr_source(resolve_ref(source, base)))
            lyr = sds.GetLayerByName(name) if sds else None
        elif _PATHISH_RE.search(name or ""):
            sds = _ogr.Open(_ogr_source(resolve_ref(name, base)))
            lyr = sds.GetLayer(0) if sds else None
        else:
            qlyrs = QgsProject.instance().mapLayersByName(name)
            if not qlyrs:
                qlyrs = [la for la in QgsProject.instance()
                         .mapLayers().values() if la.id() == name]
            sds = (_ogr.Open(_json.dumps(_fc_from_qgs_layer(qlyrs[0])))
                   if qlyrs else None)
            lyr = sds.GetLayer(0) if sds else None
        if lyr is None:
            missing.append(name)
            continue
        ds.CopyLayer(lyr, name)
    if missing:
        raise RuntimeError(
            "ogrsql: 解決できないテーブル: " + ", ".join(missing))
    # FROM 'x' → FROM "x" ('x' 単引用はデータソース指定のため)
    sql = re.sub(
        r"\b(from|join)\s+'([^']*)'\s*\.\s*(?:'([^']*)'|\"([^\"]*)\"|"
        r"([A-Za-z_][\w.\-]*))",
        lambda m: "{0} \"{1}\"".format(
            m.group(1), m.group(3) or m.group(4) or m.group(5)),
        q, flags=re.IGNORECASE)
    sql = re.sub(r"\b(from|join)\s+'([^']*)'",
                 lambda m: "{0} \"{1}\"".format(m.group(1), m.group(2)),
                 sql, flags=re.IGNORECASE)
    rl = ds.ExecuteSQL(sql, dialect="OGRSQL")
    if rl is None:
        raise RuntimeError("ogr.ExecuteSQL が NULL を返しました")
    defn = rl.GetLayerDefn()
    fields = [defn.GetFieldDefn(i).GetName()
              for i in range(defn.GetFieldCount())]
    feats = []
    for f in rl:
        props = {fields[i]: f.GetField(i) for i in range(len(fields))}
        g = f.GetGeometryRef()
        feats.append({"wkb": bytes(g.ExportToWkb()) if g else None,
                      "props": props})
    ds.ReleaseResultSet(rl)
    return fields, feats


def _memory_layer_from_ogr(fields, feats, name):
    """OGR 結果 → memory: プロバイダの QgsVectorLayer。"""
    from qgis.core import (QgsFeature, QgsField, QgsFields, QgsGeometry,
                           QgsVectorLayer)
    from qgis.PyQt.QtCore import QVariant
    uri = "None"
    for f in feats:
        if f["wkb"]:
            g = QgsGeometry()
            g.fromWkb(f["wkb"])   # QGIS4: fromWkb はインスタンスメソッド
            t = str(g.type().name).upper()
            uri = {"POINT": "Point", "LINESTRING": "LineString",
                   "POLYGON": "Polygon", "MULTIPOINT": "MultiPoint",
                   "MULTILINESTRING": "MultiLineString",
                   "MULTIPOLYGON": "MultiPolygon"}.get(t, "None")
            break
    layer = QgsVectorLayer("{0}?crs=epsg:4326".format(uri), name, "memory")
    qfields = QgsFields()
    for k in fields:
        vals = [f["props"][k] for f in feats
                if f["props"].get(k) is not None]
        v = QVariant.Double if any(isinstance(x, float) for x in vals) else (
            QVariant.LongLong if any(
                isinstance(x, int) and not isinstance(x, bool)
                for x in vals) else QVariant.String)
        qfields.append(QgsField(k, v))
    layer.dataProvider().addAttributes(qfields)
    layer.updateFields()
    out = []
    for f in feats:
        qf = QgsFeature(layer.fields())
        if f["wkb"]:
            qg = QgsGeometry()
            qg.fromWkb(f["wkb"])
            qf.setGeometry(qg)
        qf.setAttributes([f["props"].get(k) for k in fields])
        out.append(qf)
    layer.dataProvider().addFeatures(out)
    layer.updateExtents()
    return layer


def _build_vector(item, base, warnings):
    """ベクター行 → (QgsVectorLayer, src_desc)。不可時 None。"""
    from qgis.core import QgsDataSourceUri, QgsVectorLayer
    t = item["type"]
    ref = resolve_ref(item["url"], base)
    o = item["opts"]
    leaf = _title_leaf(item["title"])
    if t == "sql":
        return None, "sql: 行は QGIS 側の対応ソースなし"
    if t == "ogrsql":
        fields, feats = _exec_ogrsql(item["url"], base)
        return _memory_layer_from_ogr(fields, feats, leaf), "ogrsql"
    src = None
    if t in ("gpkg", "geopackage"):
        src = _ogr_source(ref)
        if o.get("table"):
            src += "|layername={0}".format(o["table"])
    elif t in ("duckdb", "csv", "tsv"):
        fmt = (o.get("format") or t).lower()
        is_text = fmt in ("csv", "tsv") or \
            ref.lower().endswith((".csv", ".tsv"))
        if is_text and not _is_remote(ref):
            # ローカル CSV/TSV → delimitedtext プロバイダ
            q = {"type": "csv", "crs": "EPSG:4326",
                 "detectTypes": "yes"}
            if o.get("geom"):
                q["geomType"] = "wkt"
                q["wktField"] = o["geom"]
            elif o.get("lon") and o.get("lat"):
                q["geomType"] = "point"
                q["xField"] = o["lon"]
                q["yField"] = o["lat"]
            else:
                q["geomType"] = "none"
            if fmt == "tsv" or ref.lower().endswith(".tsv"):
                q["delimiter"] = "\t"
            src = "file:///{0}?{1}".format(
                ref.replace("\\", "/"),
                urllib.parse.urlencode(q))
        else:
            # parquet/リモートCSV → ogr(GeoParquetはGDAL3.5+)
            src = _ogr_source(ref)
            if is_text and _is_remote(ref):
                warnings.append(
                    "{0}: リモートCSVはogr経由(列解釈は限定的)".format(
                        leaf))
    elif t == "wfs":
        # QGIS WFS プロバイダURI(url=/typename=/version=/srsname=)で
        # 取り込む。OGR "WFS:"+URL 形式は providerType()=ogr になる
        # ため kasugai_export._wfs_ref が uri.param('typename') を
        # 取れず、再エクスポート時は変換フォールバックへ落ちて
        # wfs: 行として往復しない。typename= は必須
        # (typenames=/layer=/name= は Canvas 側と同じ別名)
        typename = (o.get("typename") or o.get("typenames")
                    or o.get("layer") or o.get("name"))
        if typename:
            uri = QgsDataSourceUri()
            uri.setParam("url", ref)
            uri.setParam("typename", str(typename))
            ver = str(o.get("version") or "")
            if re.match(r"\d", ver):
                uri.setParam("version", ver)
            if o.get("srsname"):
                uri.setParam("srsname", str(o["srsname"]))
            src = uri.uri()
            return QgsVectorLayer(src, leaf, "WFS"), src
        warnings.append(
            "{0}: typename= 未指定のため WFS プロバイダを使わず "
            "OGR 経由(wfs: 行としては往復しない)".format(leaf))
        src = "WFS:" + ref
    else:
        # geojson/layer/geoparquet/parquet/flatgeobuf/fgb/shp/kml/kmz/
        # fly_geojson — 全て ogr で読める
        src = _ogr_source(ref)
    if src is None:
        return None, "{0} は未対応".format(t)
    layer = QgsVectorLayer(src, leaf, "ogr")
    return layer, src


def _build_raster(item, base, warnings):
    """ラスタ/タイル行 → (QgsMapLayer, src_desc)。不可時 (None, 理由)。"""
    from qgis.core import (QgsRasterLayer, QgsVectorLayer, QgsVectorTileLayer,
                           QgsTiledSceneLayer, QgsPointCloudLayer,
                           QgsRectangle, QgsCoordinateReferenceSystem)
    t = item["type"]
    ref = resolve_ref(item["url"], base)
    o = item["opts"]
    leaf = _title_leaf(item["title"])
    enc = urllib.parse.quote(ref, safe="")
    if t in ("xyz", "tile", "base"):
        uri = "type=xyz&url={0}".format(enc)
        if o.get("minzoom") is not None:
            uri += "&zmin={0}".format(int(_f(o["minzoom"]) or 0))
        if o.get("maxzoom") is not None:
            uri += "&zmax={0}".format(int(_f(o["maxzoom"]) or 0))
        return QgsRasterLayer(uri, leaf, "wms"), uri
    if t == "wms":
        q = {"crs": "EPSG:3857",
             "format": o.get("format", "image/png"),
             "layers": o.get("layers", ""),
             "styles": o.get("styles", ""),
             "url": ref}
        if o.get("version"):
            q["version"] = o["version"]
        uri = "&".join("{0}={1}".format(k, v) for k, v in q.items())
        return QgsRasterLayer(uri, leaf, "wms"), uri
    if t == "wmts":
        q = {"crs": "EPSG:3857",
             "format": o.get("format", "image/png"),
             "layers": o.get("layer", o.get("layers", "")),
             "styles": o.get("style", o.get("styles", "")),
             "tileMatrixSet": o.get("tilematrixset", ""),
             "tileDimensions": o.get("tilesize", "256"),
             "url": ref}
        uri = "&".join("{0}={1}".format(k, v)
                       for k, v in q.items() if v != "")
        return QgsRasterLayer(uri, leaf, "wms"), uri
    if t in ("mvt", "pmtiles"):
        is_pmtiles = (t == "pmtiles"
                      or ref.lower().endswith(".pmtiles"))
        if is_pmtiles:
            # Canvas は PMTiles v3 header.tileType で MVT/ラスタを分岐する。
            # QGIS のベクタータイルプロバイダは MVT 前提なので、raster/MLT を
            # 無警告で vector tile へ入れないよう先頭127Bだけ先読みする。
            header = _read_pmtiles_header_info(ref)
            tile_type = header.get("tile_type") if header else None
            if header:
                compressions = (
                    header.get("internal_compression"),
                    header.get("tile_compression"))
                if 3 in compressions:
                    reason = (
                        "pmtiles: brotli 圧縮は Canvas では表示できるが、"
                        "QGIS/GDAL PMTiles driver は未対応")
                    warnings.append("{0}: {1}".format(leaf, reason))
                    return None, reason
                if any(c not in (0, 1, 2, 4) for c in compressions):
                    reason = (
                        "pmtiles: 未知の compression enum は QGIS/GDAL "
                        "PMTiles driver では扱えない")
                    warnings.append("{0}: {1}".format(leaf, reason))
                    return None, reason
            if tile_type in _PMTILES_RASTER_TYPES:
                fmt = _PMTILES_RASTER_TYPES[tile_type]
                if tile_type == 5:
                    reason = (
                        "pmtiles: tileType=AVIF raster は Canvas では表示できるが、"
                        "QGIS/GDAL raster PMTiles driver は PNG/JPEG/WebP のみ")
                    warnings.append("{0}: {1}".format(leaf, reason))
                    return None, reason
                if _gdal_version_number() < 3140000:
                    reason = (
                        "pmtiles: tileType={0} raster は Canvas では表示できるが、"
                        "QGIS 側読み込みには GDAL 3.14+ の raster PMTiles driver が必要"
                        .format(fmt))
                    warnings.append("{0}: {1}".format(leaf, reason))
                    return None, reason
                src = _ogr_source(ref)
                return QgsRasterLayer(src, leaf, "gdal"), src
            if tile_type == 6:
                reason = (
                    "pmtiles: tileType=MLT(MapLibre Vector Tile) は "
                    "Canvas/QGIS とも現行デコーダ未対応")
                warnings.append("{0}: {1}".format(leaf, reason))
                return None, reason
            # QGIS の vector tile provider は xyz/mbtiles 系で、PMTiles を
            # type=pmtiles では開けない(QGIS 2026-12 時点)。GDAL/OGR PMTiles
            # driver の通常ベクターレイヤとして開き、ZOOM_LEVEL_AUTO で表示
            # 範囲に応じたタイルズームを選ばせる。Canvas のタイル描画とは
            # 異なり地物ベクターになるため、複数 source layer の同居や描画
            # スタイルは近似であることを警告する。
            src = _ogr_source(ref)
            names = _ogr_vector_layer_names(src)
            layers_opt = (o.get("layers") or o.get("srclayers")
                          or o.get("sourcelayers") or "")
            requested = [
                x.strip()
                for x in str(layers_opt).split(",")
                if x.strip()]
            chosen = requested[0] if requested else (names[0] if names else "")
            if len(requested) > 1:
                warnings.append(
                    "{0}: pmtiles layers={1} は QGIS 側では先頭 {2} のみ"
                    "取込(複数 source layer の1レイヤ化は未対応)".format(
                        leaf, ",".join(requested), requested[0]))
            elif not requested and len(names) > 1:
                warnings.append(
                    "{0}: pmtiles は QGIS 側では先頭 source layer {1} のみ"
                    "取込(全 {2} layer・layers= で個別指定可)".format(
                        leaf, names[0], len(names)))
            if chosen:
                src += "|layername=" + chosen
            src += "|option:ZOOM_LEVEL_AUTO=YES"
            warnings.append(
                "{0}: pmtiles は QGIS では vector tile 描画ではなく OGR "
                "vector layer(タイル地物展開・EPSG:3857)として取込".format(
                    leaf))
            return QgsVectorLayer(src, leaf, "ogr"), src
        ptype = "xyz"
        uri = "type={0}&url={1}".format(ptype, enc)
        if o.get("minzoom") is not None:
            uri += "&zmin={0}".format(int(_f(o["minzoom"]) or 0))
        if o.get("maxzoom") is not None:
            uri += "&zmax={0}".format(int(_f(o["maxzoom"]) or 0))
        return QgsVectorTileLayer(uri, leaf), uri
    if t == "3dtiles":
        provider = _tiledscene_provider(ref, o)
        uri = _tiledscene_source_uri(ref, provider)
        lyr = QgsTiledSceneLayer(uri, leaf, provider)
        # QgsTiledSceneLayer は生成直後 renderer3D が無く、3D View へ
        # 追加しても描画されない。GUI 追加と同じく専用 3D レンダラを
        # 付けておく(qgis._3d が無い環境では 2D  footprint のみ)。
        # quantizedmesh も同じ renderer で表示でき、terrain settings の
        # elevation layer へ指定すれば地形面として使える。
        try:
            import qgis._3d as q3d
            lyr.setRenderer3D(q3d.QgsTiledSceneLayer3DRenderer())
        except Exception as e:  # nosec B110  # 3D未搭載QGISを許容
            warnings.append(
                "{0}: 3D View レンダラ設定失敗 {1}".format(leaf, e))
        return lyr, uri
    if t in ("geotiff", "tiff", "cog"):
        src = ("/vsicurl/" + ref) if _is_remote(ref) else ref
        return QgsRasterLayer(src, leaf, "gdal"), src
    if t == "image":
        src = ref if not _is_remote(ref) else ref
        lyr = QgsRasterLayer(src, leaf, "gdal")
        bbox = o.get("bbox")
        if bbox and lyr.isValid():
            try:
                w, s, e, n = [float(v) for v in bbox.split(",")]
                lyr.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
                lyr.setExtent(QgsRectangle(w, s, e, n))
            except Exception:
                warnings.append(
                    "{0}: image: の bbox 適用に失敗".format(leaf))
        elif not bbox:
            warnings.append(
                "{0}: image: は bbox なし(位置合わせできない)".format(
                    leaf))
        return lyr, src
    if t in ("ept", "copc", "pointcloud"):
        provider = "copc" if ref.lower().endswith(".copc.laz") else "ept"
        return QgsPointCloudLayer(ref, leaf, provider), ref
    return None, "{0} は未対応のタイル/ラスタタイプ".format(t)


def _prepare_qml_for_load(qml_path, tmp_files):
    """canvas_data 相対のシンボル画像参照を絶対パスへ補正した一時QMLを返す。

    geo_webview のエクスポートは .qml と同じ canvas_data/ へ SVG/画像を
    複製し、参照をファイル名だけの相対値へ書き換える。QGIS はこの相対値を
    プロジェクト基準で解決することがあり、逆取り込み時にシンボル画像が
    外れることがある。実在する相対ファイルだけを .qml 所在基準の絶対パスへ
    置き換えた一時コピーを返し、変更対象が無ければ元パスを返す。
    """
    try:
        with open(qml_path, "r", encoding="utf-8") as f:
            xml = f.read()
    except (OSError, UnicodeError):
        return qml_path
    qml_dir = os.path.dirname(os.path.abspath(qml_path))
    pat = re.compile(
        r'(value=")([^"<>:|?*]+?\.(?:svg|png|jpe?g|gif|bmp|webp|ttf|otf))(")',
        re.IGNORECASE)

    def repl(m):
        val = m.group(2)
        if (re.match(r"^(?:https?|data|file):", val, re.I)
                or os.path.isabs(val)):
            return m.group(0)
        cand = os.path.normpath(os.path.join(qml_dir, val))
        if not os.path.isfile(cand):
            return m.group(0)
        return m.group(1) + cand.replace(os.sep, "/") + m.group(3)

    fixed = pat.sub(repl, xml)
    if fixed == xml:
        return qml_path
    fd, tmp = tempfile.mkstemp(suffix=".qml")
    os.close(fd)
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(fixed)
    tmp_files.append(tmp)
    return tmp


def _apply_common(layer, item, base, warnings, tmp_files):
    """style=/minScale=/maxScale=/opacity=/where=/attr をレイヤへ適用。"""
    o = item["opts"]
    leaf = _title_leaf(item["title"])
    attr = item.get("attr") or o.get("attr") or o.get("attribution")
    if attr:
        try:
            layer.setAttribution(attr)
        except Exception:  # nosec B110  # 設計上の許容
            pass
    # Canvas 連携メタ(site/order/list)は QGIS 本体の表示属性ではないが、
    # kasugai_export がレイヤ customProperty から再送出できるよう保持する。
    # これにより .kasc → QGIS → .kasc で custom-layer タブ構成も往復する。
    try:
        if o.get("site") is not None:
            layer.setCustomProperty("kasugai_site", o.get("site"))
        if o.get("order") is not None:
            layer.setCustomProperty("kasugai_order", o.get("order"))
        if str(o.get("list") or "").lower() == "off":
            layer.setCustomProperty("kasugai_list", "off")
    except Exception:  # nosec B110  # 設計上の許容
        pass
    if o.get("where"):
        try:
            layer.setSubsetString(o["where"])
        except Exception as e:
            warnings.append("{0}: where= 適用失敗 {1}".format(leaf, e))
    try:
        if o.get("opacity") is not None:
            layer.setOpacity(max(0.0, min(1.0, _f(o["opacity"]) or 1.0)))
    except Exception:  # nosec B110  # 設計上の許容
        pass
    try:
        lo = _f(o.get("minscale"))
        hi = _f(o.get("maxscale"))
        if lo or hi:
            layer.setScaleBasedVisibility(True)
            if lo:
                layer.setMinimumScale(lo)
            if hi:
                layer.setMaximumScale(hi)
    except Exception:  # nosec B110  # 設計上の許容
        pass
    style_ref = o.get("style")
    if style_ref:
        path = resolve_ref(style_ref, base)
        try:
            if _is_remote(path):
                local = _fetch_to_temp(path, tmp_files)
            else:
                local = path
            if local and os.path.isfile(local):
                local = _prepare_qml_for_load(local, tmp_files)
                try:
                    from qgis.core import QgsMapLayer
                    cats = getattr(
                        getattr(QgsMapLayer, "StyleCategory", QgsMapLayer),
                        "AllStyleCategories", None)
                    res = (layer.loadNamedStyle(local, cats)
                           if cats is not None
                           else layer.loadNamedStyle(local))
                except TypeError:
                    # QGIS3 の旧シグネチャとの互換
                    res = layer.loadNamedStyle(local)
                # 戻り値は版で (str,bool)/(bool,str) が揺れるため
                # bool要素を成否・str要素をメッセージとして取り出す
                ok = next(
                    (x for x in res if isinstance(x, bool)), True)
                msg = next(
                    (x for x in res if isinstance(x, str)), "")
                if not ok:
                    warnings.append(
                        "{0}: .qml 適用失敗 {1}".format(leaf, msg))
            else:
                warnings.append(
                    "{0}: .qml が見つからない: {1}".format(
                        leaf, style_ref))
        except Exception as e:
            warnings.append("{0}: style 適用失敗 {1}".format(leaf, e))
    # bbox= は Canvas 側の描画範囲制限 → QGIS のマップクリッピング
    # 領域へ変換(image: では bbox= が位置合わせ用なので除外)。
    # ただし bbox=auto|off 等の表示範囲連動クエリ指定(gpkg:/duckdb:/
    # flatgeobuf:)は範囲値ではないため対象外とする
    if (o.get("bbox") is not None and item.get("type") != "image"
            and not re.match(
                r"^(auto|on|true|view|viewport|off|none|false|static|manual)$",
                str(o["bbox"]).strip(), re.I)):
        _apply_bbox_clip(layer, o["bbox"], leaf, warnings)
    # Canvas専用オプションは QGIS 描画属性へ直接対応が無いが、
    # kasugai_opts へ保持すると再エクスポート時にそのまま復元できる。
    # 「Canvas専用(未適用)」警告も同じ一覧を使い、保持と警告でキーが
    # 乖離しないようにする。
    _canvas_only_keys = (
        "extrude", "z", "time", "time_end", "time_span",
        "heat", "cluster",
        # Cesium 3D Tiles スタイル/描画 (3dtiles: 行)
        "tilestyle", "tilecolor", "tileshow", "tilepointsize",
        "sse", "edl", "tileopts", "vectorgeojson",
        "vectorclassonly", "vectorkeeppositions", "vectorblend",
        "featureshow", "featurehide",
        # Cesium3DTileset 追加プロパティ/クリップ/フォビエイト (3dtiles: 行)
        "ionkey", "clippoly", "clipinverse", "customshader",
        "colorblend", "blendamount", "debug", "tiletime",
        "foveated", "foveatedcone", "foveatedmin", "foveateddelay",
        "pcshade",
        # deck.gl Tile3DLayer/接地 (3dtiles: 行)
        "operation", "pointcolor", "meshcolor", "loader", "deckopts",
        "ground", "zoffset",
        # Cesium entity グラフィックス (ベクター行)
        "scaledist", "transldist", "pixoffdist", "splitdir",
        "strot", "subregion",
        # クエリ系の絞り込み/取得制御
        # (gpkg:/geopackage:/duckdb:/flatgeobuf:/fgb: 行)
        "limit", "columns", "cols", "covering", "gpkgstyle",
        "proxy", "nocache", "key", "fgx", "sidecar",
        # 描画方式 (ベクター/duckdb/sql/ogrsql 行の render=primitive|entity)
        "render",
        # mvt:/pmtiles: スタイル (shared/mvt.js mvtStyle)
        "fill", "stroke", "color", "width", "radius",
        # GeoTIFF/COG ラスタレンダラ (geotiff:/tiff:/cog: 行)
        "mode", "maxsize", "maxpixels", "size", "band", "bands",
        "resample", "colormap", "pseudocolor", "ramp",
        "colormap-invert", "invert", "hillshade", "shade",
        "stretch", "min", "vmin", "max", "vmax", "nodata",
        # image:/geotiff: の4点配置
        "corners", "quad",
        # model: の配置/表示
        "h", "height", "scale", "minimumpixelsize",
        "heading", "hdeg", "d", "pitch", "p", "roll", "r",
        "modelopts", "modeloptions",
        # fly_geojson: の飛行パス設定
        "speed", "s", "step", "loop", "l", "view", "v",
        # WMS/WMTS/タイル系 (GetMap 透過・RESTfulテンプレート・
        # minzoom/maxzoom・bbox の別綴り)。
        # WMS 任意パラメータ系(bgcolor/time/elevation/exceptions/SLD/
        # FEATURE_COUNT/GetFeatureInfo 由来の querylayers・凡例画像書式)は
        # QGIS の WMS プロバイダURIへは対応キーが無い/未確認のため、
        # ここでは再送出用に保持する(dim_<名前>= は下記プレフィックス走査)
        "infoformat", "transparent", "matrixset", "matrixprefix",
        "maximumlevel", "minimumlevel", "bounds", "extent",
        "querylayers", "featurecount", "feature_count", "legendformat",
        "bgcolor", "elevation", "exceptions", "sld", "sld_body", "sldbody",
        # プラグイン向け汎用オプション(sql:/ogrsql: 末尾等。
        # filter_<名前>= は下記プレフィックス走査で別途保持)
        "legend_order",
        # Canvas 側パーサが受け付けるエイリアス名
        # (cesium/app.js・shared/mvt.js)。別名で書かれた .kasc も
        # import→再エクスポートで欠落しないよう書かれた綴りのまま保持する
        "pointsize", "vectorgj", "vectorclassificationonly",
        "vectorkeepdecodedpositions", "featurelayershow",
        "featurelayerhide", "heatmap", "timeend", "timespan",
        "circle", "linewidth", "pointradius",
        "geometry", "lng", "qml",
        # WFS GetFeature クエリ (wfs: 行。shared/vector-load.js loadWfs)
        "typename", "typenames", "name", "count", "maxfeatures",
        "paging", "startindex", "srsname", "cql_filter", "cqlfilter",
        "propertyname", "propertynames", "props", "outputformat",
        # polyline: のエンコード指定 / gml: の座標順入替
        "factor", "precision", "geometrylayout", "layout", "axisorder",
        # Leaflet 系タイル/ベクターのオプションパススルー
        # (leaflet/app.js。xyz/wms/wmts/mvt 行とベクター行)
        "tms", "zoomreverse", "detectretina", "nowrap",
        "updatewhenidle", "updatewhenzooming", "zoomoffset",
        "updateinterval", "keepbuffer", "zindex", "subdomains",
        "errortileurl", "referrerpolicy", "classname", "crossorigin",
        "interactive", "uppercase", "crs", "fillrule", "smoothfactor",
        "noclip", "renderer",
        # Leaflet markercluster サブオプション
        # (leaflet/app.js →L.MarkerClusterGroup へ受渡)
        "clusterradius", "clusterdisableat", "clustercoverage",
        "clusterzoomonclick", "clusterspiderfy", "clustersingle",
        "clusterchunked",
        # Leaflet ヒートマップ サブオプション
        # (leaflet/app.js →L.heatLayer へ受渡)
        "heatradius", "heatblur", "heatminopacity", "heatmaxzoom",
        "heatmax", "heatgradient",
        # Leaflet マーカー/イメージオーバーレイ/キャンバスレンダラ
        # (leaflet/app.js。zindexoffset/riseonhover/markeropacity は
        # L.marker、alt/erroroverlayurl は L.imageOverlay、
        # rendertolerance は renderer=canvas 時の L.canvas tolerance)
        "zindexoffset", "riseonhover", "markeropacity",
        "alt", "erroroverlayurl", "rendertolerance",
        # MapLibre ラスタ色調整 (maplibre/app.js rasterPaintOpts。
        # xyz:/wms:/wmts:/image: 行の raster-* paint へ写像。
        # bmin/bmax は brightness-min/max の別名、hue は hue-rotate の別名)
        "brightness", "brightness-min", "bmin",
        "brightness-max", "bmax", "contrast", "hue-rotate", "hue",
        "saturation", "fade-duration", "resampling",
        # MapLibre ベクター (maplibre/app.js。mlfilter= は MapLibre
        # expression の JSON 配列、mlround= は fill の角丸距離[m])
        "mlfilter", "mlround",
        # MapLibre fill-extrusion (maplibre/app.js。extrude= 時の
        # 屋根色/高さと ambient occlusion 強度・半径)
        "roofcolor", "roofheight",
        "aoground", "aogroundradius", "aowall", "aowallradius",
        # Navara ベクター (navara/app.js。fill/stroke/color 個別の
        # 不透明度とマーカー色)
        "fill_opacity", "stroke_opacity", "marker_color")
    # タイプ別の条件付き保持キー。適用・再送出済みの型では二重送出に
    # なるため対象外とし、未適用の型でのみ kasugai_opts へ保持する。
    # - layers=/srclayers=/sourcelayers= は mvt のみ
    #   (wms/wmts/pmtiles では適用済み)
    # - tilesize= は wmts 以外(wmts では tileDimensions として適用・
    #   再送出済み。xyz/base/mvt/pmtiles/wms では未適用)
    # - layer= は wmts・wfs 以外(wmts では layers として、wfs では
    #   typename= の別名として適用・再送出済み)
    # - minzoom=/maxzoom= は wms/wmts のみ(xyz/tile/base/mvt/pmtiles
    #   では zmin/zmax として適用済み)
    # - version= は wms・wfs 以外(適用・再送出済み。wfs: では
    #   GetFeature の version= として URI へ適用済み)
    # - table= は gpkg/geopackage 以外(gpkg では layername として
    #   適用・再送出済み。duckdb: でも受付)
    _itype = item.get("type")
    _conditional_keys = []
    if _itype == "mvt":
        _conditional_keys += ["layers", "srclayers", "sourcelayers"]
    if _itype != "wmts":
        _conditional_keys += ["tilesize"]
    if _itype not in ("wmts", "wfs"):
        _conditional_keys += ["layer"]
    if _itype in ("wms", "wmts"):
        _conditional_keys += ["minzoom", "maxzoom"]
    if _itype not in ("wms", "wfs"):
        _conditional_keys += ["version"]
    if _itype not in ("gpkg", "geopackage"):
        _conditional_keys += ["table"]
    _keep_keys = _canvas_only_keys + tuple(_conditional_keys)
    if _itype == "wfs":
        # wfs: 行は typename= 系(typenames=/layer=/name= の別名含む)
        # ・version=・srsname= を WFS プロバイダURIへ適用済みで、
        # 再送出は kasugai_export._wfs_ref が URI から行う。
        # 保持すると二重送出になるため対象外とする
        _keep_keys = tuple(
            k for k in _keep_keys
            if k not in ("typename", "typenames", "name", "srsname"))
    try:
        # Cesium のタイル系オプションは key === "maxZoom" のように
        # 大文字小文字を区別してパースするため、正規綴り(camelCase)で
        # 出さないと再適用されない。保持する際は正規綴りへ正規化する
        # (小文字化される opts マップ経由の他エンジンも読める)
        _canon = {"minzoom": "minZoom", "maxzoom": "maxZoom",
                  "minimumlevel": "minimumLevel",
                  "maximumlevel": "maximumLevel"}
        keep = ["{0}={1}".format(_canon.get(k, k), o[k])
                for k in _keep_keys if o.get(k) is not None]
        # sql:/ogrsql: 等の filter_<名前>= 汎用オプションと、WMS 拡張次元
        # dim_<名前>= も保持(名前は可変なので固定一覧ではなくプレフィックスで拾う)
        keep += ["{0}={1}".format(k, o[k]) for k in o
                 if k.startswith("filter_") or k.startswith("dim_")]
        if keep:
            layer.setCustomProperty("kasugai_opts", " ".join(keep))
    except Exception:  # nosec B110  # 設計上の許容
        pass
    # Canvas専用オプション(3D立上げ・時間・heat/cluster・
    # Cesium描画オプション等)は QGIS に直接対応が無い → 未適用として報告のみ
    for k in _keep_keys:
        if o.get(k) is not None:
            warnings.append(
                "{0}: {1}= はCanvas専用(未適用)".format(leaf, k))
    for k in o:
        if k.startswith("filter_") or k.startswith("dim_"):
            warnings.append(
                "{0}: {1}= はCanvas専用(未適用)".format(leaf, k))


def _apply_bbox_clip(layer, bbox, leaf, warnings):
    """bbox=minx,miny,maxx,maxy(EPSG:4326) を描画範囲制限へ変換。

    layer.setMapClippingRegion が使えるQGIS系(QGIS3)はクリッピング
    領域へ。無い系(QGIS4)はラスタなら layer.setExtent(レイヤCRSへ
    変換した矩形)へフォールバック。ベクターの範囲制限は未対応。
    """
    try:
        from qgis.core import (QgsCoordinateReferenceSystem,
                               QgsCoordinateTransform, QgsGeometry,
                               QgsProject, QgsRasterLayer,
                               QgsRectangle)
        vals = [float(v) for v in str(bbox).split(",")]
        if len(vals) != 4:
            raise ValueError("bbox は4数値(minX,minY,maxX,maxY)")
        w, s, e, n = vals
        rect = QgsRectangle(w, s, e, n)
        src = QgsCoordinateReferenceSystem("EPSG:4326")
        dst = layer.crs()
        if hasattr(layer, "setMapClippingRegion"):
            from qgis.core import QgsMapClippingRegion
            geom = QgsGeometry.fromRect(rect)
            if dst.isValid() and src != dst:
                geom.transform(QgsCoordinateTransform(
                    src, dst, QgsProject.instance()))
            try:
                layer.setMapClippingRegion(QgsMapClippingRegion(geom))
            except TypeError:
                # QGIS3の2引数(geometry, crs)版との互換
                layer.setMapClippingRegion(
                    QgsMapClippingRegion(geom, src))
        elif isinstance(layer, QgsRasterLayer):
            if dst.isValid() and src != dst:
                rect = QgsCoordinateTransform(
                    src, dst, QgsProject.instance()) \
                    .transformBoundingBox(rect)
            layer.setExtent(rect)
        else:
            warnings.append(
                "{0}: bbox= ベクターの描画範囲制限は未対応".format(
                    leaf))
    except Exception as e:
        warnings.append(
            "{0}: bbox= 適用失敗 {1}".format(leaf, e))


def _fetch_to_temp(url, tmp_files):
    """http(s)リソースを一時ファイルへ保存し、そのパスを返す。"""
    suffix = os.path.splitext(urllib.parse.urlparse(url).path)[1] or ".tmp"
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    req = urllib.request.Request(
        url, headers={"User-Agent": "geo_webview-kasc_import"})
    with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310
        with open(path, "wb") as f:
            f.write(r.read())
    tmp_files.append(path)
    return path


def _is_group_node(node):
    from qgis.core import QgsLayerTreeNode
    return node.nodeType() == QgsLayerTreeNode.NodeType.NodeGroup


def _find_group(root, path_parts):
    """ルートからパスを辿ってグループノードを探す(無ければ None)。

    要素が ``(名前, 排他フラグ)`` の場合は regular/exclusive 種別も
    一致するノードだけを辿る。文字列だけの旧形式パスは同名の先頭一致とする。
    """
    node = root
    for part in path_parts:
        exact = isinstance(part, (tuple, list)) and len(part) >= 2
        name = str((part[0] if exact else part) or "")
        if not name:
            return None
        if exact:
            found = _direct_child_group(node, name, bool(part[1]))
        else:
            found = None
            for ch in node.children():
                if _is_group_node(ch) and ch.name() == name:
                    found = ch
                    break
        if found is None:
            return None
        node = found
    return node


_TAG = "kasc_source"
_GROUP_KIND = "kasc_group_kind"

# QGIS 側で base: 候補をまとめる正規グループ名。
# kasugai_export.BASEMAP_GROUP_NAMES の内蔵名と揃え、再送出で
# ベースマップ候補として認識される名前を使う。
_BASEMAP_GROUP_NAME = "背景図"

# KASC → QGIS 取り込み時に常設する terrain ソースグループ。
# Canvas の地形設定にある公開 DEM プリセットを、QGIS でも terrain elevation
# として選択できるよう URL レイヤとして登録する。地理院標高タイルは
# quantized-mesh/Terrain-RGB ではなく地理院独自RGBのため、QGIS では
# 参考用 XYZ ラスタとして登録する(terrain elevation には自動使用しない)。
_DEM_GROUP_NAME = "DEM"

# レイヤツリー末尾の固定順(上から見て 背景図 → DEM。
# 末尾側から見ると DEM → 背景図)。DEM を通常レイヤより上へ置かない。
# 同名の通常グループと混ざらないよう、(名前, 排他フラグ) で識別する。
_BOTTOM_GROUP_ORDER = ((_BASEMAP_GROUP_NAME, True), (_DEM_GROUP_NAME, False))

_DEM_PRESET_REEARTH_ELLIPSOID = (
    "https://terrain.reearth.land/cesium-mesh/ellipsoid")
_DEM_PRESET_REEARTH_ELEVATION = (
    "https://terrain.reearth.land/cesium-mesh/elevation")
_DEM_PRESET_SPECS = [
    {"key": "reearth-ellipsoid",
     "title": "Re:Earth Terrain (楕円体高／WGS84, level 14)",
     "url": _DEM_PRESET_REEARTH_ELLIPSOID,
     "kind": "quantizedmesh", "terrain": True},
    {"key": "reearth",
     "title": "Re:Earth Terrain (標高／平均海面基準, level 14)",
     "url": _DEM_PRESET_REEARTH_ELEVATION,
     "kind": "quantizedmesh", "terrain": True},
    {"key": "gsi5m-dem5a", "preset": "gsi5m",
     "group": "地理院 5m+10mメッシュ (DEM5系+10B／標高TP基準)",
     "title": "DEM5A",
     "url": "https://cyberjapandata.gsi.go.jp/xyz/dem5a_png/{z}/{x}/{y}.png",
     "kind": "xyz", "terrain": False},
    {"key": "gsi5m-dem5b", "preset": "gsi5m",
     "group": "地理院 5m+10mメッシュ (DEM5系+10B／標高TP基準)",
     "title": "DEM5B",
     "url": "https://cyberjapandata.gsi.go.jp/xyz/dem5b_png/{z}/{x}/{y}.png",
     "kind": "xyz", "terrain": False},
    {"key": "gsi5m-dem5c", "preset": "gsi5m",
     "group": "地理院 5m+10mメッシュ (DEM5系+10B／標高TP基準)",
     "title": "DEM5C",
     "url": "https://cyberjapandata.gsi.go.jp/xyz/dem5c_png/{z}/{x}/{y}.png",
     "kind": "xyz", "terrain": False},
    {"key": "gsi5m-dem10b", "preset": "gsi5m",
     "group": "地理院 5m+10mメッシュ (DEM5系+10B／標高TP基準)",
     "title": "DEM10B",
     "url": "https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png",
     "kind": "xyz", "terrain": False},
    {"key": "gsi1m", "preset": "gsi1m",
     "title": "地理院 1mメッシュ (DEM1A／航空レーザー／標高TP基準)",
     "url": "https://cyberjapandata.gsi.go.jp/xyz/dem1a_png/{z}/{x}/{y}.png",
     "kind": "xyz", "terrain": False},
]


def _normalized_url_key(url):
    """地形/タイルURLの重複判定用正規化(percent-decode+末尾slash除去)。

    quantized-mesh では Canvas 側がディレクトリ endpoint、QGIS 側が
    ``layer.json`` index を指すことがあるため、末尾 ``layer.json`` は
    同一ソースとして canonicalize する。
    """
    value = urllib.parse.unquote(str(url or "")).strip()
    value = value.split("#", 1)[0].rstrip("/")
    split = urllib.parse.urlsplit(value)
    if split.scheme and split.netloc:
        path = split.path.rstrip("/")
        if path.lower().endswith("/layer.json"):
            path = path[:-len("/layer.json")]
        return urllib.parse.urlunsplit(
            (split.scheme, split.netloc, path, split.query, "")).lower()
    if value.lower().endswith("/layer.json"):
        value = value[:-len("/layer.json")]
    return value.lower()


def _quantizedmesh_index_ref(url):
    """quantized-mesh endpointを QGIS が開く layer.json 参照へ補正する。"""
    value = str(url or "").strip().rstrip("/")
    if not value:
        return ""
    split = urllib.parse.urlsplit(value)
    path = split.path or value
    lower_path = path.lower()
    if lower_path.endswith("/layer.json") or lower_path == "layer.json":
        return value
    if "{z}" in value.lower():
        return value
    if split.scheme and split.netloc:
        return urllib.parse.urlunsplit(
            (split.scheme, split.netloc, path + "/layer.json",
             split.query, split.fragment))
    return value + "/layer.json"


def _terrain_generator_name(opts):
    """terrain opts から generator 名を決める。

    Canvas では ``terrain: url=`` が地形 ON を意味する。generator 未指定で
    url だけある行を flat へ倒さず quantizedmesh として扱う。
    """
    generator = str((opts or {}).get("generator") or "").strip().lower()
    if generator:
        return generator
    return "quantizedmesh" if (opts or {}).get("url") else "flat"


def _is_dem_group_title(title):
    """タイトルが root 固定の ``DEM`` グループ配下かを返す。"""
    specs = _title_group_specs(title)
    return bool(specs and specs[0][0].strip().lower()
                == _DEM_GROUP_NAME.lower())


def _is_dem_terrain_item(item):
    """DEM グループ内の quantized-mesh 3dtiles 行かを返す。"""
    if str((item or {}).get("type") or "").lower() != "3dtiles":
        return False
    if not _is_dem_group_title((item or {}).get("title")):
        return False
    return _tiledscene_provider(
        (item or {}).get("url"), (item or {}).get("opts")) == "quantizedmesh"


def _dem_terrain_items(doc):
    """``.kasc`` レイヤ行のうち DEM グループ terrain ソース行を返す。"""
    return [item for item in (doc or {}).get("layers") or []
            if _is_dem_terrain_item(item)]


def _prepare_dem_terrain_rows(doc):
    """DEM グループの quantized-mesh 行を terrain ソースとして正規化する。

    QGIS の ``DEM`` グループは地形ソース専用の特別グループであり、
    quantized-mesh 行は通常の表示レイヤではなく terrain elevation の
    候補として扱う。旧形式/手書きの ``3dtiles: DEM/...`` 行だけを持つ
    .kasc でも地形が復元できるよう、terrain 行が無い場合は先頭候補
    (visible 指定があればそれを優先)から ``terrain:`` 相当を合成する。
    Canvas へ表示レイヤとして出すものではないため、DEM グループ内の
    quantized-mesh 行は常に非表示へ倒す。
    """
    items = _dem_terrain_items(doc)
    if not items:
        return 0
    chosen = next((item for item in items if item.get("visible")), items[0])
    for item in items:
        item["visible"] = False
    if not doc.get("terrain"):
        opts = {"generator": "quantizedmesh",
                "elevation": str(chosen.get("title") or "terrain")}
        url = str(chosen.get("url") or "").strip()
        if url:
            opts["url"] = url
        doc["terrain"] = {
            "type": "terrain", "title": "qgis", "url": "",
            "opts": opts,
            "line": "# synthesized terrain from DEM group"}
    return len(items)


def _set_mutually_exclusive_state(node, enabled):
    """レイヤツリーグループの排他選択状態を設定(失敗は無視)。"""
    try:
        node.setIsMutuallyExclusive(bool(enabled))
    except Exception:  # nosec B110  # QGIS版差異の許容
        pass


def _set_mutually_exclusive(node):
    """レイヤツリーグループを排他選択へ設定(失敗は無視)。"""
    _set_mutually_exclusive_state(node, True)


def _group_is_exclusive(node):
    """グループの排他選択状態を返す(取得不可なら通常扱い)。"""
    try:
        return bool(node.isMutuallyExclusive())
    except Exception:  # nosec B110  # QGIS版差異/破棄途中を許容
        return bool(getattr(node, "exclusive", False))


def _set_group_kind(node, exclusive):
    """グループの regular/exclusive 種別をカスタムプロパティへ記録する。"""
    try:
        node.setCustomProperty(
            _GROUP_KIND, "exclusive" if exclusive else "regular")
    except Exception:  # nosec B110  # QGIS版差異の許容
        pass


def _group_kind_matches(node, exclusive):
    """グループが要求された regular/exclusive 種別かを返す。

    QGIS 本体が mutually-exclusive 状態を持つ環境では実状態を優先し、
    ユーザーが後から排他設定を切り替えた場合もその状態へ従う。
    旧版等で状態取得できない場合だけ、作成時のカスタムプロパティを使う。
    """
    want = bool(exclusive)
    if hasattr(node, "isMutuallyExclusive"):
        return _group_is_exclusive(node) == want
    try:
        kind = str(node.customProperty(_GROUP_KIND) or "")
        if kind in ("regular", "exclusive"):
            return (kind == "exclusive") == want
    except Exception:  # nosec B110  # 判定不可時は通常扱いへフォールバック
        pass
    return _group_is_exclusive(node) == want


def _direct_child_group(parent, name, exclusive=None):
    """parent 直下の同名グループノードを返す。

    ``exclusive`` 指定時は regular/exclusive 種別も一致するものだけを返す。
    同名でも排他グループと通常グループは別ノードとして扱う。
    """
    try:
        children = list(parent.children())
    except Exception:  # nosec B110  # 破棄途中ノードを許容
        return None
    for child in children:
        try:
            if not (_is_group_node(child) and child.name() == name):
                continue
            if exclusive is not None and \
                    not _group_kind_matches(child, exclusive):
                continue
            return child
        except Exception:  # nosec B112  # 個別ノード破損を許容
            continue
    return None


def _move_direct_group_to_end(parent, name, exclusive=None):
    """parent 直下の指定グループを末尾へ移し、移動後ノードを返す。"""
    try:
        children = list(parent.children())
    except Exception:  # nosec B110  # 破棄途中ノードを許容
        return None
    node = None
    index = -1
    for i, child in enumerate(children):
        try:
            if not (_is_group_node(child) and child.name() == name):
                continue
            if exclusive is not None and \
                    not _group_kind_matches(child, exclusive):
                continue
            node = child
            index = i
            break
        except Exception:  # nosec B112  # 個別ノード破損を許容
            continue
    if node is None:
        return None
    if index == len(children) - 1:
        return node
    try:
        clone = node.clone()
        parent.insertChildNode(-1, clone)
        parent.removeChildNode(node)
        if exclusive is not None:
            _set_mutually_exclusive_state(clone, exclusive)
            _set_group_kind(clone, exclusive)
        return clone
    except Exception:  # nosec B110  # QGIS版差異/破棄途中の許容
        return node


def _normalize_fixed_bottom_groups(parent):
    """背景図/DEM を parent 末尾の固定順へ正規化する。

    レイヤツリーは上から下へ描画の下位側へ進むため、通常レイヤより
    下(末尾)へ ``背景図`` → ``DEM`` の順に置く。末尾側から見ると
    ユーザー指定どおり ``DEM`` → ``背景図`` である。
    """
    try:
        children = list(parent.children())
    except Exception:  # nosec B110  # 破棄途中ノードを許容
        return
    present = [
        (name, exclusive) for name, exclusive in _BOTTOM_GROUP_ORDER
        if _direct_child_group(parent, name, exclusive) is not None]
    if not present:
        return
    tail = children[len(children) - len(present):]
    tail_names = []
    for child in tail:
        try:
            tail_names.append(
                (child.name(), _group_is_exclusive(child))
                if _is_group_node(child) else (None, None))
        except Exception:  # nosec B112  # 個別ノード破損を許容
            tail_names.append((None, None))
    if tail_names == present:
        return
    for name, exclusive in present:
        _move_direct_group_to_end(parent, name, exclusive)


def _ensure_fixed_bottom_group(parent, name, tag=None, exclusive=False):
    """背景図/DEM グループを find-or-create し末尾固定順を維持する。"""
    node = _direct_child_group(parent, name, exclusive)
    if node is None:
        node = parent.addGroup(name)
        _set_group_kind(node, exclusive)
        if exclusive:
            _set_mutually_exclusive(node)
        if tag:
            try:
                node.setCustomProperty(_TAG, tag)
            except Exception:  # nosec B110  # QGIS版差異の許容
                pass
    elif exclusive:
        _set_mutually_exclusive(node)
    _normalize_fixed_bottom_groups(parent)
    return _direct_child_group(parent, name, exclusive) or node


def _ensure_basemap_group(root, subgroups=None, tag=None):
    """base: 候補用の「背景図」グループを find-or-create する。

    Canvas のベースマップ選択は排他なので、ルートの「背景図」だけでなく
    タイトル由来の配下サブグループも mutually exclusive にする。
    これにより `base: 系列/名称` のようなグループ化タイトルを保ちながら、
    どの階層の候補同士でも同時に1枚だけが選ばれる状態を再現する。
    戻り値は base レイヤを入れる末端グループ。
    """
    node = _ensure_fixed_bottom_group(
        root, _BASEMAP_GROUP_NAME, tag=tag, exclusive=True)
    _set_mutually_exclusive(node)
    for name in subgroups or []:
        node = _ensure_group(node, [name], [name], tag=tag)
        _set_mutually_exclusive(node)
    return node


def _ensure_group(root, path_parts, exclusive_names=None, tag=None):
    """グループパスを regular/exclusive を区別して find-or-create で辿る。

    同名グループでも排他グループと通常グループは Canvas 側と同じく
    別ノードとして扱う。``exclusive_names`` に含まれる階層だけを
    mutually exclusive とし、通常グループへ通常レイヤが混ざらないようにする。
    tag 指定時は「新規作成した」グループノードのみカスタム
    プロパティ _TAG=tag を付ける(replace 時の除去対象識別用。
    既存=ユーザ由来のグループは汚さない)。
    """
    node = root
    exclusive_set = set(exclusive_names or [])
    for part in path_parts:
        if isinstance(part, (tuple, list)) and len(part) >= 2:
            name = str(part[0] or "")
            exclusive = bool(part[1])
        else:
            name = str(part or "")
            exclusive = name in exclusive_set
        if not name:
            continue
        found = _direct_child_group(node, name, exclusive)
        if found is None:
            found = node.addGroup(name)
            _set_group_kind(found, exclusive)
            if exclusive:
                _set_mutually_exclusive(found)
            if tag:
                try:
                    found.setCustomProperty(_TAG, tag)
                except Exception:  # nosec B110  # QGIS版差異の許容
                    pass
        elif exclusive:
            _set_mutually_exclusive(found)
        node = found
    return node


def _stop_map_rendering(iface, warnings=None):
    if iface is None:
        return 0
    try:
        canvases = list(iface.mapCanvases())
    except Exception:
        try:
            canvases = [iface.mapCanvas()]
        except Exception:  # nosec B110  # iface無し環境を許容
            canvases = []
    stopped = 0
    for canvas in canvases:
        if canvas is None:
            continue
        try:
            drawing = (bool(canvas.isDrawing())
                       if hasattr(canvas, "isDrawing") else True)
            if drawing and hasattr(canvas, "stopRendering"):
                canvas.stopRendering()
                stopped += 1
        except Exception as e:
            if warnings is not None:
                warnings.append("地図描画停止に失敗: {0}".format(e))
    return stopped


def _remove_layers_from_3d_references(proj, iface, layers, warnings=None):
    """削除予定レイヤを live な 3D 設定から先に外す。

    Qgs3DMapSettings はレイヤ参照を独立して保持する。プロジェクトから
    削除した後に setLayers()/再描画へ進むと、破棄済み QObject への参照
    解体中に access violation になるため、削除前に参照を解消する。
    """
    doomed_ids = set()
    for layer in layers or []:
        try:
            doomed_ids.add(layer.id())
        except Exception:  # nosec B110  # 設計上の許容
            pass
    if not doomed_ids:
        return 0
    settings = []

    def _add_settings(ms):
        if ms is not None and all(ms is not x for x in settings):
            settings.append(ms)

    if iface is not None:
        try:
            canvases = iface.mapCanvases3D() if hasattr(
                iface, "mapCanvases3D") else []
            for canvas in canvases:
                try:
                    _add_settings(canvas.mapSettings())
                except Exception:  # nosec B110  # 個別view差異の許容
                    pass
        except Exception:  # nosec B110  # 3D未搭載/UI状態差異の許容
            pass
    try:
        import qgis._3d as q3d
        manager = (proj.layoutManager()
                   if hasattr(proj, "layoutManager") else None)
        layouts = manager.layouts() if manager is not None else []
        for layout in layouts:
            try:
                items = list(layout.items())
            except Exception:  # nosec B112  # 破損layoutを許容
                continue
            for item in items:
                try:
                    if isinstance(item, q3d.QgsLayoutItem3DMap):
                        _add_settings(item.mapSettings())
                except Exception:  # nosec B110  # 非3D/破損itemを許容
                    pass
    except Exception:  # nosec B110  # 3D未搭載QGISを許容
        pass

    changed = 0
    for ms in settings:
        try:
            current = list(ms.layers() or [])
            keep = []
            for layer in current:
                try:
                    if layer is not None and layer.id() in doomed_ids:
                        continue
                except Exception:  # nosec B112  # 参照破損は除去側へ
                    continue
                keep.append(layer)
            if len(keep) != len(current):
                ms.setLayers(keep)
                changed += 1
        except Exception as e:
            if warnings is not None:
                warnings.append("3Dレイヤ参照の事前解除失敗: {0}".format(e))
        try:
            ts = (ms.terrainSettings()
                  if hasattr(ms, "terrainSettings") else None)
            terrain_layer = (ts.layer() if ts is not None
                             and hasattr(ts, "layer") else None)
            if (terrain_layer is not None
                    and terrain_layer.id() in doomed_ids):
                replacement = None
                try:
                    import qgis._3d as q3d
                    replacement = _terrain_settings_object(q3d, "flat")
                except Exception:  # nosec B110  # 3D未搭載QGISを許容
                    pass
                if replacement is not None:
                    ms.setTerrainSettings(replacement)
                else:
                    ts.setLayer(None)
                changed += 1
        except Exception as e:
            if warnings is not None:
                warnings.append("3D terrain参照の事前解除失敗: {0}".format(e))
    return changed


def _remove_previous(proj, root, key, iface=None, warnings=None):
    """前回同ソースで取り込んだレイヤ/空グループを除去する。

    レイヤ側は QgsMapLayer.customProperty(_TAG)、グループ側は
    ノード customProperty(_TAG)(=作成時タグのみ)で識別する。
    マップテーマは参照切れになるだけなので残す。
    戻り値は除去したレイヤ数。
    """
    removed = 0
    doomed = []
    for lid, lyr in list(proj.mapLayers().items()):
        try:
            if lyr.customProperty(_TAG) == key:
                doomed.append((lid, lyr))
        except Exception:  # nosec B110  # 設計上の許容
            pass
    if doomed:
        _remove_layers_from_3d_references(
            proj, iface, [lyr for _lid, lyr in doomed], warnings)
        # identify ツールや属性/スタイル系ドックが削除済みの現行レイヤを
        # 参照し続けないよう、現行レイヤが削除対象なら残るレイヤへ先に移す。
        try:
            doomed_ids = {lid for lid, _lyr in doomed}
            active = iface.activeLayer() if iface is not None else None
            if active is not None and active.id() in doomed_ids:
                replacement = next(
                    (lyr for lid, lyr in proj.mapLayers().items()
                     if lid not in doomed_ids), None)
                if replacement is not None:
                    iface.setActiveLayer(replacement)
        except Exception:  # nosec B110  # 現行レイヤ未対応UIの許容
            pass
    for lid, _lyr in doomed:
        try:
            proj.removeMapLayer(lid)
            removed += 1
        except Exception:  # nosec B110  # 設計上の許容
            pass
    # 取込由来の空グループを下から順に掃除(親が先に空になるため
    # 深い側から削除できるよう再帰的に処理)

    def _prune(node):
        for ch in list(node.children()):
            if _is_group_node(ch):
                _prune(ch)
                try:
                    if (ch.customProperty(_TAG) == key
                            and not ch.children()):
                        node.removeChildNode(ch)
                except Exception:  # nosec B110  # 設計上の許容
                    pass
    _prune(root)
    return removed


def _layer_url_candidates(layer):
    """レイヤの URL 参照候補を取り出す(重複判定用)。"""
    refs = []
    try:
        for key in ("kasc_dem_url", "kasc_source"):
            value = layer.customProperty(key)
            if value:
                refs.append(str(value))
    except Exception:  # nosec B110  # 破損レイヤを許容
        pass
    for method in ("publicSource", "source"):
        try:
            value = getattr(layer, method)()
        except Exception:  # nosec B112  # 非対応プロバイダを許容
            continue
        if not value:
            continue
        text = str(value)
        match = re.search(r"(?:^|&)url=([^&]+)", text, re.IGNORECASE)
        if match:
            refs.append(urllib.parse.unquote(match.group(1)))
        if text.lower().startswith("url="):
            refs.append(urllib.parse.unquote(text[4:]))
        refs.append(text)
    out = []
    for ref in refs:
        value = str(ref or "").strip()
        if value.lower().startswith("/vsicurl/"):
            value = value[len("/vsicurl/"):]
        if value and value not in out:
            out.append(value)
    return out


def _dem_layer_matches_spec(layer, spec):
    """既存レイヤが DEM プリセット spec と同一ソースかを返す。"""
    want_key = str(spec.get("key") or spec.get("preset") or "")
    try:
        stored_key = str(layer.customProperty("kasc_dem_key") or "")
        if want_key and stored_key == want_key:
            return True
    except Exception:  # nosec B110  # 破損レイヤを許容
        pass
    want_url = _normalized_url_key(spec.get("url"))
    if not want_url:
        return False
    for ref in _layer_url_candidates(layer):
        if _normalized_url_key(ref) == want_url:
            return True
    return False


def _find_dem_spec_layer(dem_root, spec):
    """DEM グループ内から spec 一致レイヤを探す。"""
    for layer in _tree_group_layers(dem_root):
        try:
            if _dem_layer_matches_spec(layer, spec):
                return layer
        except Exception:  # nosec B112  # 破損レイヤを許容
            continue
    return None


def _register_canvas_dem_layers(proj, root, tag, doc, base,
                                warnings, report, imported, iface=None):
    """Canvas DEM プリセットを ``DEM`` グループへ URL レイヤ登録する。

    Re:Earth Terrain は QGIS quantizedmesh provider の terrain elevation
    として使える。地理院標高タイル PNG は地理院独自RGBエンコードで、
    QGIS 標準の Terrain-RGB 変換では復号できないため、ここではソースを
    失わないよう参考用 XYZ ラスタとして登録する。全レイヤは既定で非表示。
    terrain: url= の quantized-mesh 直接指定はプリセットに無い場合だけ
    追加登録し、terrain 標高レイヤの自動解決へ使えるようにする。
    """
    dem_root = _ensure_fixed_bottom_group(root, _DEM_GROUP_NAME, tag=tag)
    registered = []
    new_layers = []
    url_keys = set()

    def _insert_spec(spec, custom=False):
        key = _normalized_url_key(spec.get("url"))
        if key and key in url_keys:
            return None
        existing = _find_dem_spec_layer(dem_root, spec)
        if existing is not None:
            if key:
                url_keys.add(key)
            registered.append((spec, existing))
            return existing
        source_url = spec.get("url") or ""
        if spec.get("kind") == "quantizedmesh":
            source_url = _quantizedmesh_index_ref(source_url)
        item = {"type": ("3dtiles" if spec.get("kind") == "quantizedmesh"
                         else "xyz"),
                "title": spec.get("title") or "terrain",
                "url": source_url,
                "visible": False,
                "opts": dict(spec.get("opts") or {}),
                "attr": spec.get("attr") or "",
                "line": spec.get("line") or ""}
        if item["type"] == "3dtiles":
            item["opts"].setdefault("provider", "quantizedmesh")
        try:
            layer, desc = _build_raster(item, base, warnings)
        except Exception as e:
            layer, desc = None, str(e)
        if layer is None or not layer.isValid():
            warnings.append("DEM登録失敗 {0}: {1}".format(
                item["title"], desc))
            return None
        layer.setCustomProperty(_TAG, tag)
        layer.setCustomProperty("kasc_dem_key",
                                spec.get("key") or spec.get("preset") or "")
        layer.setCustomProperty("kasc_dem_preset",
                                spec.get("preset") or spec.get("key") or "")
        layer.setCustomProperty("kasc_dem_url", spec.get("url") or "")
        layer.setCustomProperty("kasc_dem_terrain",
                                "1" if spec.get("terrain") else "0")
        if custom:
            layer.setCustomProperty("kasc_dem_custom", "1")
        proj.addMapLayer(layer, False)
        parent = dem_root
        if spec.get("group"):
            parent = _ensure_group(dem_root, [spec["group"]], tag=tag)
        tree_node = parent.addLayer(layer)
        try:
            node = (tree_node if tree_node is not None
                    else parent.findLayer(layer.id()))
            if node is not None:
                node.setItemVisibilityChecked(False)
        except Exception:  # nosec B110  # レイヤツリー版差異の許容
            pass
        title_path = "/".join(
            [_DEM_GROUP_NAME] +
            ([spec["group"]] if spec.get("group") else []) +
            [spec.get("title") or layer.name()])
        imported.append((title_path, layer, False))
        report["added"].append(
            {"title": title_path, "type": item["type"],
             "layer_id": layer.id()})
        if key:
            url_keys.add(key)
        registered.append((spec, layer))
        new_layers.append(layer)
        return layer

    for spec in _DEM_PRESET_SPECS:
        _insert_spec(spec)

    terrain = doc.get("terrain") or {}
    opts = terrain.get("opts") or {}
    terrain_url = str(opts.get("url") or "").strip()
    if terrain_url:
        resolved = resolve_ref(terrain_url, base)
        key = _normalized_url_key(resolved)
        if key and key not in url_keys:
            is_xyz = ("{z}" in resolved.lower() or
                      bool(opts.get("encoding")))
            custom_spec = {
                "key": "custom-terrain",
                "preset": "custom",
                "title": terrain.get("title") or "terrain",
                "url": resolved,
                "kind": "xyz" if is_xyz else "quantizedmesh",
                "terrain": not is_xyz,
                "line": terrain.get("line") or ""}
            if is_xyz and "{z}" not in resolved.lower():
                warnings.append(
                    "terrain: url= は TileJSON/単一URLのため "
                    "DEMグループへXYZ登録できません: {0}".format(
                        terrain_url))
            else:
                # terrain: url= が DEM プリセット/DEM グループ/開いている
                # 3D View の terrain elevation へ既登録済みなら、同じ
                # quantized-mesh を DEM グループへ重複追加しない。単に
                # quantized-mesh レイヤが存在するだけでは terrain 登録と
                # みなさず、登録済みソースへの一致だけを再利用する。
                existing_terrain = _find_registered_dem_terrain_by_url(
                    resolved, imported, proj, root, iface=iface)
                if existing_terrain is not None:
                    imported.append((custom_spec["title"],
                                     existing_terrain, False))
                    registered.append((custom_spec, existing_terrain))
                    report.setdefault("reused", []).append({
                        "title": custom_spec["title"],
                        "type": "terrain",
                        "layer_id": existing_terrain.id(),
                        "reason": "terrain既登録"})
                else:
                    _insert_spec(custom_spec, custom=True)

    for layer in new_layers:
        try:
            node = root.findLayer(layer.id())
            if node is not None:
                node.setItemVisibilityChecked(False)
        except Exception:  # nosec B110  # 破棄途中レイヤを許容
            pass

    report["dem"] = {
        "group": _DEM_GROUP_NAME,
        "registered": len(registered),
        "terrain_capable": sum(
            1 for spec, _layer in registered if spec.get("terrain")),
        "reference_only": sum(
            1 for spec, _layer in registered if not spec.get("terrain")),
        "note": ("地理院標高タイルPNGは地理院独自RGBのため、"
                 "QGISでは参考用XYZレイヤです"),
    }
    return [layer for _spec, layer in registered]


def _tree_group_layers(node):
    """グループノード配下のレイヤを再帰列挙する。"""
    layers = []
    if node is None:
        return layers
    try:
        children = list(node.children())
    except Exception:  # nosec B110  # 破棄途中ノードを許容
        return layers
    for child in children:
        try:
            if _is_group_node(child):
                layers.extend(_tree_group_layers(child))
                continue
            layer = child.layer() if hasattr(child, "layer") else None
            if layer is not None:
                layers.append(layer)
        except Exception:  # nosec B112  # 個別ノード破損を許容
            continue
    return layers


def dem_preset_state(project=None):
    """レイヤツリーの ``DEM`` グループ状態を返す(QGIS依存)。

    ``has_dem`` は DEM グループ内に1枚でもレイヤがあること。
    terrain elevation へ使える quantized-mesh レイヤ数は
    ``terrain_capable`` に分けて返す。
    """
    from qgis.core import QgsProject
    proj = project or QgsProject.instance()
    root = proj.layerTreeRoot()
    group = _find_group(root, [_DEM_GROUP_NAME])
    layers = _tree_group_layers(group)
    terrain_count = 0
    preset_keys = []
    for layer in layers:
        try:
            key = str(layer.customProperty("kasc_dem_preset") or "")
            if key and key not in preset_keys:
                preset_keys.append(key)
            terrain_flag = str(
                layer.customProperty("kasc_dem_terrain") or "") == "1"
            provider = str(layer.providerType() or "").lower()
            if terrain_flag or provider == "quantizedmesh":
                terrain_count += 1
        except Exception:  # nosec B112  # 破損レイヤを許容
            continue
    return {
        "group": _DEM_GROUP_NAME,
        "group_exists": group is not None,
        "layer_count": len(layers),
        "terrain_capable": terrain_count,
        "preset_keys": preset_keys,
        "has_dem": bool(layers),
    }


def ensure_dem_preset_layers(project=None, force=False):
    """DEM が無いプロジェクトへ Canvas DEM プリセット群を追加する。

    起動時/プロジェクト読込時の自動補完用。``DEM`` グループ内に
    既にレイヤがある場合は追加しないが、``背景図``/``DEM`` の末尾固定順
    だけは正規化する(``force=True`` でも既存レイヤの削除・再配置は
    行わない)。追加は全て非表示レイヤで、QGIS 3D View の terrain elevation
    へ使える Re:Earth quantized-mesh と、参考用の地理院標高 XYZ タイル群
    からなる。
    """
    if project is None:
        from qgis.core import QgsProject
        proj = QgsProject.instance()
    else:
        proj = project
    before = dem_preset_state(proj)
    root = proj.layerTreeRoot()
    _normalize_fixed_bottom_groups(root)
    if before.get("has_dem") and not force:
        return {"ok": True, "skipped": True, "reason": "dem_exists",
                "state": before, "added": 0, "warnings": []}
    warnings = []
    report = {"added": []}
    imported = []
    _register_canvas_dem_layers(
        proj, root, "auto_dem_presets", {"terrain": None}, "",
        warnings, report, imported)
    after = dem_preset_state(proj)
    return {"ok": True, "skipped": False,
            "added": len(report.get("added") or []),
            "warnings": warnings, "state": after,
            "report": report.get("added") or []}


def import_kasc(source, iface=None, add_to_project=True,
                only_visible=False, apply_camera=True,
                group_prefix=None, replace=False, timeout=15,
                register_dem=True):
    """.kasc を QGIS プロジェクトへ再構成する(GUIスレッド前提)。

    source: .kasc のローカルパス or http(s) URL
    add_to_project: True でレイヤをプロジェクトへ追加(False=生成のみ)
    only_visible: True で ``| off`` 行を取り込まない
    apply_camera: True で cam: 行(中心/縮尺/回転)をキャンバスへ適用
    group_prefix: 指定時は全レイヤをその名前のルートグループ配下へ
    replace: True で同じ source で前回取り込んだレイヤ(とそれ用に
        作られた空グループ)を除去してから取り込む(=冪等な再取込)
    register_dem: True で Canvas の公開 DEM プリセットを ``DEM``
        グループへ URL レイヤとして登録する(既定ON。全て非表示)

    戻り値: {ok, added[{title,type,layer_id}], skipped[{title,reason}],
    warnings[], groups[], themes[], cam{applied}, bases, replaced,
    source, base}
    """
    from qgis.core import (QgsCoordinateReferenceSystem,
                           QgsCoordinateTransform, QgsPointXY,
                           QgsProject)

    text, base = _read_source(source, timeout=timeout)
    doc = parse_kasc(text)
    dem_terrain_rows = _prepare_dem_terrain_rows(doc)
    report = {"ok": True, "source": source, "base": base,
              "title": doc["title"], "added": [], "skipped": [],
              "warnings": [], "groups": [], "themes": [],
              "cam": None, "bases": 0, "replaced": 0}
    if dem_terrain_rows:
        report["dem_terrain_rows"] = dem_terrain_rows
    warnings = report["warnings"]
    tmp_files = []
    imported = []  # [(kasc title, QgsMapLayer, visible)]

    proj = QgsProject.instance()
    skey = _source_key(source)
    if add_to_project:
        _stop_map_rendering(iface, warnings)
        # title: 行 → プロジェクトタイトル。既にタイトルがある
        # プロジェクトは上書きしない(往復で正本を荒らさない)
        if doc.get("title"):
            try:
                if not (proj.title() or '').strip():
                    proj.setTitle(doc["title"])
                    report["project_title_set"] = doc["title"]
            except Exception:  # nosec B110  # 設計上の許容
                pass
        # var: 行 → QgsProject のカスタム変数。既存値は残し同名のみ上書き
        # (replace=True でもプロジェクト変数全体は消さない)
        if doc.get("project_variables"):
            try:
                current = dict(proj.customVariables() or {})
                current.update(doc["project_variables"])
                proj.setCustomVariables(current)
                report["project_variables"] = sorted(doc["project_variables"])
            except Exception as e:
                warnings.append(
                    "プロジェクト変数を設定できません: {0}".format(e))
    if replace and add_to_project:
        report["replaced"] = _remove_previous(
            proj, proj.layerTreeRoot(), skey, iface=iface,
            warnings=warnings)
    root = proj.layerTreeRoot()
    if group_prefix:
        root = _ensure_group(
            root, [str(group_prefix)], tag=skey)

    # グループ挿入位置の記録(nodeごとの次index)
    pos = {}

    def _insert(node_parent, layer, visible):
        idx = pos.get(id(node_parent), 0)
        node_parent.insertLayer(idx, layer)
        pos[id(node_parent)] = idx + 1
        if not visible:
            try:
                node_parent.findLayer(layer.id()) \
                    .setItemVisibilityChecked(False)
            except Exception:  # nosec B110  # 設計上の許容
                pass

    try:
        for item in doc["layers"]:
            dem_terrain = _is_dem_terrain_item(item)
            if only_visible and not item["visible"] and not dem_terrain:
                report["skipped"].append(
                    {"title": item["title"], "reason": "| off"})
                continue
            t = item["type"]
            if dem_terrain:
                # terrain: url= / DEM グループへ同じ quantized-mesh が
                # 既登録済みなら、KASC の重複行を新規レイヤとして追加しない。
                # imported へ既存レイヤを対応付け、terrain elevation の
                # elevation=/url= 解決だけは通常どおり行う。
                existing_dem = _find_registered_dem_terrain_by_url(
                    resolve_ref(item.get("url"), base), imported, proj,
                    root, iface=iface)
                if existing_dem is not None:
                    imported.append((item["title"], existing_dem, False))
                    report.setdefault("reused", []).append(
                        {"title": item["title"], "type": t,
                         "layer_id": existing_dem.id(),
                         "reason": "DEM terrain既登録"})
                    continue
            try:
                if t in ("geojson", "layer", "geoparquet", "parquet",
                         "flatgeobuf", "fgb", "gpkg", "geopackage",
                         "csv", "tsv", "duckdb", "sql", "ogrsql",
                         "kml", "kmz", "gpx", "topojson", "czml",
                         "esrijson", "arcgis", "geojsonl", "ndjson",
                         "jsonl", "geojsonseq", "fgseq", "geojson-seq",
                         "wkt", "wkb", "igc", "polyline", "gml",
                         "wfs", "shp", "shapefile", "fly_geojson"):
                    layer, desc = _build_vector(item, base, warnings)
                else:
                    layer, desc = _build_raster(item, base, warnings)
            except Exception as e:
                layer, desc = None, "{0}: {1}".format(t, e)
            if layer is None:
                report["skipped"].append(
                    {"title": item["title"], "reason": str(desc)})
                continue
            if not layer.isValid():
                report["skipped"].append(
                    {"title": item["title"],
                     "reason": "ソースを開けない: {0}".format(desc)})
                continue
            _apply_common(layer, item, base, warnings, tmp_files)
            if dem_terrain:
                # DEM グループの quantized-mesh は通常表示レイヤではなく
                # terrain elevation ソース。URL 一致と自動 terrain 解決に
                # 使えるよう種別をレイヤへ記録する。
                layer.setCustomProperty("kasc_dem_terrain", "1")
                layer.setCustomProperty(
                    "kasc_dem_url", str(item.get("url") or ""))
            if add_to_project:
                layer.setCustomProperty(_TAG, skey)
                proj.addMapLayer(layer, False)
                gspecs = _title_group_specs(item["title"])
                gnode = (_ensure_group(root, gspecs, tag=skey)
                         if gspecs else root)
                _insert(gnode, layer, item["visible"])
            imported.append((item["title"], layer, bool(item["visible"])))
            report["added"].append(
                {"title": item["title"], "type": t,
                 "layer_id": layer.id()})

        # base: 行は「背景図」グループへ集約し、排他選択として再構成する。
        # Canvas の仕様では最初の表示候補が既定ベースマップなので、
        # 入力に複数の表示候補があっても先頭以外は非表示へ倒す。
        base_inserted = 0
        base_visible_claimed = False
        for item in doc["bases"]:
            if item.get("mode") in ("transparent", "none"):
                continue
            if only_visible and not item["visible"]:
                continue
            # 読み込めた最初の表示候補を既定ベースマップにする。
            # 先頭候補が開けなかった場合は次の表示候補へフォールバックする。
            effective_visible = (bool(item["visible"])
                                 and not base_visible_claimed)
            try:
                layer, desc = _build_raster(
                    dict(item, type="xyz"), base, warnings)
            except Exception as e:
                layer, desc = None, str(e)
            if layer is None or not layer.isValid():
                report["skipped"].append(
                    {"title": item["title"],
                     "reason": "base を開けない"})
                continue
            _apply_common(layer, item, base, warnings, tmp_files)
            if effective_visible:
                base_visible_claimed = True
            if add_to_project:
                layer.setCustomProperty(_TAG, skey)
                proj.addMapLayer(layer, False)
                gpath = _title_groups(item["title"])
                gnode = _ensure_basemap_group(root, gpath, tag=skey)
                # base はグループ末尾(=下側)へ
                gnode.addLayer(layer)
                if not effective_visible:
                    try:
                        gnode.findLayer(layer.id()) \
                            .setItemVisibilityChecked(False)
                    except Exception:  # nosec B110  # 設計上の許容
                        pass
            imported.append((item["title"], layer, bool(effective_visible)))
            base_inserted += 1
        report["bases"] = base_inserted

        # Canvas の地形設定にある公開 DEM プリセットを URL レイヤとして
        # DEM グループへ登録する。terrain: url= の直接指定もここで拾い、
        # quantized-mesh terrain elevation の自動解決へ使えるようにする。
        if add_to_project and register_dem:
            try:
                _register_canvas_dem_layers(
                    proj, root, skey, doc, base, warnings, report,
                    imported, iface=iface)
            except Exception as e:
                warnings.append("DEMグループ登録失敗: {0}".format(e))

        # group: 行の折りたたみ状態を反映
        for g in doc["groups"]:
            path = [p.strip() for p in str(g["path"] or "").split("/")
                    if p.strip()]
            if not path:
                continue
            node = _find_group(root, path)
            if node is not None:
                try:
                    node.setExpanded(not g["collapsed"])
                except Exception:  # nosec B110  # 設計上の許容
                    pass
            report["groups"].append(g["path"])

        # theme: 行 → マップテーマとして再構成(タイトル一致分のみ)
        if doc["themes"]:
            try:
                _apply_themes(doc, proj, root, warnings, report)
            except Exception as e:
                warnings.append("theme 復元失敗: {0}".format(e))

        # legendnode: 行 → 凡例ノード順/ユーザー表示名/凡例上の
        # レイヤ名をレイヤツリーノードへ復元
        if doc.get("legendnodes"):
            try:
                _apply_legendnodes(doc, root, warnings, report)
            except Exception as e:
                warnings.append("legendnode 復元失敗: {0}".format(e))

        # 3Dシーン設定(terrain/scene3d/light)と、既存3D Viewの
        # layers 一覧(ドレープ対象)を復元。terrain 行が無くても、
        # 取り込んだ表示レイヤは開いている3D Viewへ追加する。
        try:
            _apply_3d_scene(doc, proj, iface, imported, warnings, report,
                            base=base)
        except Exception as e:
            warnings.append("3Dシーン復元失敗: {0}".format(e))

        # bookmark: → bookmarks.xml をインポート(対応APIがある場合)
        for b in doc["bookmarks"]:
            url = b.get("url")
            if not url:
                continue
            path = resolve_ref(url, base)
            try:
                if _is_remote(path):
                    path = _fetch_to_temp(path, tmp_files)
                mgr = proj.bookmarkManager()
                if hasattr(mgr, "importFromFile"):
                    mgr.importFromFile(path)
                    report.setdefault("bookmarks", 0)
                    report["bookmarks"] += 1
                else:
                    warnings.append(
                        "bookmarks.xml のインポートは未対応のQGIS API")
            except Exception as e:
                warnings.append(
                    "bookmark 読込失敗 {0}: {1}".format(url, e))

        # cam: → キャンバス中心/縮尺/回転を復元
        cam = next(
            (c for c in doc["cams"]
             if c.get("latitude") is not None
             and c.get("longitude") is not None), None)
        if cam and apply_camera:
            try:
                cv = iface.mapCanvas() if iface is not None else None
            except Exception:  # nosec B110  # 設計上の許容
                cv = None
            if cv is not None:
                dst = cv.mapSettings().destinationCrs()
                tr = QgsCoordinateTransform(
                    QgsCoordinateReferenceSystem("EPSG:4326"), dst,
                    proj)
                pt = tr.transform(
                    QgsPointXY(cam["longitude"], cam["latitude"]))
                cv.setCenter(pt)
                h = cam.get("height")
                if h:
                    # 送出側 _camera_line の近似式 scale*0.2 の逆算
                    cv.zoomScale(max(1.0, float(h) / 0.2))
                d = cam.get("heading")
                if d is not None:
                    cv.setRotation(float(d) % 360)
                cv.refresh()
                report["cam"] = {"applied": True, "name": cam["name"]}
            else:
                report["cam"] = {"applied": False,
                                 "reason": "canvas なし"}
        elif cam:
            report["cam"] = {"applied": False,
                             "reason": "apply_camera=False"}
        _store_kasc_metadata(doc, proj, report)

        for it in doc["unsupported"]:
            report["skipped"].append(
                {"title": it.get("title") or it["type"],
                 "reason": it.get("reason", "未対応行")})
    finally:
        for p in tmp_files:
            try:
                os.unlink(p)
            except OSError:  # nosec B110  # 設計上の許容
                pass
    return report


def _store_kasc_metadata(doc, proj, report):
    """QGIS属性へ直接対応しない .kasc メタ情報をプロジェクトへ保持する。

    plugin:/live:/info:/legend:/default_style:/background: 等は Canvas 側の
    UI・配布メタであり QGIS のレイヤ属性ではない。破棄すると再エクスポートや
    外部連携で情報が失われるため、JSON としてプロジェクト customProperty
    ``kasc/meta`` へ保存する。terrain/scene3d/light は適用済みでも参照用に
    併せて保持する。``meta_lines`` はメタ行の元文字列を丸ごと保持し、
    kasugai_export._preserved_kasc_meta_lines が再送出に使う。
    """
    keys = ("background", "info", "legends", "live", "terrain",
            "scene3d", "lights", "default_styles", "plugins")
    meta = {k: doc.get(k) for k in keys if doc.get(k)}
    if doc.get("meta_lines"):
        meta["meta_lines"] = [str(ln) for ln in doc["meta_lines"]
                              if str(ln).strip()]
    if doc.get("unsupported"):
        meta["unsupported"] = [
            {"type": it.get("type"), "line": it.get("line"),
             "reason": it.get("reason")}
            for it in doc.get("unsupported") or []]
    if not meta:
        return
    try:
        payload = json.dumps(meta, ensure_ascii=False,
                             separators=(",", ":"))
        if hasattr(proj, "writeEntry"):
            proj.writeEntry("kasc", "meta", payload)
        else:
            proj.setCustomProperty("kasc/meta", payload)
        report["metadata"] = sorted(meta.keys())
    except Exception as e:
        report.setdefault("warnings", []).append(
            "kasc メタ情報保存失敗: {0}".format(e))


def _layer_title_matches(item_title, layer, proj):
    """取込タイトルまたはプロジェクト内レイヤ名の照合(葉名フォールバック)。"""
    leaf = _title_leaf(item_title)
    try:
        return layer.name() in (leaf, item_title)
    except Exception:  # nosec B110  # QGIS版差異の許容
        return False


def _find_imported_or_project_layer(title, imported, proj):
    """percent-decoding済みタイトルから取込/既存プロジェクトレイヤを探す。"""
    for it_title, layer, _vis in imported:
        if it_title == title or _layer_title_matches(title, layer, proj):
            return layer
    leaf = _title_leaf(title)
    try:
        found = proj.mapLayersByName(leaf) or proj.mapLayersByName(title)
        if found:
            return found[0]
    except Exception:  # nosec B110  # QGIS版差異の許容
        pass
    return None


def _decode_3d_list(value):
    """terrain layers= の percent-encoding + カンマ区切りを復号する。"""
    return [urllib.parse.unquote(part.strip())
            for part in str(value or "").split(",") if part.strip()]


def _valid_3d_canvas(canvas):
    """再利用できる live な3D canvas かを返す。

    close/delete 途中の canvas が mapCanvases3D() に残っていると、
    mapSettings() 取得や setLayers() が native crash になり得る。
    Python の例外だけでなく SIP 上の削除済み参照もここで除外する。
    """
    if canvas is None:
        return False
    try:
        from qgis.PyQt import sip
        if sip.isdeleted(canvas):
            return False
    except Exception:  # nosec B110  # sip未提供/非QGISオブジェクトの許容
        pass
    try:
        return canvas.mapSettings() is not None
    except Exception:  # nosec B110  # 破棄済み/未初期化canvasの除外
        return False


def _first_3d_canvas(iface, create=False, name="3D"):
    """既存の最初の有効な3D View、または必要時に新規作成した3D Viewを返す。"""
    if iface is None:
        return None
    try:
        canvases = iface.mapCanvases3D() if hasattr(
            iface, "mapCanvases3D") else []
        for canvas in canvases:
            if _valid_3d_canvas(canvas):
                return canvas
        if create and hasattr(iface, "createNewMapCanvas3D"):
            return iface.createNewMapCanvas3D(name or "3D")
    except Exception:  # nosec B110  # 3D未搭載/UI状態差異の許容
        pass
    return None


def _terrain_settings_object(q3d, gtype):
    """generator= 値から QGIS 4.2+ terrain settings を生成する。"""
    key = str(gtype or "flat").lower().replace("-", "").replace("_", "")
    clsname = {
        "flat": "QgsFlatTerrainSettings",
        "dem": "QgsDemTerrainSettings",
        "online": "QgsOnlineDemTerrainSettings",
        "mesh": "QgsMeshTerrainSettings",
        "quantizedmesh": "QgsQuantizedMeshTerrainSettings",
    }.get(key, "QgsFlatTerrainSettings")
    cls = getattr(q3d, clsname, None)
    if cls is None:
        return None
    try:
        return cls.create()
    except Exception:  # nosec B110  # 生成関数が無い版差異の許容
        try:
            return cls()
        except Exception:  # nosec B110
            return None


def _layer_dem_url(layer):
    """レイヤが保持する DEM/terrain ソースURLを取り出す。"""
    try:
        saved = layer.customProperty("kasc_dem_url")
        if saved:
            return str(saved)
    except Exception:  # nosec B110  # customProperty未対応を許容
        pass
    try:
        src = str(layer.source() or "")
    except Exception:  # nosec B110  # source無しレイヤを許容
        return ""
    if src.startswith("url="):
        return urllib.parse.unquote(src[4:])
    return src


def _find_quantizedmesh_by_url(url, imported, proj):
    """quantizedmesh レイヤをソースURL一致で探す。"""
    wanted = _normalized_url_key(url)
    if not wanted:
        return None
    candidates = []
    for _title, layer, _visible in imported:
        candidates.append(layer)
    try:
        candidates.extend(proj.mapLayers().values())
    except Exception:  # nosec B110  # QGIS状態差異の許容
        pass
    for layer in candidates:
        try:
            if ((layer.providerType() or "").lower() == "quantizedmesh"
                    and _normalized_url_key(_layer_dem_url(layer)) == wanted):
                return layer
        except Exception:  # nosec B110  # provider無しレイヤの許容
            pass
    return None


def _is_dem_preset_layer(layer):
    try:
        return bool(layer.customProperty("kasc_dem_preset"))
    except Exception:  # nosec B110  # customProperty未対応を許容
        return False


def _active_terrain_layer_ids(iface):
    """開いている3D Viewで terrain elevation へ使用中のレイヤID集合。"""
    ids = set()
    try:
        canvases = (iface.mapCanvases3D()
                    if iface is not None and hasattr(iface, "mapCanvases3D")
                    else [])
    except Exception:  # nosec B110  # 3D未搭載/UI状態差異の許容
        return ids
    for canvas in canvases:
        try:
            if not _valid_3d_canvas(canvas):
                continue
            ms = canvas.mapSettings()
            ts = (ms.terrainSettings()
                  if ms is not None and hasattr(ms, "terrainSettings")
                  else None)
            layer = (ts.layer()
                     if ts is not None and hasattr(ts, "layer") else None)
            if layer is not None:
                ids.add(layer.id())
        except Exception:  # nosec B112  # 個別3D View破損を許容
            continue
    return ids


def _is_registered_dem_terrain_layer(layer, title, root, active_ids):
    """既存レイヤが terrain ソースとして登録済みかを返す。

    単なる quantized-mesh レイヤの存在だけでは terrain 登録とみなさない。
    ``DEM`` グループ配下・DEM preset/custom プロパティ・または開いている
    3D View の terrain elevation に既に使われているものだけを既存 terrain
    ソースとして扱う。
    """
    if title and _is_dem_group_title(title):
        return True
    try:
        if layer.id() in (active_ids or set()):
            return True
    except Exception:  # nosec B110  # id無しレイヤの許容
        pass
    try:
        if (layer.customProperty("kasc_dem_preset")
                or layer.customProperty("kasc_dem_terrain") == "1"
                or layer.customProperty("kasc_dem_custom") == "1"):
            return True
    except Exception:  # nosec B110  # customProperty未対応を許容
        pass
    try:
        dem_group = _find_group(root, [(_DEM_GROUP_NAME, False)])
        return layer in _tree_group_layers(dem_group)
    except Exception:  # nosec B110  # グループ探索不能時は未登録扱い
        return False


def _find_registered_dem_terrain_by_url(url, imported, proj, root,
                                        iface=None):
    """登録済み terrain ソースの中から quantized-mesh をURL一致で探す。"""
    wanted = _normalized_url_key(url)
    if not wanted:
        return None
    active_ids = _active_terrain_layer_ids(iface)
    candidates = []
    for title, layer, _visible in imported:
        candidates.append((title, layer))
    try:
        for layer in proj.mapLayers().values():
            candidates.append(("", layer))
    except Exception:  # nosec B110  # QGIS状態差異の許容
        pass
    seen = set()
    for title, layer in candidates:
        try:
            ident = layer.id() or str(id(layer))
            if ident in seen:
                continue
            seen.add(ident)
            if ((layer.providerType() or "").lower() != "quantizedmesh"
                    or not _is_registered_dem_terrain_layer(
                        layer, title, root, active_ids)):
                continue
            if _normalized_url_key(_layer_dem_url(layer)) == wanted:
                return layer
        except Exception:  # nosec B112  # 個別レイヤ破損を許容
            continue
    return None


def _apply_terrain_to_settings(ms, terrain, imported, proj, warnings,
                               base=""):
    """terrain: 行を Qgs3DMapSettings へ適用する(DEM/quantized-mesh/ドレープ含む)。"""
    opts = (terrain or {}).get("opts") or {}
    gtype = _terrain_generator_name(opts)
    gkey = gtype.replace("-", "").replace("_", "")
    ts = _terrain_settings_object(__import__("qgis._3d")._3d, gtype)
    if ts is None:
        warnings.append("terrain: generator={0} はこのQGISで未対応".format(
            gtype))
        return False

    if gkey in ("dem", "mesh", "quantizedmesh"):
        elev_title = urllib.parse.unquote(str(opts.get("elevation") or ""))
        elev_layer = (_find_imported_or_project_layer(
            elev_title, imported, proj) if elev_title else None)
        if elev_layer is None and gkey == "quantizedmesh":
            terrain_url = str(opts.get("url") or "").strip()
            if terrain_url:
                resolved_url = resolve_ref(terrain_url, base)
                elev_layer = _find_quantizedmesh_by_url(
                    resolved_url, imported, proj)
                if elev_layer is None:
                    warnings.append(
                        "terrain: url= に一致する quantizedmesh "
                        "レイヤが見つからない: {0}".format(terrain_url))
            elif not elev_title:
                # DEM プリセットを常設すると quantizedmesh レイヤは複数ある。
                # まずプリセット以外(= .kasc の 3dtiles/custom terrain)の
                # 1枚を優先し、無ければ Canvas 既定の Re:Earth 楕円体高を選ぶ。
                qm_layers = []
                qm_user_layers = []
                for _title, layer, _visible in imported:
                    try:
                        if ((layer.providerType() or "").lower()
                                != "quantizedmesh"):
                            continue
                        qm_layers.append(layer)
                        if not _is_dem_preset_layer(layer):
                            qm_user_layers.append(layer)
                    except Exception:  # nosec B110  # provider無しレイヤの許容
                        pass
                if len(qm_user_layers) == 1:
                    elev_layer = qm_user_layers[0]
                elif not qm_user_layers and qm_layers:
                    elev_layer = _find_quantizedmesh_by_url(
                        _DEM_PRESET_REEARTH_ELLIPSOID, imported, proj)
        if elev_layer is not None:
            try:
                provider = (elev_layer.providerType() or "").lower()
                if gkey == "quantizedmesh" and provider != "quantizedmesh":
                    warnings.append(
                        "terrain: generator=quantizedmesh には quantizedmesh "
                        "レイヤが必要です: {0}".format(
                            elev_title or elev_layer.name()))
                    elev_layer = None
                elif not elev_layer.isValid():
                    warnings.append(
                        "terrain: 標高レイヤが無効です: {0}".format(
                            elev_title or elev_layer.name()))
                    elev_layer = None
                else:
                    ts.setLayer(elev_layer)
            except Exception as e:
                warnings.append(
                    "terrain: 標高レイヤ設定失敗 {0}: {1}".format(
                        elev_title, e))
                elev_layer = None
        elif gkey == "dem":
            warnings.append(
                "terrain: DEMレイヤが見つからない: {0}".format(
                    elev_title or "(未指定)"))
        elif gkey == "mesh":
            warnings.append(
                "terrain: meshレイヤが見つからない: {0}".format(
                    elev_title or "(未指定)"))
        elif gkey == "quantizedmesh":
            warnings.append(
                "terrain: quantizedmesh標高レイヤを解決できません: {0}".format(
                    elev_title or opts.get("url") or "(未指定)"))
        if elev_layer is None:
            # QGIS 4.4 の QgsQuantizedMeshTerrainGenerator は layer 未設定の
            # terrain settings を適用すると native crash し得る。警告だけを
            # 残し、空の terrain generator で既存 terrain を絶対に置換しない。
            warnings.append(
                "terrain: 標高レイヤ未解決のため terrain 設定は適用しません")
            return False

    def _num(key):
        try:
            return float(opts.get(key))
        except (TypeError, ValueError):
            return None

    for key, method in (("resolution", "setResolution"),
                        ("skirt", "setSkirtHeight"),
                        ("texture", "setMapTileResolution"),
                        ("maxterrainerror", "setMaximumScreenError"),
                        ("maxgrounderror", "setMaximumGroundError")):
        val = _num(key)
        if val is not None and hasattr(ts, method):
            try:
                getattr(ts, method)(int(val) if key in (
                    "resolution", "texture") else val)
            except Exception:  # nosec B110  # 一部terrain型では無効
                pass
    if (gkey == "quantizedmesh" and _num("maxterrainerror") is None
            and hasattr(ts, "setMaximumScreenError")):
        # quantized-mesh は細かすぎる既定誤差だと短期間に大量タイルを要求し、
        # QGIS 4.4 では terrain 生成スレッドの native crash につながりやすい。
        # 明示指定が無い場合だけ粗めの安全側既定値を使う。
        try:
            ts.setMaximumScreenError(50.0)
        except Exception:  # nosec B110  # QGIS版差異の許容
            pass
    scale = _num("exaggeration")
    if scale is not None:
        ts.setVerticalScale(scale)
    offset = _num("offset")
    if offset is not None:
        ts.setElevationOffset(offset)
    try:
        current = (ms.terrainSettings()
                   if hasattr(ms, "terrainSettings") else None)
        if (current is not None and hasattr(current, "equals")
                and current.equals(ts)):
            return True
    except Exception:  # nosec B110  # 比較不能な場合は通常適用へ進む
        pass
    ms.setTerrainSettings(ts)
    try:
        ms.setTerrainShadingEnabled(
            str(opts.get("shading") or "").lower() in ("on", "true", "1"))
    except Exception:  # nosec B110  # QGIS版差異の許容
        pass
    return True


def _apply_scene_effects_xml(ms, opts, warnings, proj=None):
    """shadow/SSAO を Qgs3DMapSettings の XML 往復で適用する。

    QGIS 4.4 の Python binding には shadow/ambient-occlusion settings の
    公開 setter が無い。一方 Qgs3DMapSettings.writeXml/readXml は公開
    されており、`<shadow-rendering>` / `<screen-space-ambient-occlusion>`
    を含む完全な設定を往復できる。ここでは現在設定を一旦 XML 化し、
    scene3d: 行の2属性だけを書き換えて readXml へ戻す(実機確認済み)。
    """
    wanted = {}
    for key, tag, attr in (
            ("shadows", "shadow-rendering", "shadow-rendering-enabled"),
            ("ao", "screen-space-ambient-occlusion", "enabled")):
        if opts.get(key) is not None:
            wanted[(tag, attr)] = (
                "1" if str(opts.get(key)).lower() in ("on", "true", "1")
                else "0")
    if not wanted:
        return False
    try:
        from qgis.core import QgsReadWriteContext
        from qgis.PyQt.QtXml import QDomDocument
        ctx = QgsReadWriteContext()
        doc = QDomDocument("qgis3d")
        el = ms.writeXml(doc, ctx)
        if el is None or el.isNull():
            warnings.append("scene3d: 設定XML取得失敗")
            return False
        changed = False
        for (tag, attr), value in wanted.items():
            child = el.firstChildElement(tag)
            if child.isNull():
                child = doc.createElement(tag)
                el.appendChild(child)
            if child.attribute(attr) != value:
                child.setAttribute(attr, value)
                changed = True
            if tag == "shadow-rendering" and value == "1":
                # .kasc は光源UUIDを保持しない。XML 内の light-source が
                # 旧/既定UUIDのままだと影が有効でも光源解決に失敗するため、
                # 復元済みの先頭 directional-light へ張り替える。
                lights_el = el.firstChildElement("lights")
                light_el = (lights_el.firstChildElement("directional-light")
                            if not lights_el.isNull() else None)
                if light_el is not None and not light_el.isNull():
                    light_id = light_el.attribute("id")
                    cur_src = child.attribute("light-source")
                    if light_id and cur_src != light_id:
                        child.setAttribute("light-source", light_id)
                        changed = True
        if changed:
            ms.readXml(el, ctx)
            # readXml はレイヤ参照を id の弱参照として読み直すため、
            # このままでは DEM terrain layer やドレープ layers が
            # 未解決(None/空)になる。プロジェクトへ即時解決させる。
            if proj is not None and hasattr(ms, "resolveReferences"):
                ms.resolveReferences(proj)
        return changed
    except Exception as e:
        warnings.append("scene3d: shadow/SSAO 復元失敗: {0}".format(e))
        return False


def _apply_lights_to_settings(ms, lights, warnings):
    """light: 行群(az/el/intensity/color)を平行光源へ復元する。"""
    import math
    import qgis._3d as q3d
    from qgis.core import QgsVector3D
    from qgis.PyQt.QtGui import QColor
    out = []
    for item in lights or []:
        opts = item.get("opts") or {}
        try:
            az = math.radians(float(opts.get("az") or 315.0))
            el = math.radians(float(opts.get("el") or 40.0))
            horiz = math.cos(el)
            # export 側は x=東, y=上, z=南(-zが北) の光源方向ベクトルから
            # az=atan2(x,-z), el=asin(y) で出力している
            vec = QgsVector3D(
                horiz * math.sin(az), math.sin(el),
                -horiz * math.cos(az))
            light = q3d.QgsDirectionalLightSettings()
            light.setDirection(vec)
            if opts.get("intensity") is not None:
                light.setIntensity(float(opts.get("intensity")))
            if opts.get("color"):
                light.setColor(QColor(str(opts.get("color"))))
            out.append(light)
        except Exception as e:
            warnings.append("light: 復元失敗: {0}".format(e))
    if out:
        ms.setLightSources(out)
    return len(out)


_WGS84_A = 6378137.0
_WGS84_E2 = (1.0 / 298.257223563) * (2.0 - 1.0 / 298.257223563)


def _geodetic_to_ecef(lat_deg, lon_deg, h):
    """WGS84 測地座標 → ECEF(m)。"""
    import math
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    n = _WGS84_A / math.sqrt(1.0 - _WGS84_E2 * math.sin(lat) ** 2)
    return ((n + h) * math.cos(lat) * math.cos(lon),
            (n + h) * math.cos(lat) * math.sin(lon),
            (n * (1.0 - _WGS84_E2) + h) * math.sin(lat))


def _ecef_to_geodetic_import(x, y, z):
    """ECEF(m) → (lat_deg, lon_deg, h)。export 側と同じ閉形式+反復。"""
    import math
    p = math.hypot(x, y)
    if p < 1e-9:
        return (math.copysign(90.0, z), 0.0,
                abs(z) - _WGS84_A * math.sqrt(1.0 - _WGS84_E2))
    lon = math.atan2(y, x)
    lat = math.atan2(z, p * (1.0 - _WGS84_E2))
    for _ in range(5):
        n = _WGS84_A / math.sqrt(1.0 - _WGS84_E2 * math.sin(lat) ** 2)
        lat = math.atan2(z + _WGS84_E2 * n * math.sin(lat), p)
    n = _WGS84_A / math.sqrt(1.0 - _WGS84_E2 * math.sin(lat) ** 2)
    return math.degrees(lat), math.degrees(lon), p / math.cos(lat) - n


def _camera_center_from_export(cam, ms, proj):
    """cam:QGIS3D のカメラ位置/姿勢/dist から注視点(シーンCRS)を逆算する。"""
    import math
    from qgis.core import (QgsCoordinateReferenceSystem,
                           QgsCoordinateTransform, QgsPointXY)
    lat, lon, h = cam.get("latitude"), cam.get("longitude"), cam.get("height")
    dist = cam.get("dist")
    if lat is None or lon is None or h is None or not dist:
        return None
    pitch = float(cam.get("pitch") or 0.0) + 90.0
    yaw = (-float(cam.get("heading") or 0.0)) % 360.0
    pr, yr = math.radians(pitch), math.radians(yaw)
    ground = dist * math.sin(pr)
    off_e = ground * math.sin(yr)
    off_n = -ground * math.cos(yr)
    off_u = dist * math.cos(pr)
    crs_auth = str(cam.get("crs") or "").upper()
    globe = crs_auth == "EPSG:4978"
    if globe:
        cx, cy, cz = _geodetic_to_ecef(lat, lon, h)
        # ENU 基底は注視点緯度経度に依存する。最初はカメラ位置で近似し、
        # 得られた注視点の測地座標で基底を更新する固定点反復を行う。
        blat, blon = lat, lon
        center = None
        for _ in range(4):
            clat, clon = math.radians(blat), math.radians(blon)
            up = (math.cos(clat) * math.cos(clon),
                  math.cos(clat) * math.sin(clon), math.sin(clat))
            east = (-math.sin(clon), math.cos(clon), 0.0)
            north = (-math.sin(clat) * math.cos(clon),
                     -math.sin(clat) * math.sin(clon), math.cos(clat))
            center = (
                cx - off_e * east[0] - off_n * north[0] - off_u * up[0],
                cy - off_e * east[1] - off_n * north[1] - off_u * up[1],
                cz - off_e * east[2] - off_n * north[2] - off_u * up[2])
            blat, blon, _bh = _ecef_to_geodetic_import(*center)
        return center, pitch, yaw, dist

    crs = None
    if crs_auth:
        crs = QgsCoordinateReferenceSystem(crs_auth)
        if not crs.isValid():
            crs = None
    if crs is None:
        crs = ms.crs() if ms.crs().isValid() else proj.crs()
    tr = QgsCoordinateTransform(
        QgsCoordinateReferenceSystem("EPSG:4326"), crs, proj)
    pt = tr.transform(QgsPointXY(lon, lat))
    return (pt.x() - off_e, pt.y() - off_n, h - off_u), pitch, yaw, dist


def _apply_3d_camera(canvas, ms, cam, proj, warnings):
    """cam:QGIS3D 行を既存/新規3D Viewのカメラ姿勢へ復元する。"""
    if not cam.get("dist"):
        warnings.append(
            "cam:QGIS3D は旧形式(distなし)のため正確な3Dカメラ復元不可")
        return False
    try:
        import qgis._3d as q3d
        from qgis.core import QgsVector3D
        solved = _camera_center_from_export(cam, ms, proj)
        if solved is None:
            return False
        center, pitch, yaw, dist = solved
        world = ms.mapToWorldCoordinates(QgsVector3D(*center))
        pose = q3d.QgsCameraPose()
        pose.setCenterPoint(world)
        pose.setDistanceFromCenterPoint(float(dist))
        pose.setPitchAngle(float(pitch))
        pose.setHeadingAngle(float(yaw))
        canvas.cameraController().setCameraPose(pose)
        return True
    except Exception as e:
        warnings.append("cam:QGIS3D 復元失敗: {0}".format(e))
        return False


def _apply_3d_scene_to_canvas(canvas, ms, doc, proj, imported, warnings,
                              base=""):
    """1つの 3D canvas へ terrain/scene3d/light/camera/layers を適用する。"""
    applied = {"layers": 0, "terrain": False, "lights": 0,
               "scene": False, "camera": False}
    terrain = doc.get("terrain") or {}
    terrain_opts = terrain.get("opts") or {}
    scene = doc.get("scene3d") or {}
    scene_opts = scene.get("opts") or {}

    # globe=on の CRS 変更は terrain 生成より先に行う。
    # terrain 適用後に CRS を変えると generator が作り直され、
    # QGIS 4.4 の quantized-mesh 再ロード経路で crash リスクが増える。
    try:
        from qgis.core import QgsCoordinateReferenceSystem
        if str(scene_opts.get("globe") or "").lower() in ("on", "true", "1"):
            cur_auth = ""
            try:
                cur_auth = ms.crs().authid()
            except Exception:  # nosec B110  # crs未取得の許容
                pass
            if cur_auth != "EPSG:4978":
                ms.setCrs(QgsCoordinateReferenceSystem("EPSG:4978"))
    except Exception as e:
        warnings.append("scene3d globe CRS 設定失敗: {0}".format(e))

    # layers= 指定時はその一覧を正確に復元。無指定時は既存3D Viewへ
    # 取り込んだ表示レイヤをマージする(少なくとも3dtilesが3Dへ出る)。
    try:
        if terrain_opts.get("layers"):
            wanted = []
            for title in _decode_3d_list(terrain_opts.get("layers")):
                layer = _find_imported_or_project_layer(
                    title, imported, proj)
                if layer is not None and layer not in wanted:
                    wanted.append(layer)
                elif layer is None:
                    warnings.append(
                        "terrain layers: レイヤが見つからない: {0}".format(
                            title))
            ms.setLayers(wanted)
            applied["layers"] = len(wanted)
        else:
            current = list(ms.layers() or [])
            merged = list(current)
            for _title, layer, visible in imported:
                if visible and layer not in merged:
                    merged.append(layer)
            if len(merged) != len(current):
                ms.setLayers(merged)
            applied["layers"] = len(merged)
    except Exception as e:
        warnings.append("3D layers/ドレープ設定失敗: {0}".format(e))

    if terrain:
        try:
            applied["terrain"] = _apply_terrain_to_settings(
                ms, terrain, imported, proj, warnings, base=base)
        except Exception as e:
            warnings.append("terrain 復元失敗: {0}".format(e))

    # shadow/SSAO の XML 往復では現在の <lights> も一緒に保存される。
    # そのため光源は scene3d 適用より先に復元し、shadow-rendering の
    # light-source が復元済み光源IDへ張り替えられるようにする。
    if doc.get("lights"):
        try:
            applied["lights"] = _apply_lights_to_settings(
                ms, doc.get("lights"), warnings)
        except Exception as e:
            warnings.append("light 復元失敗: {0}".format(e))

    if scene:
        try:
            from qgis.PyQt.QtGui import QColor
            if scene_opts.get("background"):
                ms.setBackgroundColor(
                    QColor(str(scene_opts.get("background"))))
            if scene_opts.get("skybox") is not None and hasattr(
                    ms, "setIsSkyboxEnabled"):
                ms.setIsSkyboxEnabled(
                    str(scene_opts.get("skybox")).lower()
                    in ("on", "true", "1"))
            if scene_opts.get("edl") is not None:
                ms.setEyeDomeLightingEnabled(
                    str(scene_opts.get("edl")).lower() in ("on", "true", "1"))
            # shadow/SSAO は公開 setter が無いが、Qgs3DMapSettings の
            # XML 往復で属性だけを書き換えて復元できる(QGIS 4.4実機確認)。
            _apply_scene_effects_xml(ms, scene_opts, warnings, proj)
            applied["scene"] = True
        except Exception as e:
            warnings.append("scene3d 復元失敗: {0}".format(e))

    cam3d = next(
        (c for c in doc.get("cams") or []
         if str(c.get("name") or "").startswith("QGIS3D")), None)
    if cam3d:
        applied["camera"] = _apply_3d_camera(
            canvas, ms, cam3d, proj, warnings)
    return applied


def _apply_3d_scene(doc, proj, iface, imported, warnings, report, base=""):
    """terrain:/scene3d:/light: と 3D View の layers(ドレープ)を復元する。

    QGIS 3D View のレイヤ一覧は2Dレイヤツリーと独立している。そのため
    QgsTiledSceneLayer3DRenderer を付けただけでは、既に開いている3D Viewへ
    レイヤが登録されず描画されない。ここで取込レイヤを各ビューの
    ``Qgs3DMapSettings.layers`` へマージし、terrain ``layers=`` があれば
    その一覧を正確に再構成する。ラスタ/2Dベクターは地形テクスチャとして
    ドレープされ、3D Tiles/点群は各々の3Dレンダラで描画される。

    terrain 設定は 3D View ごとに独立しているため、開いている全ビューへ
    適用する。どのビューを見ても同じ地形になることが期待されるためである。
    """
    has_meta = bool(doc.get("terrain") or doc.get("scene3d")
                    or doc.get("lights"))
    if not imported and not has_meta:
        return
    canvases = []
    try:
        if iface is not None and hasattr(iface, "mapCanvases3D"):
            canvases = [c for c in iface.mapCanvases3D()
                        if _valid_3d_canvas(c)]
    except Exception:  # nosec B110  # 3D未搭載/UI状態差異の許容
        canvases = []
    canvas_created = False
    if not canvases and has_meta:
        canvas = _first_3d_canvas(
            iface, create=True,
            name=((doc.get("scene3d") or {}).get("title") or "3D"))
        if canvas is not None and _valid_3d_canvas(canvas):
            canvases = [canvas]
            canvas_created = True
    if not canvases:
        if has_meta:
            warnings.append(
                "3Dシーン設定あり: 3D Viewを開けないため未適用")
        return

    aggregate = {"layers": 0, "terrain": False, "lights": 0,
                 "scene": False, "camera": False,
                 "canvas_created": canvas_created,
                 "canvas_count": len(canvases)}
    for canvas in canvases:
        try:
            ms = canvas.mapSettings()
        except Exception as e:
            warnings.append("3D View設定取得失敗: {0}".format(e))
            continue
        if ms is None:
            warnings.append("3D View設定取得失敗: mapSettings=None")
            continue
        try:
            per = _apply_3d_scene_to_canvas(
                canvas, ms, doc, proj, imported, warnings, base=base)
        except Exception as e:
            warnings.append("3Dシーン復元失敗(1ビュー): {0}".format(e))
            continue
        aggregate["layers"] = max(aggregate["layers"], per["layers"])
        aggregate["terrain"] = aggregate["terrain"] or per["terrain"]
        aggregate["lights"] = max(aggregate["lights"], per["lights"])
        aggregate["scene"] = aggregate["scene"] or per["scene"]
        aggregate["camera"] = aggregate["camera"] or per["camera"]
    report["scene3d"] = aggregate


def _find_layer_node_by_title(root, title):
    """``.kasc`` の groups/leaf タイトルから QgsLayerTreeLayer を探す。"""
    groups = _title_group_specs(title)
    leaf = _title_leaf(title)
    parent = _find_group(root, groups) if groups else root
    if parent is not None:
        for ch in parent.children():
            if _is_group_node(ch):
                continue
            try:
                if ch.name() == leaf or (
                        ch.layer() is not None
                        and ch.layer().name() == leaf):
                    return ch
            except Exception:  # nosec B110  # QGIS版差異の許容
                pass
    # グループ解釈に失敗した場合のフォールバック(同名は先勝ち)
    stack = [root]
    while stack:
        node = stack.pop(0)
        for ch in node.children():
            if _is_group_node(ch):
                stack.append(ch)
                continue
            try:
                if ch.name() == leaf or (
                        ch.layer() is not None
                        and ch.layer().name() == leaf):
                    return ch
            except Exception:  # nosec B110  # QGIS版差異の許容
                pass
    return None


def _apply_legendnodes(doc, root, warnings, report):
    """legendnode: 行を凡例カスタマイズとして復元する。

    形式は kasugai_export._legend_node_line と対応:
    ``legendnode: title | order=1,0 | label0=表示名 | title=凡例名``。
    """
    from qgis.core import QgsMapLayerLegendUtils
    applied = 0
    for item in doc.get("legendnodes") or []:
        node = _find_layer_node_by_title(root, item.get("title") or "")
        if node is None:
            warnings.append(
                "legendnode: レイヤが見つからない: {0}".format(
                    item.get("title") or ""))
            continue
        opts = item.get("opts") or {}
        try:
            order_s = opts.get("order")
            if order_s:
                order = [int(x) for x in str(order_s).split(",")
                         if str(x).strip() != ""]
                if order:
                    QgsMapLayerLegendUtils.setLegendNodeOrder(node, order)
            for key, val in sorted(opts.items()):
                m = re.match(r"^label(\d+)$", key)
                if m:
                    QgsMapLayerLegendUtils.setLegendNodeUserLabel(
                        node, int(m.group(1)), val)
            if opts.get("title"):
                node.setCustomProperty(
                    "legend/title-label", opts["title"])
            applied += 1
        except Exception as e:
            warnings.append(
                "legendnode 適用失敗 {0}: {1}".format(
                    item.get("title") or "", e))
    report["legendnodes"] = applied


def _apply_themes(doc, proj, root, warnings, report):
    """theme: 行をマップテーマとして登録する(タイトル一致分のみ)。"""
    from qgis.core import QgsMapThemeCollection
    coll = proj.mapThemeCollection()
    if coll is None:
        warnings.append("mapThemeCollection が無い")
        return
    # プロジェクト内レイヤをタイトル(フルパス+リーフ名、
    # NFKC正規化キー)で索引。.kasc 側の表記揺れ(全半角・空白・
    # グループパス有無)を吸収する
    title_map = {}
    for lid, lyr in proj.mapLayers().items():
        node = root.findLayer(lid)
        if node is None:
            continue
        names = {lyr.name()}
        # ツリーパスを復元してフルタイトルも索引に入れる
        path = []
        p = node.parent()
        while p is not None and p != root:
            path.insert(0, p.name())
            p = p.parent()
        if path:
            names.add("/".join(path + [lyr.name()]))
        for n in names:
            title_map.setdefault(_norm_title(n), lyr)
    for theme in doc["themes"]:
        name = theme["name"] or "imported"
        wanted = set()
        for t in theme["layers"]:
            if not t:
                continue
            wanted.add(_norm_title(t))
            wanted.add(_norm_title(_title_leaf(t)))
        wanted.discard("")
        if not wanted:
            warnings.append(
                "theme '{0}': レイヤ指定なし(空テーマ)".format(name))
            continue
        record = QgsMapThemeCollection.MapThemeRecord()
        try:
            record.setHasCheckedStateInfo(True)
        except Exception:  # nosec B110  # QGIS版差異の許容
            pass
        any_hit = False
        for lid, lyr in proj.mapLayers().items():
            checked = _norm_title(lyr.name()) in wanted or any(
                title_map.get(t) is lyr for t in wanted)
            if checked:
                any_hit = True
            try:
                lr = QgsMapThemeCollection.MapThemeLayerRecord(
                    lyr, checked)
            except TypeError:
                lr = QgsMapThemeCollection.MapThemeLayerRecord(lyr)
                try:
                    lr.isVisible = bool(checked)
                except Exception:  # nosec B110  # 設計上の許容
                    pass
            record.addLayerRecord(lr)
        if not any_hit:
            warnings.append(
                "theme '{0}': タイトル一致レイヤ無し".format(name))
            continue
        coll.insert(name, record)
        report["themes"].append(name)
