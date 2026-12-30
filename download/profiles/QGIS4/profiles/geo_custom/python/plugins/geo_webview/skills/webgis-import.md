# 既存 WebGIS の QGIS への取り込み

既存の WebGIS(KASUGAI Canvas の .kasc+canvas_data/、XYZ/WMS/WFS 等の Web 地図ソース、MapLibre style.json)を QGIS プロジェクトへ再構成し、kasugaiExport で Canvas へ再送出する手順。
use_when: ユーザーが既存 WebGIS/.kasc の QGIS への取り込み・変換・Canvas への移行を依頼したとき

## 基本方針

- **QGIS を「万能アダプタ」として使う**。Web 側のソースはほぼ GDAL/OGR か QgsRasterLayer/QgsVectorLayer/QgsVectorTileLayer/QgsTiledSceneLayer で読める
- 取り込み → 確認/調整 → `kasugaiExport` で再送出、が「既存 WebGIS → KASUGAI Canvas」変換の往路。往路の形式変換・スタイル制約は `webgis-convert` スキルに従う
- `.kasc` が正本の場合は専用ブリッジ(`kascInspect`/`kascImport`)を最優先で使う。個別ソースの拾い上げは `qgis_pyeval` レシピで対応。人の手操作では geo_webview パネルの **連携** タブにある **KASC Import** グループ(Inspect/Import)が同じ backend を呼ぶ

## .kasc+canvas_data/ の取り込み(最優先)

```
qgis_bridge_call plugin_id="geo_webview" method="kascInspect"
                 args=["<.kasc パス or URL>"]
```
dry run。行タイプ別集計・参照解決・未対応行を確認してから実行する。

```
qgis_bridge_call plugin_id="geo_webview" method="kascImport"
                 args=[{"source": "<.kasc パス or URL>",
                        "add_to_project": true,
                        "only_visible": false,
                        "apply_camera": true,
                        "group_prefix": "取込み",
                        "replace": true}]
```

- **`replace: true` を推奨** — 同じ .kasc の再取り込みで前回分が残らない(取込レイヤは `kasc_source` カスタムプロパティで識別され、前回分+空の取込グループを除去してから追加。応答の `replaced` に除去数)。`false` なら従来通り追加重複する

復元されるもの:

- **レイヤ**: `xyz:`/`base:`→XYZ、`wms:`/`wmts:`→WMS、`geojson:`/`gpkg:`/`geoparquet:`/`flatgeobuf:`/`shp:`/`kml:`→ベクター、`duckdb:`/`csv:`/`tsv:`→delimitedtext(ローカル)、`sql:`/`ogrsql:`→クエリ結果ベクター(SELECT 実行結果を GeoJSON 化して読込)、`mvt:`→ベクタータイル、`wfs:`→QGIS WFS プロバイダ(`typename=`/`typenames=`/`layer=`/`name=` を typename へ、`version=`・`srsname=` を URI へ適用。typename 系が無い場合は OGR `WFS:` 経由へフォールバック)、`pmtiles:`→MVT は OGR vector layer(タイル地物展開・`layers=` の先頭または metadata 先頭 source layer。複数 layer の1レイヤ化は未対応で警告)、raster PMTiles(PNG/JPEG/WebP)は GDAL 3.14+ でラスタ(AVIF/MLT/brotli圧縮は未対応として明示警告)、`3dtiles:`→TiledScene(通常は `cesiumtiles`、末尾 `layer.json`/`provider=quantizedmesh` は `quantizedmesh` + `QgsTiledSceneLayer3DRenderer`)、`geotiff:`/`image:`→ラスタ、`fly_geojson:`→ベクター。`wms:`/`wmts:` の `proxy=on` は QGIS 側の描画指定ではないためプロバイダURIへは適用せず、Canvas 再送出用に `kasugai_opts` へ保持する(Lizmap URL の再送出では既定 `proxy=on` が付く)
- **表示設定**: `style=`(.qml・リモートは一時DLで適用)・`minScale=`/`maxScale=`(縮尺表示)・`opacity=`・`where=`→subsetString・`attr=`/裸出典→attribution・`bbox=`→マップクリッピング領域・`| off`・タイトルの `/` → グループ(`//`=排他。同名の通常グループとは別ノード)・`group:` 折りたたみ・`theme:`→マップテーマ(タイトルはNFKC正規化+リーフ名照合)・`bookmark:`→ブックマーク・`cam:`→キャンバス中心/縮尺/回転・`var:`→QgsProject customVariables(既存変数は残し同名のみ上書き)。`base:` は正規グループ「背景図」へ集約し、サブグループを保ったまま排他選択として復元する
- **QML**: `loadNamedStyle(..., AllStyleCategories)` で読み戻し、シンボロジだけでなくラベリング・3Dシンボロジ・フォーム/フィールド設定・属性テーブル設定・カスタムプロパティ・地図チップ・時間/標高設定・条件付きスタイルを可能な範囲で復元する。canvas_data/ 内の相対シンボル画像は実在ファイルへ解決する
- **3Dシーン**: `cam:QGIS3D`→3Dカメラ、`terrain:`→flat/dem/online/mesh/quantizedmesh 地形・標高レイヤ・`layers=` ドレープ対象・垂直誇張/解像度/スカート/テクスチャ/地形誤差、`scene3d:`→背景・スカイボックス・EDL・影・SSAO、`light:`→平行光源、`legendnode:`→凡例ノード順/表示名/凡例タイトル。既存3D View が無く terrain/scene3d/light がある場合は3D Viewを作成する。3D Tiles は既存3D Viewへも登録し、後から開く3D Viewでは renderer3D 経由で描画される
- **DEMグループ**: Import 既定では Canvas の公開 DEM プリセットを `DEM` グループへ非表示 URL レイヤとして登録する。Re:Earth Terrain 2件は terrain elevation に使える `quantizedmesh`、地理院 5m+10m(DEM5A/B/C・10B)と1m(DEM1A)は地理院独自RGBのため参考用 XYZ ラスタ。`terrain: url=` の quantized-mesh endpoint も必要に応じて登録し、`register_dem=False` で抑止できる。`terrain:` は QGIS 3D View の terrain elevation へ適用され、同一 URL がプリセット/既存 terrain ソースとして登録済みなら重複追加せず再利用する。旧形式の `3dtiles: DEM/... quantizedmesh` 行も terrain ソースとして解釈する。QGIS → Canvas エクスポート/Live KASC ではルート `DEM` グループの quantized-mesh を通常 `3dtiles:` へ出さず、source endpoint/複製参照を `terrain: url=` へ保持する

補足: QGIS 4.4 で 2D レイヤーをドレープできるのは terrain surface のみ。`3dtiles:` が quantized-mesh 地形なら `terrain: ... generator=quantizedmesh ... layers=...` でその面へドレープできるが、建物・写真測量モデル等の通常の Cesium 3D Tiles メッシュへの直接ドレープ(CLAMP_TO_3D_TILE 相当)は QGIS API 未対応。`elevation=` 省略時は URL一致・プリセット以外の取込 quantizedmesh・Canvas 既定 Re:Earth Terrain(楕円体高)の順で自動選択する。

- 応答の `skipped`/`warnings` を必ず確認 — Canvas専用オプション(extrude/time/heat/cluster・3dtiles の tilestyle/tilecolor/tileshow/tilepointsize/sse/edl/tileopts/vectorgeojson/vectorclassonly/vectorkeeppositions/vectorblend/featureshow/featurehide/operation/pointcolor/meshcolor/loader/deckopts/ground/zoffset/ionkey/clippoly/clipinverse/customshader/colorblend/blendamount/debug/tiletime/foveated/foveatedcone/foveatedmin/foveateddelay/pcshade・ベクターの scaledist/transldist/pixoffdist/splitdir/strot/subregion/render・クエリ系の limit/columns/cols/covering/gpkgstyle/nocache/key/fgx/sidecar、取得プロキシ proxy=(クエリ系と wms:/wmts: タイル画像で使用)・mvt スタイルの fill/stroke/color/width/radius・geotiff の mode/maxsize/band(s)/resample/colormap/hillshade/stretch/min/max/nodata 等・image の corners/quad・model の h/scale/heading/pitch/roll/modelopts 等・fly_geojson の speed/step/loop/view 等・wms/wmts/tile 系の infoformat/transparent/matrixset/matrixprefix/maximumlevel/minimumlevel/bounds/extent・WMS 任意パラメータ querylayers/featurecount/feature_count/legendformat/bgcolor/elevation/exceptions/sld/sld_body/sldbody/dim_<名前>(time= は既存のCanvas専用時間キーとして保持)・汎用の legend_order/filter_*)は QGIS 表示属性へは未適用だが、再送出用に `kasugai_opts` カスタムプロパティへ保持される。Canvas 側パーサのエイリアス名(vectorgj/vectorclassificationonly/vectorkeepdecodedpositions/featurelayershow/featurelayerhide/pointsize/heatmap/timeend/timespan/geometry/lng/qml・mvt の circle/linewidth/pointradius)も綴りのまま保持し、`attribution=` は `attr=`・`srclayers=`/`sourcelayers=` は `layers=` の別名として適用される。`layers=`/`srclayers=`/`sourcelayers=` は wms/wmts/pmtiles で適用済みのため保持しない(二重送出防止)が、QGIS 側で未適用の `mvt:` 行では保持対象にする。さらに WFS GetFeature クエリのうち count/maxfeatures/paging/startindex/cql_filter/cqlfilter/propertyname/propertynames/props/outputformat(typename/typenames/name/version/srsname は WFS プロバイダURIへ適用済みで `_wfs_ref` が再送出するため保持しない)、polyline: の factor/precision/geometrylayout/layout、gml: の axisorder、Leaflet 系タイル/ベクターのパススルー(tms/zoomreverse/detectretina/nowrap/updatewhenidle/updatewhenzooming/zoomoffset/updateinterval/keepbuffer/zindex/subdomains/errortileurl/referrerpolicy/classname/crossorigin/interactive/uppercase/crs/fillrule/smoothfactor/noclip/renderer)と Leaflet プラグイン系サブオプション(markercluster の clusterradius/clusterdisableat/clustercoverage/clusterzoomonclick/clusterspiderfy/clustersingle/clusterchunked、heatLayer の heatradius/heatblur/heatminopacity/heatmaxzoom/heatmax/heatgradient、marker の zindexoffset/riseonhover/markeropacity、imageOverlay の alt/erroroverlayurl、renderer=canvas 時の rendertolerance)と MapLibre 固有オプション(ラスタ色調整 brightness/brightness-min/bmin/brightness-max/bmax/contrast/hue-rotate/hue/saturation/fade-duration/resampling、ベクターの mlfilter/mlround、fill-extrusion の roofcolor/roofheight/aoground/aogroundradius/aowall/aowallradius)、Navara ベクターの fill_opacity/stroke_opacity/marker_color も保持対象。`tilesize=`(wmts 以外)、`layer=`(wmts・wfs 以外)、`minzoom=`/`maxzoom=`(wms/wmts のみ)、`version=`(wms・wfs 以外)、`table=`(gpkg/geopackage 以外)は適用済みの型で二重送出を避ける条件付き保持で、Cesium が大小文字を区別するタイル系キーは minZoom/maxZoom/minimumLevel/maximumLevel の正規綴りで保持する

- **メタ行の往復**: `plugin:`/`info:`/`legend:`/`default_style:`/`live:`/`background:`/`searchtab:`/`view:`/`html:`/`portal:`/`link:`/`yahooappid:`/`cloud:` 等の QGIS 属性へ対応しないメタ行は、元の行文字列を `meta_lines` としてプロジェクト `kasc/meta` へ保持し、再エクスポート(`kasugaiExport`)と `/live/kasc` でそのまま再送出される。`terrain:`/`scene3d:`/`light:`/`cam:`/`theme:`/`group:`/`legendnode:`/`bookmark:`/`fly_geojson:`/`var:` は QGIS 状態から再導出されるため保持分は除外し、出力済みの行(同一行・同名 `plugin:` 行)は重複送出しない。`/live/kasc` は自前出力の `live:`/`title:` を優先する

## .kasc 以外の Web ソース(qgis_pyeval レシピ)

```python
from qgis.core import (QgsRasterLayer, QgsVectorLayer,
                       QgsVectorTileLayer, QgsTiledSceneLayer,
                       QgsProject, QgsRectangle, QgsCoordinateReferenceSystem)
from urllib.parse import quote

# XYZ タイル(url内&はエンコード必須。{z}は%7Bz%7Dでも可)
lyr = QgsRasterLayer(
    "type=xyz&url={0}&zmin=2&zmax=18".format(
        quote("https://example.com/{z}/{x}/{y}.png", safe="")),
    "背景図", "wms")

# WMS(uri は url= を最後に)
QgsRasterLayer(
    "crs=EPSG:3857&format=image/png&layers=ortho&styles=&url=https://example.com/wms",
    "オルソ", "wms")

# WFS(WFSプロバイダ。typename 必須。kasugai_export._wfs_ref が
# wfs: 行として再送出できるのはこの URI 形式のみ。
# OGR "WFS:"+URL 形式でも読めるが providerType()=ogr になり往復しない)
from qgis.core import QgsDataSourceUri
u = QgsDataSourceUri()
u.setParam("url", "https://example.com/wfs")
u.setParam("typename", "ns:layer")   # version=/srsname= も必要に応じて
QgsVectorLayer(u.uri(), "地物", "WFS")

# ArcGIS REST(FeatureServer/MapServer)
QgsVectorLayer(
    "url='https://example.com/arcgis/rest/services/X/FeatureServer/0'",
    "フィーチャ", "arcgisfeatureserver")
QgsRasterLayer(
    "crs=EPSG:3857&format=PNG32&url=https://example.com/arcgis/rest/services/X/MapServer",
    "マップ", "arcgismapserver")

# ベクタータイル(MVT)
QgsVectorTileLayer(
    "type=xyz&url={0}&zmin=0&zmax=14".format(quote("https://example.com/{z}/{x}/{y}.mvt", safe="")),
    "MVT")

# PMTiles(MVTアーカイブ)。QGIS vector tile provider ではなく GDAL/OGR
# PMTiles driver の通常ベクターレイヤになる。複数 source layer がある場合は
# |layername= で1つ選ぶ(|option:ZOOM_LEVEL_AUTO=YES を推奨)
QgsVectorLayer(
    "/vsicurl/https://example.com/tiles.pmtiles|layername=water|option:ZOOM_LEVEL_AUTO=YES",
    "PMTiles", "ogr")

# 3D Tiles / 点群(QGIS4 の 3D Tiles プロバイダは cesiumtiles。
# remote は url=<percent-encoded>、local tileset.json は生パス)
QgsTiledSceneLayer(
    "url=" + quote("https://example.com/tileset.json", safe=""),
    "建物", "cesiumtiles")
QgsPointCloudLayer("https://example.com/ept.json", "点群", "ept")

QgsProject.instance().addMapLayer(lyr)
```

- **MapLibre `style.json`**: `sources` エントリごとに上の行を作る(raster→XYZ、vector→MVT、geojson→QgsVectorLayer)。`layers` の paint プロパティは QGIS シンボロジへ近似する(単純な fill/line/circle 色・幅のみ。`interpolate`/`match` 式は最頻値へ畳み込むか単一化)。複雑なスタイルは近似でよい旨ユーザーへ断る
- **縮尺表示**: Web 側のズーム帯(minzoom/maxzoom)は分母へ換算して `setScaleBasedVisibility(True)`+`setMinimumScale`/`setMaximumScale`。概算 `scale ≈ 559082264 / 2^zoom`(EPSG:3857・96dpi)
- 追加後は `qgis_bridge_call` → geo_driver `placeLayer`/`organizeLayers` で layer_org 標準配置へ載せる

## 検証と再送出

1. 取り込み → `qgis_screenshot` で元の WebGIS と見比べ(色・順序・表示)
2. `kascInspect`/`kascImport` の `skipped`/`warnings` を確認し、未対応ソースは個別レシピで補う
3. `qgis_bridge_call` → geo_webview `kasugaiExport` で `.kasc`+`canvas_data/` へ再送出(`webgis-convert` スキルの形式選定表・凡例/テキスト制約に従う)
4. 往復差分(失われたオプション・近似されたスタイル)をユーザーへ報告
