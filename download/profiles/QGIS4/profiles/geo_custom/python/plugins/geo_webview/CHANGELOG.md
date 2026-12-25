# 変更履歴(Changelog)

## 6.0.0

- **メジャーバージョンアップ: ローカル完結サーバー付き配布と完全 Web 化の到達** — QGIS プロジェクトのエクスポート物が、PC へのインストール不要・コーディング不要で「ローカル環境でも動くサーバー付き」の配布単位になった。エクスポートフォルダをそのままコピーするだけで、受け取った側は同梱 `canvas-server.exe` のダブルクリック一つで byte Range 対応ローカルサーバー+WebView2 地図アプリとして開ける。あわせて CDN ホスト版エンジンとの組み合わせでサーバーレスの完全 Web 公開(静的ホストへのアップロードのみ)にも到達した
  - canvas-server: フレームレス+カスタムタイトルバー(戻る/進む/リロード・最小化/最大化/閉じる、ドラッグ移動・リサイズ)。ページ全体がバーの下に収まる完全分離構造で、コンパス等の固定 UI が重ならない(Canvas 7.4.6)
  - 「ホスト版CDNで開く」は WebView2 内で直接遷移し、ブラウザの Local Network Access 制限を受けずに CDN エンジン+ローカルデータが動作
  - 内包エンジン(ローカル配置)なら外部通信なしの完全ローカル動作。ランチャーから1クリックで CDN から自動ダウンロード配置できる
  - エンジンは Cesium(3D)・MapLibre・OpenLayers・Leaflet・GSI Maps・Navara のマルチエンジンを KASUGAI Canvas 側で統一開発し、ブラウザだけでも WebView2 アプリでも同じ見た目で動く

## 5.4.4

- **「ホスト版CDNで開く」を同一タブ遷移に変更** — `target="_blank"` リンクは canvas-server の WebView2 では新規ウィンドウを開けず無反応になっていた。同一タブ遷移に変更し、WebView2 内で CDN エンジンが直接開くようにした(カスタムタイトルバーの◀ボタンでランチャーに戻れる)。ランチャー index.html とエンジンリダイレクトページの両方を修正。WebView2 内ではブラウザの Local Network Access 制限が発生せず、CDN エンジンからローカルデータをそのまま読み込めることを実機検証(Canvas 7.4.6 のタイトルバー完全分離とセット)

## 5.4.3

- **起動直後からプロジェクトが dirty になる問題を修正** — DEM プリセットの自動補完(`kasugai_auto_dem`)が空プロジェクト作成時・プロジェクト読込時に地形レイヤを自動追加し、プロジェクトが常に未保存状態になっていた。これにより起動後にプロジェクトを開く操作や終了のたびに「現在のプロジェクトを保存しますか?」が毎回出ていた。自動追加はユーザーの編集意図ではないため、追加前が clean なプロジェクトでは追加後に dirty フラグをクリアするように修正(追加前から dirty な場合は従来通り保持)

## 5.4.2

- **エクスポートランチャーを管理者向けページとして明確化** — 冒頭に管理者向け注記を追加し、一般ユーザーへはこのページではなく canvas-server や公開 URL の地図画面を案内する運用を明記。公開・配布・カスタマイズ系の詳細は `<details>` 折りたたみへ格納し、管理者は index.html を非公開にするだけで一般ユーザーから隠せる構成にした
- **UI カスタマイズ(ui.config.json)の案内をランチャーへ追加** — エクスポートルートに `ui.config.sample.json` を同梱し、これを `ui.config.json` へリネーム・編集するだけでタブ表示/非表示・コントロール初期値を調整できることを案内。内包エンジンでも CDN ホスト版でも同一ファイルが効く(Canvas 7.4.5 の kasc 隣接読み込み対応とセット)
- **9言語 i18n カタログへ追加キー登録** — 管理者注記・UI カスタマイズ案内分を `geo_webview.page` コンテキストへ登録

## 5.4.1

- **エクスポートランチャー index.html を目的別構成へ再設計** — 冒頭に「エクスポートとは何か(フォルダ一式=地図データ+.kasc+起動ページで完結し、そのままコピー/配布/アップロード可能)」の説明を追加し、表示経路を①このPCで今すぐ見る(canvas-server.exe 起動が最もかんたん)②KASUGAI Canvas アプリ連携③Web公開/配布 の目的別3系統に整理。エンジンカードは説明付き6エンジンをカード表示し、開く経路を `<engine>.html` リダイレクタ経由(エンジン自動探索+CDNフォールバックが効く)に一本化。file:// で直接開いた場合は canvas-server.exe の起動を最優先で案内し、http 配信下では即エンジン選択へ誘導
- **エンジン未検出ページを刷新** — エンジン本体(web/)が無い環境では、ホスト版エンジンで開くリンク(CDN・要インターネット)を6エンジン分の主役ボタンとして提示し、独自エンジン環境の構築案内を併記。「エンジンをダウンロードしてここに配置」ボタンを追加し、canvas-server.exe 経由で開いている場合は `/api/setup-engine` で canvas-engine.zip(約5.4MB)のダウンロード+展開+自動再読み込みまでワンクリックで行えるようにした。非対応環境では ZIP の直接ダウンロードへフォールバックし、手動展開の案内(技術詳細は details 折りたたみ)も表示
- **9言語 i18n カタログへ22キー追加** — ランチャー/リダイレクタ再設計分(ja/de/es/fr/it/pt/ru/zh/hi)を `geo_webview.page` コンテキストへ登録

## 5.4.0

- **byte Range 対応ミニサーバー canvas-server.exe をエクスポートへ添付** — `.kasc`+`canvas_data/` 出力時に、byte Range/HEAD/OPTIONS/CORS/Private Network Access 対応の単体静的サーバー(約2.3MB)を出力フォルダへ自動コピー。EXE のあるフォルダを `index.html` 既定で配信し、既定ポート 8090(占有時は連番)でブラウザを自動起動するため、ローカルでのサーバレス配信確認とローカルアプリとしての再配布が可能。探索順はプラグイン同梱 bin/ → インストール済み Canvas → GitHub 取得キャッシュで、取得不可でも警告のみでエクスポートは成功。`--port`/`--root`/`--no-browser` オプション対応
- **配信サーバーの byte Range 要件をドキュメントとランチャーへ明示** — FlatGeobuf/GeoParquet/PMTiles/COG は Range 読み前提で、非対応サーバーでは全件フォールバックとなる旨を、エクスポートランチャー index.html(route2/route3・9言語)と docs(spec.html 派生 Webタブ/SPEC.md)へ明記。確認コマンド `curl -r 0-99 -D -` の判定方法も併記

## 5.3.0

- **qgis-native 完全参照エクスポートを追加し Format 表示を機能順へ整理** — ベクター出力形式に内部値 `qgis` の qgis-native を追加。保存済み `.qgs` プロジェクトと同じ階層へ `.kasc` を出力し、参照可能なローカルベクター/GeoTIFF/3D Tiles/ローカル XYZ タイルを `canvas_data/` へ複写せず、深さ制限なしのプロジェクト相対パスで参照する（別ドライブ/UNC は `file:` URL フォールバック）。`.qml` サイドカーも原本参照できる場合は複写しない。ローカル Canvas アプリ側は外部プロジェクトの `dir` メタと `/api/local-file` 解決で `.kasc` 外の原本を読む。native/recommended/geojson の既定出力先は Canvas 連携の `QGIS_projects/<project>`（またはカスタム保存先）へ統一し、プロジェクト隣への既定出力は qgis-native と明示 `link_files=True` の後方互換経路に限定。Format コンボは機能順に `qgis-native (relative refs, no copy)` / `native (copy files as-is)` / `recommended (convert to FlatGeobuf)` / `geojson (convert for WebGIS interop)` へ整理し、9言語カタログ・SPEC/docs/skills を同期。単体テスト252件と実 QGIS→Cesium Canvas での相対パス原本参照を検証

## 5.2.11

- **KASC Import の日本語ローカル相対パスを修正** — `.kasc` が UTF-8 percent-encode した相対パスをローカルファイル解決時に decode し、Canvas から取り込んだ日本語名の GeoPackage 等が見つからずスキップされる問題を修正。HTTP(S) 配信では URL エンコードを維持

## 5.2.10

- **KASC Import の Canvas専用オプション保持へ MapLibre/Navara 固有サブオプションを追加** — `maplibre/app.js`・`navara/app.js` が `item.opts`(小文字化)経由で受け付ける正規オプション名の残存未収載分を `_canvas_only_keys` へ追加し、import→再エクスポートで欠落しないようにした。対象: ラスタ系行(xyz:/wms:/wmts:/image:)の色調整 `brightness`/`brightness-min`(`bmin`)/`brightness-max`(`bmax`)/`contrast`/`hue-rotate`(`hue`)/`saturation`/`fade-duration`/`resampling`(rasterPaintOpts → raster-* paint)、ベクターの `mlfilter`(MapLibre expression JSON 配列)/`mlround`(fill 角丸距離[m])、fill-extrusion の `roofcolor`/`roofheight`/`aoground`/`aogroundradius`/`aowall`/`aowallradius`(extrude= 時の屋根と ambient occlusion)、navara/app.js ベクターの `fill_opacity`/`stroke_opacity`/`marker_color`。QGIS 表示属性へは未適用のまま `kasugai_opts` へ保持し、「Canvas専用(未適用)」警告の対象にもする。単体テストに保持回帰を追加

## 5.2.9

- **KASC Import の Canvas専用オプション保持へ Leaflet プラグイン系サブオプションを追加** — `leaflet/app.js` が `item.opts`(小文字化)経由で受け付ける正規オプション名の残存未収載分を `_canvas_only_keys` へ追加し、import→再エクスポートで欠落しないようにした。対象: markercluster サブオプション `clusterradius`/`clusterdisableat`/`clustercoverage`/`clusterzoomonclick`/`clusterspiderfy`/`clustersingle`/`clusterchunked`(L.MarkerClusterGroup へ受渡)、ヒートマップ サブオプション `heatradius`/`heatblur`/`heatminopacity`/`heatmaxzoom`/`heatmax`/`heatgradient`(L.heatLayer へ受渡)、マーカー `zindexoffset`/`riseonhover`/`markeropacity`、`image:` 行の `alt`/`erroroverlayurl`(L.imageOverlay options)、ベクター行の `rendertolerance`(renderer=canvas 時の L.canvas tolerance)。QGIS 表示属性へは未適用のまま `kasugai_opts` へ保持し、「Canvas専用(未適用)」警告の対象にもする。単体テストに保持回帰を追加

## 5.2.8

- **KASC Import で保持するメタ行を再エクスポート/live kasc で再送出** — import 時に `kasc/meta` へ保存していた `plugin:`/`info:`/`legend:`/`default_style:`/`live:`/`background:`/`searchtab:` 等の純メタ行が、再エクスポート(`kasugaiExport`)と `/live/kasc` のどちらでも欠落していた問題を修正。`parse_kasc` がレイヤ行/`base:` 以外の全メタ行の元文字列を `meta_lines` として `kasc/meta` へ保持し、`kasugai_export._preserved_kasc_meta_lines` が QGIS 状態から再導出される行(`terrain:`/`scene3d:`/`light:`/`cam:`/`theme:`/`group:`/`legendnode:`/`bookmark:`/`fly_geojson:`)と出力済み行(同一行・同名 `plugin:` 行)を除いて行単位で再送出する。`/live/kasc` は自前出力の `live:`/`title:` を追加除外。旧形式の `kasc/meta` は `live:`/`plugin:`/`unsupported` 項目の `line` でフォールバック復元する

## 5.2.7

- **Open Canvas Main View の初期表示を高速化** — 別プロセス Qt WebEngine の起動経路を実測し、(1) QGIS 側から継承した `QTWEBENGINE_REMOTE_DEBUGGING=9222` が子プロセスの DevTools ポート競合を起こしていたため子プロセス側で除去、(2) off-the-record 起動で毎回 CDN モジュールを全件再取得していた問題へ named `QWebEngineProfile` + Disk HTTP cache を導入(複数 viewer 同時起動時は Win32 mutex で base+numbered profile(最大4枠)を占有させて競合回避)、(3) 起動 status report の一時ファイル名衝突による更新欠落を一意化+retry で解消、(4) 初回埋め込みで稀に出る一過性 `SetParent error 87` を成功後に error 表示へ残さないよう修正。(5) `/live/file` の許可判定をリクエスト毎に GUI スレッドへ直列化していたボトルネックを、レイヤソース/シンボル資産パス規則の短 TTL(2秒)キャッシュ化で除去し、GPKG/Shapefile 原本の並行配信を可能にした。実 QGIS(geo_custom・Cesium・dock モード)では active+WebGL+panel collapsed まで約2.5〜2.9秒、close 約0.2秒を確認

## 5.2.6

- **KASC Import の Canvas専用オプション保持へ FlatGeobuf 属性索引 sidecar を追加** — Canvas `shared/vector-load.js` の FlatGeobuf 4.8 sidecar 対応で確定した `fgx=`/`sidecar=` を `_canvas_only_keys` 保持対象へ追加し、import→再エクスポートで欠落しないようにした。QGIS 表示属性へは未適用のまま `kasugai_opts` へ保持する。`fgx=` は `<データURL>.fgx` 既定規約の明示上書きまたは無効化(`off`)に使う Canvas 側オプション

## 5.2.5

- **KASC Import の `polyline:` 行仕様を Canvas 側エンコードポリライン監査(2026-12-19)へ同期** — Canvas `shared/kasc.js`/`shared/vector-load.js` で確定した2点を取り込み: (1) `encodedpolyline:` を `polyline:` の明示別名として受理し内部型を正規形 `polyline` へ揃える(行文字列は `line` に原文保持、Canvas と同一規則)、(2) エンコード桁数指定 `precision=`(0〜10の整数・`10**precision` が倍率。`factor=` 直接指定が優先)を `_canvas_only_keys` 保持対象へ追加し import→再エクスポートで欠落しないようにした。`geometrylayout=`/`layout=`(XY/XYZ/XYM/XYZM)・`factor=` は 5.2.3 で保持済み。単体テストに `encodedpolyline:` 別名パースと `precision=` 保持の回帰を追加


## 5.2.4

- **KASC Import で `wfs:` 行を QGIS WFS プロバイダURIで取り込み `wfs:` 行として往復可能に** — 従来 `wfs:` 行は OGR `WFS:`+URL 形式で `QgsVectorLayer` 化していたため providerType()=ogr となり、再エクスポート側 `kasugai_export._wfs_ref` が `uri.param('typename')` を取れず FlatGeobuf 変換へフォールバックしていた(typename= 自体は kasugai_opts 保持済みだったが行種別が失われた)。取り込みを `QgsDataSourceUri`(url=/typename=/version=/srsname=)へ変更し、`typename=`(`typenames=`/`layer=`/`name=` の別名も受理)・`version=`(先頭が数字のもの)・`srsname=` を URI へ適用。適用済みキーは `_wfs_ref` が URI から再送出するため `kasugai_opts` 保持対象から外し二重送出を防止(`srsname=` は `_wfs_ref` でも再送出するよう追加)。`typename=` 未指定の `wfs:` 行は従来通り OGR `WFS:` 経由へフォールバック(警告付き)

## 5.2.3

- **KASC Import の Canvas専用オプション保持を WFS/タイル系クエリオプションと条件付き保持へ拡張** — `cesium/app.js`・`shared/mvt.js`・`shared/vector-load.js`・`leaflet/app.js` のオプション定義を網羅する追加監査で、正規オプション名の未収載分を補完した。無条件追加: WFS GetFeature クエリ `typename`/`typenames`/`name`/`count`/`maxfeatures`/`paging`/`startindex`/`srsname`/`cql_filter`/`cqlfilter`/`propertyname`/`propertynames`/`props`/`outputformat`(shared/vector-load.js `loadWfs`)、polyline: の `factor`/`geometrylayout`/`layout`、gml: の `axisorder`、Leaflet 系タイル/ベクターのパススルー `tms`/`zoomreverse`/`detectretina`/`nowrap`/`updatewhenidle`/`updatewhenzooming`/`zoomoffset`/`updateinterval`/`keepbuffer`/`zindex`/`subdomains`/`errortileurl`/`referrerpolicy`/`classname`/`crossorigin`/`interactive`/`uppercase`/`crs`/`fillrule`/`smoothfactor`/`noclip`/`renderer`。条件付き保持(適用・再送出済みの型では二重送出防止のため対象外): `tilesize=`(wmts 以外。wmts は tileDimensions として適用・再送出)、`layer=`(wmts 以外。wmts は layers として適用、wfs: では typename= の別名)、`minzoom=`/`maxzoom=`(wms/wmts のみ。xyz/tile/base/mvt/pmtiles では zmin/zmax へ適用済み)、`version=`(wms 以外)、`table=`(gpkg/geopackage 以外。duckdb: でも受付)。また Cesium のタイル系オプションは `key === "maxZoom"` のように大小文字を区別してパースするため、保持時に `minzoom`/`maxzoom`/`minimumlevel`/`maximumlevel` を正規綴り `minZoom`/`maxZoom`/`minimumLevel`/`maximumLevel` で出すよう正規化(小文字化される opts マップ経由の他エンジンも読める)

## 5.2.2

- **KASC Import の Canvas専用オプション保持で正規オプション名を網羅** — エイリアス名(5.2.1)に続き、Canvas 側パーサが受け付ける正規オプション名自体の未収載分を `_canvas_only_keys` へ追加し、import→再エクスポートで欠落しないようにした。対象: 3dtiles の `ionkey`/`clippoly`/`clipinverse`/`customshader`/`colorblend`/`blendamount`/`debug`/`foveated`/`foveatedcone`/`foveatedmin`/`foveateddelay`/`pcshade`/`tiletime`、gpkg の `limit`/`columns`/`cols`/`gpkgstyle`、flatgeobuf/fgb の `proxy`/`nocache`/`key`、duckdb の `columns`/`covering`/`proxy`、ベクター/duckdb/sql 行の `render`、mvt/pmtiles スタイルの `fill`/`stroke`/`color`/`width`/`radius` と別名 `linewidth`/`pointradius`。あわせて同じパーサ走査で確認した geotiff/cog レンダラ系(`mode`/`maxsize`/`maxpixels`/`size`/`band`/`bands`/`resample`/`colormap`/`pseudocolor`/`ramp`/`colormap-invert`/`invert`/`hillshade`/`shade`/`stretch`/`min`/`vmin`/`max`/`vmax`/`nodata`/`corners`/`quad`)、image の `corners`/`quad`、model の `h`/`height`/`scale`/`minimumpixelsize`/`heading`/`hdeg`/`d`/`pitch`/`p`/`roll`/`r`/`modelopts`/`modeloptions`、fly_geojson の `speed`/`s`/`step`/`loop`/`l`/`view`/`v`、wms/wmts/tile 系の `transparent`/`matrixset`/`matrixprefix`/`maximumlevel`/`minimumlevel`/`bounds`/`extent`、duckdb 別名 `geometry`/`lng`/`qml`、汎用 `legend_order`/`filter_*`(プレフィックス走査)も保持対象に追加。`layers=`/`srclayers=`/`sourcelayers=` は wms/wmts/pmtiles で適用済みのため保持対象にすると二重送出になるが、QGIS 側で未適用の `mvt:` 行のみ保持・警告対象にした

## 5.2.1

- **KASC Import の Canvas専用オプション保持で Canvas 側エイリアス名をカバー** — Canvas 側パーサ(cesium/app.js・shared/mvt.js)が受け付けるエイリアス名 `vectorgj`/`vectorclassificationonly`/`vectorkeepdecodedpositions`/`featurelayershow`/`featurelayerhide`/`pointsize`/`heatmap`/`timeend`/`timespan`/mvt の `circle` を `_canvas_only_keys` へ追加し、別名で書かれた .kasc も import→再エクスポートでオプションが欠落しないようにした(書かれた綴りのまま `kasugai_opts` へ保持)。適用済みオプションの別名も正規名と同じく扱う: `attribution=` は `attr=`(attribution 適用)、`srclayers=`/`sourcelayers=` は pmtiles の `layers=`(source layer 選択)として適用。保持一覧と「Canvas専用(未適用)」警告一覧を `_canvas_only_keys` に一元化し、今後の乖離を防止

## 5.2.0

- **KASC Import の Canvas専用オプション保持を拡充** — Canvas 側で追加された `3dtiles:` 行オプション(`tileopts`/`vectorgeojson`/`vectorclassonly`/`vectorkeeppositions`/`vectorblend`/`featureshow`/`featurehide`/`operation`/`pointcolor`/`meshcolor`/`loader`/`deckopts`/`ground`/`zoffset`)を `_canvas_only_keys` に追加し、QGIS 表示属性へ未適用でも `kasugai_opts` カスタムプロパティへ保持して再エクスポート時に復元できるようにした。「Canvas専用(未適用)」警告の対象にも追加。Canvas 側 `shared/kasc.js` 系(cesium/app.js・shared/deck-drape.js・shared/deck-ground.js・shared/mvt.js)のオプション拡張との同期

## 5.1.0

- **エクスポート index.html にエンジン選択カードを追加** — プロジェクト概要と Cesium / MapLibre / OpenLayers / Leaflet / GSI Maps / Navara の特徴を表示し、各エンジンの起動ページへ直接移動できるようにした。ランチャーをレスポンシブなカードUIに整理

## 5.0.0

- **メジャーバージョンアップ: Canvas タブ再編とドキュメント全面刷新の確定版** — 4.44.x〜4.45.0 で段階的に入れた以下の変更をまとめて 5.0.0 として確定: (1) 「連携」タブを「Canvas」タブへ再編し Live View / Main View の起動・表示モード(overlay/dock)・CDN 選択(stable/unstable/canvas/custom・参照ボタン付き)を1画面に集約、(2) パネルボタンをツールバーと同じアイコン+表記に統一、(3) ドキュメント全面刷新 — 実機スクリーンショット(ツールバー/Canvas タブ/Live View 別ウィンドウ/Main View 埋め込み)・ガイド画像・実演動画・必要なシステム節・実アイコン明示、(4) 画像クリック拡大ライトボックス(ホイールズーム・ドラッグパン)を全プラグイン docs に標準搭載

## 4.45.0

- **docs: 画像クリック拡大ライトボックス(ズーム・パン対応)＋画像の中央寄せ修正** — ドキュメントの画像をクリックすると全画面拡大し、ホイールでカーソル中心ズーム・ドラッグでパン・ダブルクリックで倍率切替・ESC/背景クリックで閉じるライトボックスを導入(Harness 共通機能として nav.js に標準搭載)。あわせて直近追加したスクリーンショットのインライン margin が CSS の中央寄せを潰していた問題を修正し、全スクリーンショットを中央表示に統一

## 4.44.9

- **docs: Live View の実画面スクリーンショットを追加** — ユーザー提供キャプチャ(別ウィンドウに Canvas 3Dビュー・レイヤパネル・コンパス・AIチャットが表示された状態)を `qgis-liveview-window.png` として追加し、`toolbar/2-LiveViewボタン.html` 冒頭に図1として掲載

## 4.44.8

- **docs: Main View スクリーンショットをタスクバー無しの実画面へ再差替** — ユーザー提供の新キャプチャ(QGIS ウィンドウのみ・dock モードで右ドックに Cesium 3D ビュー)へ `qgis-mainview-embedded.png` を差替

## 4.44.7

- **docs: Main View 埋め込みスクリーンショットをユーザー提供の実画面へ差替** — `qgis-mainview-embedded.png` を、dock モードで右側ドックに Cesium 3D ビュー(建物3D表示・コンパス・Cesium ion クレジット)が埋め込まれた現在の実稼働画面キャプチャへ差替。4.44.6 の自動キャプチャは QWidget.grab() では別プロセス埋め込みウィンドウが描画されず白く写る問題があったため、実際のスクリーンショットへ置換

## 4.44.6

- **docs: 実機スクリーンショット付きの分かりやすいドキュメントへ強化** — 稼働中の実 QGIS から実画面をキャプチャして3点を docs/images/ へ追加し各ページへ埋め込み: (1) `canvas-tab-panel.png`(Canvas タブの実画面全体)を use/1-2 使い方冒頭へ図1として掲載、(2) `qgis-toolbar-canvas-buttons.png`(ツールバーの2ボタンの実際の表示)を概要ページ「はじめかた」へ、(3) `qgis-mainview-embedded.png`(Main View で3D画面が QGIS 内に埋め込まれた実画面 1920x1068)を概要ページ図2と 3-MainViewボタン ページ図1へ掲載

## 4.44.5

- **docs: ツールバー概要ページへ「必要なシステム」節を追加** — Live View / Main View それぞれの動作要件を対比表で整理: Live View は WebGL 対応ブラウザのみで OS 不問・追加インストール不要、Main View は Windows 限定で QGIS 同梱 Python(PyQt6/QtWebEngine・通常は既定で揃う)と WebGL 対応 GPU が必要。既定(stable)ではインターネット経由の CDN ホスト版エンジンで動き Canvas アプリのインストールは不要であること、閉鎖網/オフライン・V5 ローカル連携・canvas モードでは切替やインストールが必要なこと、Canvas タブの CDN: コンボ(4.44.0 追加)での切替方法を明記

## 4.44.4

- **fix: CDN 参照ボタンを押してもフォルダ選択ダイアログが開かない問題を修正** — 根本原因はダイアログの親に `self.ui`（uic フォームクラス=QWidget ではない）を渡していたため TypeError でコンストラクタが失敗し、例外が静かに飲まれて無反応になっていたこと。親をドック自身（panel）へ修正し、あわせて Windows ネイティブダイアログが背面へ隠れる症例対策として `DontUseNativeDialog` を指定。Web タブ・Canvas タブ両方の参照ボタンが対象

## 4.44.3

- **fix: Canvas タブの CDN コンボでドロップダウン選択ボタンが見えない問題を修正** — editable コンボは矢印が小さく選択ボタンに見えないため、エンジン選択コンボと同じ非 editable の通常コンボへ変更。custom の実値は隣の値入力欄（参照ボタン付き）へ入れる構成のため editable である必要がなかった。旧形式（コンボへの URL/パス直書き）で保存された値は一時アイテムとして動的追加して表示を吸収

## 4.44.2

- **CDN 値入力欄へ参照ボタン(…)を追加し custom モードへ直接移行可能に** — Canvas タブと Web タブ両方の CDN 値入力欄の横に参照ボタンを追加。ローカルの web/ フォルダをダイアログで選ぶと値欄へパスが入り、固定モード(stable 等)の選択中でも自動で `custom` モードへ切り替わる(FILE モード=このサーバが `/<engine>/` で配信。閉鎖網・開発用)。http(s) URL は従来どおり値欄へ直接入力。従来は custom のパスを手入力するしかなかったため、フォルダ指定の導線を GUI 化した

## 4.44.1

- **Canvas タブのボタンをツールバーと同じアイコン＋文字へ統一** — `ライブビューを開く`/`メインビューを開く` だったパネルボタンを、ツールバーアクションと同じ `Open Canvas Live View`/`Open Canvas Main View` の表記へ変更し、実際のツールバーアイコン（icon_live_view.png/icon_main_view.png）をボタンへ表示。ユーザーがツールバーとパネルの操作を見た目で対応づけられるようにした。ソース文字列はツールバー側と同一キーを再利用するため翻訳も一致。不要になった旧キー（'Open Live View'/'Open Main View'）は9言語カタログから除去

## 4.44.0

- **Canvas タブへ Main View 操作と CDN 専用選択を追加・タブ名を「連携」から「Canvas」へ改名** — Canvas Live グループへ以下を追加: (1) 表示モードコンボ（Overlay on map canvas=地図キャンバスへ重ねる / Dock on right side=右側ドックに表示）＋ Open Main View ボタン — 埋め込み Main View の開閉トグルをパネルから直接操作でき、従来 bridge `canvasMainView` でしか選べなかった overlay/dock モードを GUI で選択可能に。(2) `CDN:` コンボ＋値入力欄 — エンジン供給元（stable/unstable/canvas/custom）をこのタブから直接選択でき、Web タブの CDN コンボと同じ QSettings を双方向同期（どちらで変更しても両方へ即時反映・値欄は解決先 URL を表示）。タブ名は内容（ビュー起動・追従・レイヤ追加・CDN 選択・KASC 取り込み）を正確に表す「Canvas」へ変更。新規文言は9言語カタログへ登録し、未登録だった 'Open Canvas Main View'/'Canvas Main View'/'Embedded Canvas view failed: {0}' の3キーもあわせて登録（実行時の英語フォールバックを解消）。ドキュメント（use/1-2・toolbar 各ページ・SPEC.md・nav.js）の「連携タブ」表記を「Canvas タブ」へ更新し、Main View 操作と CDN 選択の節を use/1-2 へ追加

## 4.43.7

- **docs: 実際のツールバーアイコンをドキュメントへ明示** — `icon_live_view.png`/`icon_main_view.png`（プラグイン本体と同じ32x32アイコン）を docs/images/ へ配置し、概要ページ「はじめかた」のボタン名・両ボタンページの導入文・use/1-2 対比表のヘッダへ実アイコン画像をインライン表示。ユーザーがツールバーで押すべきボタンを見た目で特定できるようにした

## 4.43.6

- **docs: ツールバー概要ページにデモ動画を追加** — `docs/images/qgis-3d-screen-live.mp4`（QGISの3D画面: 2D編集を即座に立体化する仕組み）をガイド画像（図1）の直下へ動画1として掲載。controls/muted/playsinline で index.html のデモ動画と同じ再生仕様

## 4.43.5

- **docs: ツールバー概要ページにガイド画像とモード比較表を追加** — `docs/images/qgis-3d-screen-guide.jpg`（QGIS 3D画面機能 完全ガイドのインフォグラフィック）を概要ページ冒頭へ図1として掲載し、「はじめかた」へ Live View/Main View の機能比較表（最適な環境・表示スタイル・主な用途）を追加

## 4.43.4

- **docs: ツールバーセクションを「QGISの3D画面」ユーザー視点へ再構築・連番整理** — 概要ページを `1-概要.html`（1. 概要 — QGISの3D画面）とし、ボタン別ページを `2-LiveViewボタン.html`（2. 3D画面を別ウィンドウで開く）・`3-MainViewボタン.html`（3. 3D画面をQGIS内に表示する）へ改番。3ページとも技術用語先行ではなくユーザー視点の紹介へ書き直し: 概要は「3D画面でできること/はじめかた/こんな場面に/QGIS本体の3Dビューとの違い」、各ボタンページは「開く・見る・編集する・閉じる」の操作観点と用途別使い方を主軸に据え、技術詳細は設定・ツール仕様節へ分離。use/1-2-Liveタブ.html からのリンクも新タイトルへ追随

## 4.43.3

- **docs: ツールバー概要ページを追加** — `docs/toolbar/0-概要.html` を新設。Open Canvas Live View / Open Canvas Main View を「QGIS に3D Tiles等の3D表示画面を追加する特別なボタン」として位置づけ、特別なボタンである理由（重い3Dコンテンツの高速表示メインブラウザ・エクスポート不要のlive接続・QGIS 4.x WebGL制限の回避）、利便性の整理表（ワンクリック3D化・編集即時反映・2運用スタイル・視点双方向追従・選択/追加連携・AI操作・アプリ未導入でも動作）、使い分け表、QGISネイティブ3D View との棲み分け、構成図（図T-1）を記述。両ボタンページからの相互リンクも追加

## 4.43.2

- **docs: ナビに「ツールバー」セクションを新設しボタン別詳細ページを追加** — `docs/toolbar/1-LiveViewボタン.html`（外部ブラウザ live ビュー・--app 専用ウィンドウ・エンジン選択・2画面運用）と `docs/toolbar/2-MainViewボタン.html`（別プロセス埋め込み・開閉トグル・overlay/dock・panel=collapsed+compass-only・二重起動/孤児プロセス防止・高速化）を新設し、左ナビで「タブ別機能」の前に「ツールバー」セクションとして配置。ナビ生成は build-plugin-docs.py の "<subdir>_tabs" 汎用サポートで行う

## 4.43.1

- **docs: ツールバーの2つの Canvas ビューボタン専用セクションを追加** — `docs/use/1-2-Liveタブ.html` に「ツールバーの2つの Canvas ビューボタン（Live View / Main View）」節を新設。Open Canvas Live View（外部ブラウザ・Chrome/Edge は --app 専用ウィンドウ・2画面運用）と Open Canvas Main View（別プロセス QtWebEngine の overlay 埋め込み・開閉トグル・panel=collapsed+compass-only・二重起動/孤児プロセス防止）の開き方・用途・エンジン指定・閉じ方の対比表と動作詳細を記述

## 4.43.0

- **KASC Import の PMTiles v3 仕様を Canvas と同期** — `pmtiles://` スキームを QGIS/GDAL 用に剥がして相対/絶対参照を解決し、先頭127バイトの v3 header から tileType/compression/minzoom/maxzoom を判定。MVT PMTiles は QGIS vector tile provider ではなく GDAL/OGR PMTiles driver の通常ベクターレイヤ(タイル地物展開・EPSG:3857)として取り込み、`layers=` の先頭または metadata 先頭 source layer を `|layername=`、`|option:ZOOM_LEVEL_AUTO=YES` で選択する。raster PMTiles(PNG/JPEG/WebP)は GDAL 3.14+ でラスタとして開き、古い GDAL・AVIF raster・MLT・brotli 圧縮は未対応理由を警告へ明示。複数 source layer の1レイヤ化は未対応として警告する

## 4.42.1

- **Open Canvas Main View の起動・終了を高速化** — 同一 engine/mode/URL で既に稼働中の open は再利用し、winId 公開・panel collapse・WebGL probe の固定待ち(600/350/1200ms)を除去。終了時は状態を持たない viewer を即時終了し、従来の graceful close timeout による 2〜3秒級の GUI ブロックを解消。report file は起動状態確立後 500ms 間隔へ下げ、ジオメトリ同期は実際にサイズ/位置が変わった時だけ Win32 `SetWindowPos`/`setGeometry` を実行し、status/report で WebGL renderer(ハードウェア加速の確認用)も取得できるようにする
- **埋め込み Canvas ホストの孤児プロセス防止** — ホストへ親 QGIS PID を渡し、Win32 synchronization handle で親終了を監視する。QGIS クラッシュ/強制終了やアンロード漏れで不可視の `pythonw.exe`+`QtWebEngineProcess.exe` が残り、複数 Canvas が裏で動き続ける問題を防止。close コマンド用の常時ファイルポーリングは廃止
- **Live sync の GUI フリーズ解消** — レイヤ/選択変更後の Canvas アプリ検出 `detect_kasugai()` を GUI スレッドで実行すると、Canvas アプリ未起動時に timeout(約1.5秒)だけ編集操作が止まっていた。push 通知は重複防止ロック付きの daemon worker へ移し、従来どおり `/live/live.json`・`/live/state` ポーリングを fallback として維持する

## 4.42.0

- **KASC Import で排他グループと通常グループを同名でも別ノードとして復元** — `A/B/レイヤ`（通常）と `A/B//レイヤ`（排他）が同じ `B` グループへ合成され、排他設定やレイヤ所属が混ざる問題を修正。グループパスを名前だけでなく regular/exclusive 種別付きで辿り、排他側だけ `mutually exclusive` を設定する。`base:`/`DEM` の固定グループも同名のユーザーグループと混ざらないよう種別を区別し、従来どおり末尾固定順を維持する
- **DEM グループを terrain ソース専用として往復** — QGIS のルート `DEM` グループ内にある quantized-mesh は、通常の表示用 `3dtiles:` 行ではなく `terrain: qgis | generator=quantizedmesh | ... | url=<endpoint>` としてエクスポート/Live KASC へ出力する。保存済み3Dビューの terrain 設定が無くても DEM グループの quantized-mesh から `terrain:` 行を合成し、Canvas 側へ地形 endpoint を引き渡す。逆取り込みでは `terrain:` が実際に QGIS 3D View の terrain elevation へ適用され、同じ quantized-mesh URL が DEM プリセット/既存 terrain ソースとして登録済みなら重複レイヤを追加せず既存レイヤを再利用する。旧形式の `3dtiles: DEM/... quantizedmesh` 行も表示レイヤではなく terrain ソースとして解釈し、terrain 行が無い場合は合成する

## 4.41.0

- **DEM/背景図グループの末尾固定順** — レイヤツリー末尾(下側)を上から `背景図` → `DEM` の順(末尾から見て `DEM` → `背景図`)に固定する。起動時 DEM 自動補完で `DEM` が先に存在していても、KASC Import の `base:` 復元や DEM 登録時に順序を正規化し、DEM が上位へ来て通常レイヤを隠す状態を防ぐ

## 4.40.1

- **plugins.qgis.org Bandit スキャン指摘の解消** — 4.39.0 で追加した Open Canvas Main View の埋め込みホスト/コントローラにある意図的な try/except/pass 23箇所へ `# nosec B110` を付記し、サイト側セキュリティスキャンで 4.40.0 が BLOCKED になる原因を解消。動作変更なし

## 4.40.0

- **起動時 DEM プリセット自動補完** — QGIS 起動直後の初期プロジェクト、およびプロジェクト読込/新規作成後に、レイヤツリーへ `DEM` グループが無い(または空)場合は公開 DEM プリセット群を非表示レイヤとして自動追加する。追加内容は KASC Import の DEM 登録と同じで、QGIS 3D View の terrain elevation に使える Re:Earth Terrain(楕円体高/標高、quantizedmesh)と、参考用の地理院 DEM5A/DEM5B/DEM5C/DEM10B/DEM1A XYZ タイル群。`QSettings GeoWebView/geo_webview kasugai_auto_dem=false` で自動補完を無効化できる
- **bridge `demPresets` を追加** — DEM グループの有無・レイヤ数・terrain 利用可能数を AI/外部制御から確認でき、`force=True` で不足時の補完を明示実行できる。DEM プリセット登録はカスタムプロパティ/ソース URL 照合で冪等化し、KASC Import と起動時補完が複数回走っても重複登録しない
- **Canvas Main View 向けナビゲーション表示改善** — `panel=collapsed` で開く埋め込み/ライブビューでも、Canvas 側のナビゲーションツールバーを完全折りたたみせず `compass-only`(方位コンパス+最小化ボタン)に留める。QGIS のメインモニタとして使う間も現在方位を常時確認できる(対応する Canvas 側変更は KASUGAI Canvas 7.3.2)

## 4.39.1

- **Open Canvas Main View のアイコンを専用化** — Live View と同じ `icon_live_view.png` を共用していて見分けがつかなかったため、モニターへ Cube が埋め込まれる専用アイコン `icon_main_view.png` を新規作成して切替

## 4.39.0


- **Open Canvas Main View を追加** — KASUGAI Canvas live ビューを QGIS の2Dメインキャンバス上へ埋め込む。QGIS 内蔵 WebEngine では Software 描画強制で WebGL が使えないため、別プロセスの QtWebEngine を起動して native window を Windows ネイティブ親付け(SetParent)で埋め込み、WebGL 有効のままメイン画面化する。起動時に子ウィンドウが一時HWNDを報告する競合を安定化済み。overlay 表示中は QGIS 2Dキャンバスの描画フラグを落として無駄な再描画CPUを止め、終了時に復帰する
- **Open Canvas Main View で QGIS パネルを隠さない** — overlay 開始時に QGIS 本体のドック/パネルを自動で非表示にする挙動は撤去。最小化するのは埋め込んだ Canvas 本体のレイヤパネルのみとし、`panel=collapsed` 付きURLで開く。埋め込みホスト側にもパネル collapse の互換適用を持たせ、CDN側が未更新でも同じ初期状態にする

## 4.38.2

- **plugins.qgis.org Bandit スキャン指摘の解消** — kasc_import.py の try/except/continue 2箇所で `# nosec` のテストID誤り(B110=pass用を continue に付記)によりサイト側スキャンで B112 指摘が出ていた問題を修正。`# nosec B112` へ正し、スキャン Issues 0 を目指す。動作変更なし

## 4.38.1

- **quantized-mesh terrain 自動適用のクラッシュ対策** — QGIS 4.4.0 で `terrain:` 復元時に QGIS 本体が access violation で落ちる問題(`QgsQuantizedMeshTerrainGenerator::setTerrain` 経路)へ対応。(1) 標高レイヤを解決できない場合は空の terrain settings を絶対に適用せず警告のみ残す(layer 未設定の quantized-mesh generator は native crash し得る)。(2) `maxterrainerror` 未指定時は quantized-mesh に限り安全側既定値 50 を使い、短期間の大量タイル要求による terrain 生成スレッドの負荷を下げる(明示指定時はその値を尊重)。(3) 適用前に `equals` で現行 terrain と同一なら再設定をスキップし、QGIS 既知の terrain 再ロード中クラッシュ(PR #54328 系)のリスクを減らす。(4) `scene3d: globe=on` の EPSG:4978 変更は terrain 生成より先に行い、CRS 変更に伴う generator 再作成を避ける
- **terrain/scene3d/light を全 3D View へ適用** — terrain 設定は 3D View ごとに独立しているのに、従来は最初の1ビューへしか適用されず、flat terrain の別ビューを開いていると「地形にDEMが出ない」状態になっていた。開いている全ての有効な 3D View へ同じ terrain/ドレープ/scene/light/camera を適用し、レポートへ `scene3d.canvas_count` を追加

## 4.38.0

- **KASC Import で Canvas DEM プリセットを DEM グループへ登録** — `.kasc` → QGIS 取り込み時に、Canvas の地形設定にある公開 DEM プリセットをレイヤツリーの `DEM` グループへ非表示 URL レイヤとして登録。Re:Earth Terrain(楕円体高/標高)は QGIS `quantizedmesh` レイヤとして terrain elevation に使え、地理院 5m+10m は DEM5A/DEM5B/DEM5C/DEM10B、1m は DEM1A の XYZ URL として登録する。地理院標高タイル PNG は地理院独自RGBのため QGIS 標準では terrain elevation に使わず参考用レイヤ扱いとし、`register_dem=False` で登録自体も抑止できる
- **3D View ライフサイクル防御を強化** — close/delete 途中や未初期化の3D canvas が `mapCanvases3D()` に残っている場合は再利用せず、有効な `mapSettings()` を持つ canvas だけへ3Dシーンを適用。Replace previous import で現行レイヤが削除対象なら残るレイヤへ先に切り替え、identify/属性系UIが削除済みレイヤを参照し続けるリスクも下げる。`scene3d.canvas_created` も実際の新規作成時だけ True になるよう修正
- **terrain: url= の往復を強化** — QGIS エクスポートでは quantized-mesh terrain の source endpoint/複製参照を Canvas 解釈可能な `terrain: url=`(末尾 `layer.json` を除く形式)へ保持し、逆取り込みでは `generator=` 省略で `url=` だけの行を quantized-mesh terrain とみなして endpoint を `layer.json` へ補正し `DEM` グループへ登録。`elevation=` 省略時は URL一致を優先し、プリセット以外の取込 quantizedmesh、Canvas 既定 Re:Earth Terrain(楕円体高)の順で自動選択するため、DEM プリセット常設後も Re:Earth の楕円体高/標高やカスタム endpoint を区別した往復を維持する

## 4.37.0

- **ベクター→XYZタイル焼き付けの既定を OFF に変更** — Canvas 側のビューポート連動クエリでベクター直接表示が高速化され、粗いタイルの引き伸ばし表示(ぼやけ)の弊害が大きくなったため。従来は未設定時 ON で地物数2,000件以上のレイヤが自動タイル化されていた。パネルの「XYZ tiles(高速表示)」チェックまたはレイヤ customProperty `kasugai_render` で従来通り有効化できる
- **タイル⇔ベクターの縮尺自動振り分け** — タイル化する場合、タイル zmax 相当の縮尺を境界に、引き側(粗い縮尺)はタイル・寄り側(詳細)はベクターへ表示が自動で切り替わるようになった。xyz 行へ `maxScale=`・ベクター行へ `minScale=` を出力し、従来の「ベクター行は常に `| off`」を廃止(レイヤ自体に縮尺設定がある場合はそちらを優先)。高ズームで粗いタイルが引き伸ばされてぼやける問題を解消する
- **KASC Import UI を Live 連携とまとめた「連携」タブへ追加** — `.kasc`+`canvas_data/` を QGIS プロジェクトへ逆取り込みする既存 backend(`kasc_import.py`・bridge `kascInspect`/`kascImport`)へ、パネルから直接操作できる連携タブ UI を追加。パス/URL 入力と参照ボタン、プロジェクト非変更の `Inspect`、QGIS へ再構成する `Import`、前回取込分の置換・`| off` 行除外・カメラ適用の各オプションを備え、処理は WebView/JS ではなく Python/backend に閉じ込める
- **KASC 逆取り込みの base:/3dtiles: 再構成を修正** — `base:` 候補はレイヤツリーでは正規グループ「背景図」へ集約し、タイトル由来のサブグループを保ったまま各グループを排他選択(mutually exclusive)へ設定。複数の表示候補がある不正な .kasc でも Canvas 側仕様に合わせ最初に読み込めた表示候補だけを ON にする。`3dtiles:` は QGIS 4 の正しい `cesiumtiles` プロバイダで開き、http(s) は `url=<percent-encoded>` URI・ローカルディレクトリは `tileset.json` へ解決することで、従来 `tiledscene` プロバイダ指定により読み込めなかった問題を修正
- **3D Tiles の KASC 逆取り込みを QGIS 3D View 対応へ拡張** — `cesiumtiles` で追加した tiled scene レイヤへ `QgsTiledSceneLayer3DRenderer` を明示設定し、QGIS プロジェクト上の2Dレイヤとして読み込めるだけでなく既存/新規の3Dビューで立体表示できるようにした。併せてエクスポート側も tiled scene レイヤの QML を `<slug>.qml` として出力し、`3dtiles:` 行へ `style=` を付与
- **quantized-mesh 地形タイルの往復と地形ドレープに対応** — `3dtiles:` 行で末尾 `layer.json` または `provider=quantizedmesh` を QGIS の `quantizedmesh` プロバイダで読み込み、`terrain: ... generator=quantizedmesh ... layers=...` でラスタ/2Dベクターをその地形面へドレープできるようにした。`elevation=` 省略時は取込済み quantizedmesh が1枚だけなら自動選択し、エクスポート側もローカル `layer.json` ツリー複製と `provider=quantizedmesh` 出力に対応。通常の Cesium 3D Tiles メッシュへの直接ドレープは QGIS 4.4 の API 上未対応であることを仕様へ明記
- **KASC 逆取り込みで QGIS 3D シーン設定を復元** — エクスポート済み `cam:QGIS3D` は同名/新規3Dビューへ `QgsCameraPose` として適用し、`terrain:` は `generator=flat|dem|online`・DEM標高レイヤ・`layers=` ドレープ対象・垂直誇張/解像度等を `Qgs3DMapSettings` へ復元。`scene3d:`/`light:` は背景・スカイボックス・EDL/SSAO/影・平行光源へ反映し、`legendnode:` は凡例ノード順・表示名・凡例タイトルを復元
- **QML スタイルのラウンドトリップを全スタイルカテゴリへ拡張** — `.qml` エクスポート/逆取り込みでシンボロジだけでなくラベリング・3Dシンボロジ・フォーム/フィールド設定・属性テーブル設定・カスタムプロパティ・地図チップ・時間/標高設定・条件付きスタイルを可能な範囲で保持。`.qml` 内のローカルシンボル画像参照は canvas_data/ 内の複製ファイルへ解決し、ラスタ/3Dタイル等ネイティブ参照レイヤでも style 出力が欠落しないよう修正
- **KASC 再取込時の3D参照クラッシュを修正** — `Replace previous import` / bridge `kascImport(replace=True)` で前回レイヤを除去する際、開いている3Dビューとレイアウト内3Dマップの `Qgs3DMapSettings` が旧レイヤ/terrain標高レイヤ参照を保持したまま残り、参照解体時に access violation となる問題を修正。削除前に該当レイヤを3D設定から除外し、DEM terrain 参照も flat terrain へ置換する。併せて2Dキャンバスの実行中描画は `stopRendering` でキャンセルし、ラスタ/タイル描画との重なりを抑止


## 4.36.2

- **Qt6 スコープ列挙型へ移行(plugins.qgis.org Qt6 Check 対応)** — Qt5 形式の列挙型参照12箇所をスコープ形式へ修正: `QgsWkbTypes.NoGeometry`→`QgsWkbTypes.Type.NoGeometry`(live_kasc/kasugai_export)、`QgsLayerTreeNode.NodeGroup`→`QgsLayerTreeNode.NodeType.NodeGroup`(kasc_import)、`QgsVectorFileWriter.NoError`→`QgsVectorFileWriter.WriterError.NoError`、`QgsExpressionNode.nt*`→`QgsExpressionNode.NodeType.nt*`(7箇所)、`QgsMapLayer.VectorLayer`→`QgsMapLayer.LayerType.VectorLayer`(reearth_cms)。動作変更なし

## 4.36.1

- **Live View の3Dカメラ位置セマンティクスを QGIS と Canvas で統一** — QGIS 側の `canvas.lon/lat` は従来通り「2D画面中央の地表点」、Canvas の正典 `latitude/longitude/height` は「カメラ空中位置」であることを明示し、Live 経路だけで相互変換を行うよう修正。Cesium/Navara の `Follow QGIS canvas` は QGIS 中心をカメラ位置へ直接置かず、現在 pitch/heading を保ったまま地表注視点からカメラ位置を逆算する。これにより傾斜表示時にブラウザ画面中央が数百km前方へ跳ぶ問題を解消。通常の静的 WebView/Export の `cam:` 解釈(カメラ位置)は変更しない
- **回転時の live 縮尺ずれを修正** — `/live/state` の `mpp3857` を `canvas.extent()` の axis-aligned bbox から求めていたため、回転時に見かけ幅が広がりズームが跳んでいた。`mapToPixel` で画面中央水平線の実幅を回転込みに求めて EPSG:3857 長さへ変換する方式へ変更。逆方向 `POST /live/camera` の zoom→scale も固定テーブルより現在の `scale/mpp3857` 比を優先し、回転の逆変換は `rotation=(-heading) mod 360` に統一
- **Canvas→QGIS 逆通知の実用上の欠落を修正** — Cesium の慣性移動で `moveEnd` が遅延/不発になるケースへ備え、Canvas 側は changed デバウンスでも通知する。送信ペイロードは `latitude/longitude` を画面中央地表点、`camera_latitude/longitude` をカメラ空中位置として分離し、QGIS 側は地表点をキャンバス中心へ適用する

## 4.36.0

- **通常 WebView/Export と Live View を完全分離** — 通常の `Export`・`▶ WebView`・bridge `kasugaiExport` が生成する `.kasc` は静的配信専用となり、`live:` 行と `live.json` を一切出力しなくなった。これにより、Live モードを開いていないのにエクスポート済み WebView が QGIS キャンバスへ追従し、画面が勝手に移動する問題を構造的に防止する。ライブ連携に入るのは `Open Live View` / bridge `liveView` が利用する `GET /live/kasc` 経路だけで、同経路は従来通り `live: <base> | follow` を出力する
- **旧 exported WebView live sync を廃止** — v4.9.0 系の `kasugai_live_sync` 設定による「最後のエクスポート先へ差分再エクスポートして WebView を Live 化する」従来モードを廃止。起動時に残存設定キーを除去し、`LiveSyncController` は明示的な Live View 稼働中だけ `/live/live.json` の rev/changed を更新する（エクスポートファイルは書き換えない）。bridge `liveSyncStart/Stop/Status/Flush` は Live View 用監視の明示制御として残るが、通常エクスポートを Live 化することはない
- **カメラ双方向追従を排他化** — `follow`(QGIS → Canvas)と `qgis_follow`(Canvas → QGIS)が同時 ON にならないよう `set_live_controls` で相互に OFF へ倒し、 Live タブ・`POST /live/controls`・bridge `liveSetControls` の全経路で双方向エコーによる振動・跳躍を抑止する
- **docs/SPEC 更新** — 静的エクスポートと explicit Live View の責務分離、出力フォルダに `live.json` を含まない仕様、follow/qgis_follow の排他ルールを反映

## 4.35.4

- **MAC 認証有効時も localhost を既定で許可** — `mac_auth_allow_loopback`(既定ON)を追加し、同一マシンからの loopback 接続(127.0.0.0/8・::1)は許可 MAC 未登録でも HTTP サーバーへアクセス可能にした。外部クライアントは従来通り登録 MAC が必要。共有タブに `Allow localhost without MAC authentication` チェックを追加し、設定ダイアログにも HTTP Server Access Control(MAC 認証・localhost バイパス・許可 MAC)を追加。bridge `macAuth`/`setSettings` でも `allow_loopback`/`mac_auth_allow_loopback` を取得・設定可能
- **エクスポート ZIP に起動 HTML を常に同梱** — オンデマンド ZIP 生成時に `index.html` と6エンジンの `<engine>.html` が不足していれば補完し、link_files モードや再エクスポート途中の状態でランチャーが抜けた ZIP が返る問題を修正。エクスポート処理と ZIP 生成を共通ロックで直列化し、途中状態をアーカイブしないようにした
- **i18n/docs 更新** — 新規 UI 文字列を9言語カタログへ登録し、未登録だった2件のホスト/ローカルエンジン警告も補完。docs/spec/SPEC.md に MAC 認証と ZIP 同梱仕様を反映

## 4.35.3

- plugins.qgis.org 再アップロード用バージョンバンプ(同一バージョン番号はサイト側で重複不可のため)。内容は 4.35.2 のスキャン対応修正と同一

## 4.35.2

- **plugins.qgis.org セキュリティスキャン対応** — サイト側は全有効テスト(-t)で bandit を走査するため、B110/B112 の `# nosec` 漏れ/ID誤り(continue系はB112)を修正(panel.py×5・plugin.py)。スキャナ設定ファイル(.bandit/.flake8)は `-t` との衝突(Non-exclusive include/exclude)を避けるためZIP非同梱へ方針転換

- **QGIS 4.2.3 対応: `QgsMapLayer.attribution()` の非推奨警告を解消** — QGIS 3.38+ で非推奨となった `layer.attribution()` を、`serverProperties().attribution()` 優先＋旧 API フォールバックの二段構えに変更（`kasugai_export._attribution`）。live_kasc/kasugai_export 双方の経路で QGIS 4.2.3 実行時の deprecation warning が 0 になることを確認

- **Live View で QML シンボル画像が表示されない問題を修正** — `/live/style` が返す .qml のシンボル画像参照（svgmarker/rastermarker/svgfill 等）はローカルパス（`C:/…/3503.svg`）のままだったため、Canvas 側が `/live/<name>.svg` へ相対解決して全件 404 になっていた。`live_kasc._rewrite_qml_assets_live` を新設し、参照を実ファイル解決のうえ `http://127.0.0.1:<port>/live/file/<encoded-abs-path>` へ書き換えるよう変更（エクスポート経路 `_export_qml_assets` の canvas_data/ 複製に相当する live 版）。あわせて `server_manager._live_file_allowed` の許可判定へ「QGIS SVG 検索パスまたはプロジェクトディレクトリ配下の実ファイル」を追加（従来のレイヤソース+sidecar に加え、対象外パスは引き続き 403）。verify-live-view スキル＋`web/verify/results/probe-live-view.mjs`（Canvas 側）で全6エンジン実機検証 41/41 PASS を確認

- **ベースマップ未選択時に Canvas 側へ「ベースマップなし」を伝搬** — QGIS で表示中のベースマップが 1 つも無い(背景図グループ OFF・base: 候補が全て `| off`)場合でも、`.kasc` 末尾に必ず追加される既定候補行(地理院標準地図等・off 無し)が Canvas 側で「最初の選択肢」として自動選択され、QGIS=なし/Canvas=標準地図 の不整合になっていた。`live_kasc`(/live/kasc)と `kasugai_export`(エクスポート)の両方で、表示中のベースマップが無い時は `base: ベースマップなし | none` モード行を出力するよう変更。Canvas 全エンジンで「ベースマップなし」が初期選択され、Live でのベースマップ ON/OFF 切替も rev 更新→再取得で正しく追従する(実機確認: 背景図 OFF→`base: | none` 出力・ON→該当行の `| off` 解除)

- **リリース前 lint 整合: flake8 findings=0 を回復** — 4.35.x の変更で混入した E127/E128/E131(継続行インデント)・E271(余分な空白)・E741(変数名 `l`)・F841(未使用 `numeric`)を実修正(動作変更なし)。bandit/detect-secrets は指摘0を確認

- **docs/spec.html をタブ別構成へ再編成** — 冒頭に「0. 概要」（プラグイン全体像・2本柱=サーバレス Web 配信/Canvas Live View・組み込み HTTP サーバ・タブ構成表）を新設し、以降を実装タブ（`panel_base.ui` の tabWidget_main）ごとの節へ再編: §1 Web（旧§15 エクスポート全体＋HTTP サーバグループ）・§2 Live（旧§15 Live View 節＋Live タブ UI 記述）・§3 Layers（カスタムレイヤ＋レイヤ別オプション）・§4 Filter（新規: サイト共通フィルタの自動適用仕様）・§5 XYZ（新規: 自動/手動焼き付け・Basemap Groups）・§6 Other（テーマ/パーマリンク/共有・/screenshot）・§7 パネル下部（External Control・設定）。共通仕様は §8 API・§9 廃止機能・§10 CRS・§11-14 へ移管。あわせて SPEC.md（英語ミラー）を同構成へ追随、getting-started/technical の旧 §15 参照を新アンカーへ修正

- **docs/use/ に「使い方」ページ群を新設し、タブ別仕様を各ページへ集約** — タブ別機能を KASUGAI Canvas docs/use/ と同じ流れ（各ページが「使い方 → 設定・ツール仕様 → 関連仕様」、節内は機能ごとの h3）で `use/1-1-Webタブ`〜`use/1-7-パネル下部` の7ページへ分割し、spec.html のタブ別節（§1〜§7、図1〜図9を含む完全仕様）を各ページの「設定・ツール仕様」節へ移動。spec.html は目的・概要（図A〜C の全体フロー図＋図一覧を追加）とタブ横断の共通仕様（§8〜§13: API・CRS・セキュリティ・QA・ファイル構成・履歴）のみを収録する構成へ。なお「9. 廃止された機能」節は削除済み。左ナビの「タブ別機能」セクションはタブごとの項目（`1. Web タブ` 等）＋機能名の子リンク（`1-1 エクスポート・出力設定` 等、「使い方」節の h3 から自動抽出）で、関連する資料ページも各タブ配下へ集約（主な機能・マルチエンジン→Web タブ、外部連携方針→Other タブ、技術資料→パネル下部）。「資料」セクションはライセンスのみ残し、連携構成図は「概要」へ移動。各資料ページの連番タイトル（`N. `）は廃止。`build-plugin-docs.py` に `use_tabs`（docs/use/*.html の列挙＋h3 子リンク＋extra 資料配下化）とサブディレクトリ対応（nav.js のリンクを `document.currentScript` 基準の絶対パス化・isActive 判定の正規化・子リンクのアクティブ表示）を追加し、全プラグイン nav.js を同型再生成。index.html に使い方カードを追加

## 4.35.1

- **▶ WebView の処理順を「エクスポート→route変換→起動」に厳格化** — CDN モード→route の変換を `plugin.py`(エクスポート前)から `bridge.kasugaiExport` 内の `export_kasugai_project` 完了直後へ移動。ブラウザ起動が必ずエクスポート完了後に来る構造をコード上でも明示し、「起動が先行して古い .kasc が開かれる」経路が存在しないことを保証。`route='hosted'` 入力時の `canvas`→kasugai / FILE→local 解決は bridge 内で行われ、応答 `route` は解決結果を返す。`canvas` モードで Canvas 未検出時はエクスポート完了後にインストール導線へ合流する動作を維持(理由メッセージも解決 route ベースに修正)

## 4.35.0

- **CDN コンボをエンジン供給元モードとして統一(`local` モード追加)** — Web タブ「CDN:」コンボに第4モード `local` を追加し、Live View のエンジン配信元はこのコンボの選択に完全従属するよう変更。`stable`/`unstable`/カスタム http(s) URL = ホスト版エンジン(kasugai-canvas-web 等。アプリ未導入でも完結・既定)、`canvas` = 稼働中の Canvas アプリ(:8510)を直接使用(▶ Canvas と同じアプリ経路・未検出時はインストール導線/警告)、**web/ フォルダのファイルパス = FILE モード**(geo_webview サーバがそのツリーを /<engine>/ で静的配信。開発時・閉鎖ネットワーク向けに任意の web/ を直指定)。アプリ未導入前提のシンプル構成が既定動作。4.34.2 で入れた3段自動検出を廃止しモード明示型へ置き換え。ローカル系モードで配信元が見つからない場合は警告通知。エクスポートZIP名は `kasugai_canvas_local.zip`。**▶ Canvas ボタンを「Install KASUGAI Canvas」(常時インストール専用)に変更** — 起動経路は `canvas` モード + ▶ WebView に一本化し、ボタンは再インストール/修復の役割のみ(完了後は従来通り登録・ブラウザ起動へ合流)。**「Admin」ボタンを「Canvas Customize」(CANVASカスタマイズ)に改名** — 機能は同じ(稼働中アプリの /admin/ UI設定画面を開く)。**CDN コンボの選択肢を `stable`/`unstable`/`canvas`/`url`/`file` の5モード化**し、Install ボタン下に **URL/パス表示欄+「…」選択ボタン** を追加 — `url`/`file` は実値を `kasugai_hosted_value` に別保存(表示欄で編集・参照)、他モードは解決先を読取専用表示。直書きURL/パスの旧形式も互換受理

## 4.34.2

- **Live View のエンジン配信元を3段チェーン化(アプリなし完結)** — `open_external_live_view` の URL が従来は常に本プラグインサーバ(:8089)の `/<engine>/` 静的フォールバック(インストール済み `web/` のスナップショット)を使っていたため、アプリ更新が 3DVIEW へ反映されず、またアプリ未導入環境ではそもそも開けなかった。以下の優先順で解決するよう変更: (1) 稼働中の Canvas アプリ(`detect_kasugai` で検出) → `http://127.0.0.1:8510/<engine>/`(アプリの web/ は自動更新に追随・一体運用の本来経路)、(2) アプリ未起動・インストール済み → 従来の `/<engine>/` 静的配信(オフラインでも動作)、(3) アプリ未導入 → ホスト版エンジン `hosted_engine_base()`(kasugai-canvas-web、**Web タブの CDN コンボのチャンネル stable/unstable/カスタムURL がそのままモードとして効く**)。これにより「CDN エンジン + :8089 live API」で **Canvas アプリ未導入でもライブビューが完結**する。live API はいずれの段でも本サーバ(:8089)を指し、CORS(hosted/ループバック許可済み)・Private Network Access プリフライト共に対応済み

## 4.34.1

- **`/live/features` の既定地物数を 2000→10000 へ引き上げ** — `limit=` 未指定時の既定値を変更(上限 20000 は据置)。Canvas 側の live クエリ(addLiveLayer・範囲追従再取得)も同値へ統一。`offset=` ページングと併用で 20000 超のレイヤも継続取得可能

## 4.34.0

- **「Follow Canvas view」(Canvas へ追従)チェックを Live タブへ追加** — `POST /live/camera`(Canvas 視点→QGIS キャンバス)は従来無条件で適用されていたが、第3の制御フラグ `qgis_follow`(QSettings `kasugai_live_qgis_follow`・既定 true=従来動作維持)でゲートするようにした。OFF 時は camera POST を受けても `applied:{enabled:false}` を返すだけで QGIS キャンバスを動かさない。「Follow QGIS canvas」(Canvas→QGIS 追従)・「Show QGIS selection」と並ぶ Live タブの3つ目のチェックで、`GET /live/state` の `live.controls`・`POST /live/controls {qgis_follow?}`・bridge `liveSetControls(qgis_follow=)` の全経路で共通。i18n 9言語対応

## 4.33.0

- **Canvas Live 制御を QGIS 側へ集約(パネル「Live」タブ新設)** — これまで Canvas 側の「QGIS Live」パネルにあった操作(追従チェック/選択表示チェック/レイヤ追加)を geo_webview パネルへ移設し、QGIS 側を正とする構成に統一。Live タブは `tabWidget_main` の Web タブ直後へ動的挿入(`panel.py` コード生成・panel_base.ui 変更不要)。構成: エンジン選択コンボ+「Open Live View」(`/live/kasc` 経路・`open_external_live_view`)、「Follow QGIS canvas」「Show QGIS selection」チェック、ベクターレイヤ選択コンボ+「Add to Canvas」、ステータスラベル
- **制御フラグの正を QSettings に集約** — `live_sync.live_controls()`/`set_live_controls()` が `kasugai_live_follow`(既定 false)/`kasugai_live_selection`(既定 true) を QSettings へ永続化。`GET /live/state` の `live.controls`・`POST /live/controls`・bridge・パネルの全経路で同じ値を返し、変更時は `server_manager.on_live_controls_changed` フックでパネル表示へ逆同期する
- **`POST /live/controls` エンドポイント追加** — body `{follow?:bool, selection?:bool, add?:"<kasc title>"}`。follow/selection は QSettings へ、add は `live.add_layers` キュー(seq 連番・直近50件保持)へ積む。Canvas 側は 400ms ポーリングの `/live/state` から controls を読み、未処理 seq の add_layers を検出して `/live/features` 範囲読み込みでレイヤ化する
- **bridge メソッド追加** — `liveControls`(現在値)/`liveSetControls`(更新・payload または follow/selection 引数)/`liveAddToCanvas`(レイヤ追加キュー投入)。AI エージェントからも Canvas 追従・選択表示・レイヤ追加を操作可能
- **Canvas 側変更(kasugai_canvas リポジトリ)** — `web/shared/live-panel.js` は接続バッジのみに退化(操作 UI 撤去)、`web/shared/live.js` が controls 適用+add_layers 処理を担う。複数 Canvas ビューア接続時は制御が一律適用される点に注意(通常の非 live アプリは無関係)

## 4.32.1

- **「▶ WebView」ボタンを「Admin」と同じ幅に揃えた** — パネル「Web配信(サーバレス)」のエンジン選択行(`Engine:` ラベル+コンボ+`▶ WebView`)と起動行(`▶ Canvas`/`Admin`)を1つの `QGridLayout`(等幅2列)へ統合。左列は `Engine:` ラベル+エンジンコンボの入れ子レイアウトとし、右列の `▶ WebView` が下段 `Admin` と同一列幅・右端揃いになるよう修正(従来はラベル分だけ右側が狭く不揃いだった)

## 4.32.0

- **ライブモードでベクターをネイティブ形式のまま配信** — `/live/kasc` は従来全ベクターを `geojson:` 行 + `/live/features`(GeoJSON オンデマンド配信・既定上限2000件)へ一律変換していたが、WebGIS としての形式別性能を測るため原本形式を維持するよう変更。ファイル/URL ソースは `_native_ref` と同じ判定で `gpkg:`/`geojson:`/`geoparquet:`/`flatgeobuf:`/`shp:`/`kml:`/`gpx:`/`topojson:`/`duckdb:`(CSV/TSV・subset 付き Parquet) 行を出力し、ローカルファイルは新エンドポイント `GET /live/file/<urlencoded-abs-path>` 経由で原本を直接配信(コピー無し・`where=`/各種オプション・`style=` は従来通り)。ファイルを持たないソース(メモリ/PostGIS/再投影必要等)のみ `/live/features` へフォールバックし、URL に `limit=20000`(サーバ上限)を明示
- **`GET /live/file/` エンドポイント追加** — 現在プロジェクトのレイヤソース実パス(`_source_path` 解決)と Shapefile sidecar(.dbf/.shx/.prj 等・`foo.shp.xml` 含む)・SQLite `-wal`/`-shm` のみを許可するホワイトリスト方式で、それ以外のパスは 403。`Range: bytes=` 単一範囲に対応し FlatGeobuf/GeoParquet の範囲読み(206 Partial Content)が動く。gpkg:/flatgeobuf: の `bbox=auto` 表示範囲連動絞り込みもネイティブ行のまま機能する
- **編集中レイヤはライブ表示から除外** — `isEditable()` のレイヤは原本ファイルに未保存編集が反映されず、かつ GeoJSON 全件転送は大レイヤで重いため、ライブ kasc から除外(`# skipped:` 注記付き)する運用とした。編集終了(保存/ロールバック)で自動復帰
- **Canvas 側修正(kasugai_canvas リポジトリ)** — `/live/features` 応答のエンベロープ `{ok, geojson:{...}}` が `normalizeGeoJsonToFeatureCollection` で空に正規化され、従来の geojson: 行が**地物0件を描画**していた問題を修正(`.geojson` メンバーの再帰アンラップ。shared/vector-load.js・全エンジン共通)

## 4.31.0

- **「3D Canvas View」ドックを廃止し外部ブラウザに一本化** — QGIS 4.x は QTBUG-139109 対策の `QQuickWindow::setGraphicsApi(Software)` により埋め込み WebView で WebGL が使えないことが確定したため、半機能の埋め込みドック(WebGL 不要エンジン表示+WebGL 系の外部委譲)を撤去。live 表示は「Open Canvas Live View」アクションまたは bridge `liveView`(旧 `live3dView`)で既定ブラウザを開く構成に統一(フル WebGL/Cesium・同一 live セッション)。QGIS 内の「ざっと確認」は外部ブラウザ側に集約される
- **bridge `live3dView` → `liveView` に rename** — action は `open`(既定。`external` 同義)/`status`、第2引数 `engine` でエンジン指定可。ドック制御系(close/reload)は撤去
- **QTWEBENGINE_* env 正規化を撤去** — 埋め込み WebEngineView が唯一の利用者だったため、`QTWEBENGINE_DISABLE_SANDBOX`/`QTWEBENGINE_CHROMIUM_FLAGS` のプロセス env 書き換えを削除(live3d_dock.py と共に)
- `/live/*` エンドポイント(kasc/style/features/live.json/render)・live_sync の `view_active`・カメラ双方向同期は無変更で継続
- **アイコンを役割別に刷新** — 本体 `icon.png` は「WebGIS への窓口」の地球+ピンに描き替え(既存ピンの系譜を継承)、「Open Canvas Live View」には「QGIS のリアルタイム3Dの窓口」の等角キューブ+ライブドットの専用アイコン `icon_live_view.png` を新設
- **全 HTTP 応答に `Cache-Control: no-cache` を付与** — 従来は応答にキャッシュ系ヘッダが無く、ブラウザが shared/live.js 等のモジュールをヒューリスティックキャッシュしてプラグイン/Canvas 更新が即反映されない事態があった。ETag/Last-Modified を出さないため no-cache が毎回の再取得を強制する
- **「Open Canvas Live View」を専用ウィンドウ起動に変更** — Chrome/Edge の `--app=<url>` モード(アドレスバー・タブなしのアプリ風ウィンドウ)で開き、「QGIS 専用ビューア」としてタブに紛れない形にした。検出順は Edge(ProgramFiles(x86)/ProgramFiles)→Chrome(ProgramFiles/x86/LocalAppData)。見つからない環境では従来通り既定ブラウザの通常タブへフォールバック

## 4.30.0

- **「3D Canvas View」ドックを追加** — KASUGAI Canvas を QGIS 内へ埋め込む live ビュー。QGIS 標準の「新規3Dマップビュー」(`Qgs3DMapCanvas`)と同じドックポジションに据え、2D メインキャンバス(Qt6)はそのまま存続させる構成。メニュー/ツールバーからトグル表示(既定 Right ドック)
- **埋め込み WebGL 不可への対応(実機検証で判明した QGIS 4.x 仕様)** — QGIS は QTBUG-139109 対策として `QQuickWindow::setGraphicsApi(Software)` を起動時に実行しており、QtWebEngine の in-process GPU 初期化が失敗して **QGIS 内蔵 WebView では WebGL が使えない**(Cesium/MapLibre は初期化不可)。このため以下のマルチエンジン連携構成とした:
  - ドックは初回ロード後に `webgl2` コンテキストをプローブし、WebGL 不可を検出すると Cesium(3D)を外部ブラウザで自動オープン(フル WebGL + live 連携)し、埋め込みドックは WebGL 不要の Leaflet(2D live ビュー)へ切替+メッセージバー通知
  - ドック内 Canvas アプリのマルチエンジン切替は維持。ページ内から WebGL 必須エンジン(cesium/maplibre)への遷移が要求された場合は `acceptNavigationRequest` でキャンセルし、同じ live セッション URL を外部ブラウザへ委譲(`externalEngineRequested` シグナル)。leaflet/openlayers/gsimaps/navara は埋め込みのまま動作
  - レンダラ即死対策として `QTWEBENGINE_DISABLE_SANDBOX=1` を engine 初期化前に設定(QGIS 環境では Chromium サンドボックス起動が DLL_NOT_FOUND で失敗)。また起動スクリプトが `QTWEBENGINE_CHROMIUM_FLAGS` に含める `--disable-gpu`/`--disable-gpu-compositing` は WebGL を死なせるため除去する(`--no-sandbox` 等は温存)
- **live ネイティブモード(エクスポート不要)** — 新エンドポイント:
  - `GET /live/kasc`: 現在のレイヤツリー・表示状態から .kasc をオンデマンド生成(ファイル出力なし)。ベクターは `geojson:` 行が `/live/features`(GeoJSON オンデマンド配信)・`style=` が `/live/style`(.qml オンデマンド)を参照し、subsetString・スタイルは常に現在値が出る
  - `GET /live/style?layer=<title>&name=<style>`: レイヤの現在スタイル/名前付きスタイルを .qml XML で返す(theme 行の `;style=` もこのURLを参照)
  - `GET /live/live.json`: shared/live.js の live.json ポーリング規約を live ネイティブ経路で再現(rev/changed/full を `/live/state` と同一のサーバ状態から返す)
  - Canvas ネイティブ未対応ラスタ(GDAL ラスタ等)は `/live/render`(QGIS 描画 PNG)の `image:` 行として出力し視覚再現を担保。XYZ/WMS/WMTS・3D Tiles(URL)・ベクタータイル(URL)はネイティブ行で出力
- **live_sync の `view_active` ゲート追加** — `kasugai_live_sync` 設定が OFF でも、3D Canvas View が開いている間は変更監視を動かし、エクスポート先が無い場合は差分エクスポートを行わず `live_update(changed, full=)` で rev だけ進める(Canvas 側が rev 検出 → `/live/kasc` 再取得で反映)。ドックを閉じると監視は従来の設定値へ戻る
- **bridge `live3dView` 追加** — `open`/`close`/`status`/`reload`/`external` で AI・外部からドックと外部 live ビューを制御可能(`external` は第2引数 `engine` でエンジン指定可)
- **「Open Canvas Live View」アクション追加** — ドックを経由せず外部ブラウザで live セッションを1アクションで開く(QGIS+Canvas の2画面運用)。開いた時点で live 監視を `view_active` にして以後有効のままにするため、ドックを閉じても外部ビュー側の同期は継続する
- QtWebEngineWidgets が無い環境では外部ブラウザで同じ URL を開くフォールバック

## 4.29.1

- **GeoJSON 変換で 255 文字超の文字列フィールドがあるレイヤが全層エクスポート失敗する不具合を修正** — `QgsVectorFileWriter` はソースのフィールド定義(幅/精度)をそのまま使うため、GPKG 由来の `VARCHAR(255)` 等の幅制限が GeoJSON(幅の概念なし)書き出しで強制され「文字列の長さ N はフィールドの上限(255)を超えています」で変換エラーになっていた。GeoJSON 出力時は幅を除いた memory レイヤへ実体化してから書き出すよう修正(Lizmap demo `events.qgs` の `montpellier_events`(description 列が最大 1157 文字)で検出・1151 地物の出力を確認)

## 4.29.0

- **「XYZ」タブを新設**(Filter タブの直後) — XYZ 関連設定を1か所へ集約:
  - ベクター→XYZ 焼き付け設定(「XYZ tiles」チェック+Zoom 範囲)を Web タブから移設(QSettings `kasugai_xyz_tiles`/`kasugai_xyz_zmin`/`kasugai_xyz_zmax` と従来通り同期)
  - ベースマップグループ追加名エディットを移設(設定ダイアログ「Basemap Groups」と同じ QSettings `kasugai_basemap_groups` を読み書き)
- **「Standalone XYZ export」追加(独立機能)** — **出力対象はレイヤパネルで選択中のレイヤに固定**(タブ内にその旨を明示し、一覧は選択へ自動追従)。`.kasc` 出力と同じ QGIS レンダラ焼き付け経路(`_render_vector_xyz`)で `<出力先>/xyz_tiles/<slug>/{z}/{x}/{y}.png` へ出力し、単体確認用の Leaflet `index.html` を各レイヤへ生成。`.kasc` エクスポートとは独立して動作し、ベクター以外のラスタ/WMS レイヤも再焼き付けできる。「Add baked tiles to the project」で焼き付け結果を `type=xyz` の file:// ラスタレイヤとしてプロジェクトへ追加し地図上で即確認できる。ズーム範囲はタブ上部の設定に従う(未指定は縮尺連動+タイル数上限の自動)。出力先は `/export-data/` 配信ルート配下のため HTTP サーバ稼働時は `/export-data/xyz_tiles/<slug>/index.html` でブラウザ確認も可能
  - 一覧の `render` 列でレイヤ別に `xyz`(常にタイル化)/`vector`(タイル化しない)/`auto`(自動)を編集でき、レイヤ customProperty `kasugai_render` へ保存(.kasc 出力の自動判定でも使用)
  - 対象は「Selected: <レイヤ名>」の1行表示のみ(一覧UIは持たない)。選択変更・レイヤ追加/除去・タブ表示で自動追従。未選択時はアクティブレイヤへフォールバック。レイヤ別焼き付け上書きは `kasugai_render` レイヤプロパティ(xyz/vector/空=auto)で指定可(.kasc 出力と共通)
- **bridge `xyzExport` 追加** — 上記と同経路を API 化。`layers`(レイヤ名/ID の文字列またはリスト、省略時はレイヤパネルで選択中のレイヤ=UI と同じ)・`zmin`/`zmax`・`out_dir`・`add_to_project` を指定可
- i18n 9言語(de/es/fr/hi/it/ja/pt/ru/zh)へ XYZ タブ関連文字列を追加

## 4.28.0

- **Filter タブのフィールド/サイト切替時のチェック状態を実態に一致させるよう修正** — 従来は旧フィールドのチェック値をそのまま引き継ぎ「表示と選択が異なる」状態になっていた。切替時は適用済み subsetString から再シード(同フィールド適用中→その値のみ、`1=0`→0件、無し/別フィールド→全チェック)
- **Filter タブの複数選択で「チェックした値だけが表示される」に統一** — 従来の「0件選択=フィルタ解除=全表示」は全選択と全解除が同じ見た目になり分かりにくかった。0件選択は IN で subsetString `1=0`(全地物非表示)・NOT IN で解除(全表示)として即適用し、全選択/全解除で地図が正反対に変化するよう変更(Canvas フィルタタブと同仕様)
- **Canvas 側フィルタ操作のライブ同期エコーを修正** — `/live/writeback`(Canvas→QGIS)適用中の変更検出抑止を with ブロック終了後 2 秒の時間窓にも拡張し、setSubsetString 後に遅れて発火するシグナルが `_mark`→再エクスポート→`liveSync` push の往復を起こさないようにした。また writeback 適用時に `where=` を `_filter_panel_state` へも同期し、再エクスポートで古い `filter_values` が出力されて Canvas 側フィルタタブの選択を巻き戻す問題を防止(全解除→値クリア、IN/NOT IN 式→values 更新)

- 「Filter」タブ追加: レイヤ/数値フィールド(ドロップダウン)/演算子(= != < <= > >=)/値 を選んでレイヤフィルタ(subset string)を適用・解除。地図表示とエクスポートデータに反映
  - SITE(グループ)単位で共通属性を一覧しサイト内全レイヤへ一括適用。数値フィールドは数値比較、非数値フィールドは = / != + 既存値ドロップダウン。「Multi-select」で複数値のチェックリスト + IN / NOT IN に切替可能(「全選択」「全解除」ボタン付き)
  - **選択時点で即適用**(「適用」ボタン廃止) — 値・演算子・複数選択の変更でその場で subset string を適用(テキスト入力はデバウンス)。サイト/フィールドの選択自体では適用しない。値0件(全解除/入力クリア)はフィルタ解除として即反映。選択が即座に subsetString + `filter_*` エクスポート状態へ反映され、Canvas 側のデフォルトと一致する
  - フィールドコンボ再構築時のシグナルカスケードで複数選択チェックが消える不具合を修正(blockSignals 追加 — タブ切替/サイト再読込で `filter_values` が欠落する原因だった)
  - Filter タブの選択状態を `plugin:` 行の `filter_site=`/`filter_field=`/`filter_multi=`/`filter_op=`/`filter_values=`/`filter_value=` として出力し、Canvas 側「フィルタ」タブの初期選択として復元される
  - フィルタ適用レイヤのベクター変換(GeoJSON/FlatGeobuf/GeoParquet)で、where-eval 対応式はデータへの焼き込みをやめ全地物を出力し `| where=` を付与 — Canvas 側でフィルタタブから値の再列挙・絞り替えが可能に。非対応式は従来通り焼き込み

- Layers タブ EDIT テーブルのチェック列を `LIST`/`表示` の2列に分離 — `LIST`=Canvas へ引き継ぐか(外すと `kasugai_export='off'` で .kasc に出力しない)、`表示`=Canvas での初期表示(外すと `kasugai_vis='off'` で `| off` = 引き継ぐがレイヤ一覧にチェック無しで表示)。`kasugai_vis` は QGIS 上の非表示レイヤにも適用され visible_only スキップより優先して `| off` で出力。一覧から隠す `list=off` は従来通り opts/プロパティで指定可能
- カスタムレイヤタブの凡例を `legend_order=asc|desc|reverse|ラベル列挙`（opts 列・`kasugai_opts`）で並び替え可能に。VIEW は凡例アイコン/項目も表示（非表示・list=off レイヤは非表示）。Layers タブは分類凡例をレイヤ行の子として表示。VIEW モードでメンバー/凡例項目を選択し ▲▼ ボタンで並び替えると `order=`/`legend_order=` がレイヤへ自動保存される

- **カスタムレイヤタブ(custom-layer)+レイヤ別 .kasc オプション対応**。
  パネルに「Layers」タブを新設し、レイヤごとの .kasc オプションを
  テーブルで設定できる(値はレイヤ customProperty へ保存、
  エクスポート時に `| key=value` として出力):
  `site`=グループ名(グレー表示=グループ名の自動値・`-` で強制未割当)/
  `order`=グループ内順位/`list`=一覧非表示(list=off)/`opts`=任意の追加
  key=value。タブ冒頭の「Custom layers tab」チェック
  (QSettings `kasugai_site_control`)ON でレイヤツリーのグループ名を
  `site=<グループ>` として一括付与し、`site=` 付きレイヤがあれば
  `plugin: custom-layer | name=レイヤ | url=canvas_data/custom-layer.js | before=layers-panel`
  行と同梱プラグインJS(`assets/custom-layer.js` → `canvas_data/` 複製)
  を出力する(customProperty 個別指定でも site= が出ればプラグイン行
  は出る)。Canvas 側では site= は custom-layer タブ(表示名
  「レイヤ」)専用の集約キーで標準レイヤタブには全レイヤが表示され
  (list=off のみ標準一覧から隠れる。タブ名が重複するため組み込み
  側は「システムレイヤ」に自動改称される)、custom-layer タブで
  グループごとの一括 on/off とメンバー凡例の表示・シンボル別
  on/off ができる(url= プロジェクト相対のため CDN/静的ホスト・
  全エンジンで動作)。`kasugaiExport` に `site_control` 引数を追加
  (既定=QSettings 参照)
- **「▶ Canvas」ボタンが毎回再エクスポートするよう変更**。
  従来は既存の出力物をそのまま登録・表示するだけだったが、
  押すたびに最新のレイヤ状態(名称・可視・customProperty
  オプション)が Canvas に反映されるようになった

## 4.27.0

- **パネル「Web」タブ化**。最上段にあった「Web配信(サーバレス)」
  (`groupBox_webdist`)と「HTTPサーバー」(`groupBox_server`)の
  2グループを、既存タブ(テーマ/パーマリンク/共有)の先頭へ追加した
  「Web」タブ内へ移動し、既定表示タブに変更。パネル全体が
  タブウィジェットに統一され、起動時はメイン機能の Web タブが開く。
  説明ラベルは短文へ簡略化し、Expanding 化+右側スペーサー撤去で
  行幅いっぱいに表示(従来は Preferred ラベルが Expanding スペーサーに
  押されて画面途中で早めに折り返されていた)。ボタン行を
  「エクスポート | ZIP」「出力先パス | ↺ | 📁」の2行へ整理
  (ZIP は CDN 行からエクスポート行へ移動)。「Admin」ボタンは
  稼働中の Canvas アプリ(8510)検出時のみ有効化し、未稼働時は
  グレーアウト(「▶ Canvas」はインストール済み exe を自動起動
  できるため従来どおり常時有効。起動直後に Admin の有効化を
  再判定)。管理画面が無い旧 Canvas(7.1.0 以前=V8 未収録)では
  /admin/ が 404 になるため、HEAD 事前確認で 404 ページを開かず
  「Canvas を更新」の通知を出す。エンジン行は「エンジン選択 | ▶ WebView」に絞り、
  「▶ Canvas | Admin」は次行へ移動。i18n カタログ9言語に
  "Web" と新説明文を追加(旧長文キーは削除)

## 4.26.2

- **plugins.qgis.org セキュリティスキャン指摘対応**(4.26.1 がサイト
  スキャンでブロックされた原因の修正)。全て `reearth_cms.py`:
  - B105×2: `ENV_TOKEN`/`SKEY_TOKEN` は環境変数名・QSettingsキー名
    という文字列定数であり秘密値ではないため `# nosec B105` で明示
  - B310: CMS API 呼出し url に `http`/`https` スキーム検証を追加し
    `urllib.request.urlopen` へ `# nosec B310` を明示
  - B110×2: QGIS 外 import 失敗時フォールバックの `except: pass`
    2 箇所へ `# nosec B110` を明示

## 4.26.1


- **QGIS クラッシュ修正(スレッドセーフティ)**。
  `GET /live/state`・`GET /present/state` がワーカースレッド上で
  `iface.mapCanvas().mapSettings()` 等の GUI オブジェクトへ直接アクセスし、
  ポーリング時に access violation で QGIS 本体がクラッシュする問題を修正。
  `_canvas_state_dict()` の呼出しを既存の `_main_invoker.call()`
  (GUI スレッド同期実行)経由に変更

## 4.26.0

- **エクスポート進捗表示(件数ベース)**。
  `export_kasugai_project` / bridge `kasugaiExport` に
  `progress_cb(done, total, name)` を追加し、レイヤツリー走査の
  各レイヤ処理開始時に「何件目/全何件・対象名」を通知
  (全件完了時は `(total, total, '')`)。パネルのエクスポート/
  起動ボタンでは QProgressDialog に「レイヤーを変換中 N/M: 名前」
  とバーをリアルタイム表示し、Cancel で `ExportCancelled` による
  中断も可能。`GET /kasugai` 経路は GUI を持たないため
  QgsMessageLog へ同形式の進捗を記録する

## 4.25.1

- **ヘルプ「?」ボタンの遷移先を GitHub Pages 化**。
  Web配信グループの「?」が開く URL を GitHub ツリー
  (`github.com/.../tree/master/qgis-plugin/geo_webview/docs`)から
  GitHub Pages のドキュメントサイト
  (`yamamoto-ryuzo.github.io/qgis_live_harness/qgis-plugin/geo_webview/docs/`)
  へ変更。index.html+左サイドバーナビ付きの整形済みページが
  そのまま開く

## 4.25.0

- **「表示中のみ変換」チェックをパネル/設定ダイアログに追加**。
  Web配信グループの Format 行の下に `Visible data only (faster)`
  チェックを追加し、設定ダイアログの Vector Export Format 内にも
  同名チェックを配置。QSettings `kasugai_visible_data_only`
  (初期値 ON)で両者を同期し、v4.23.0 の非表示レイヤ出力省略を
  GUI から切替できる。OFF にすると非表示レイヤも `| off` 行として
  従来通り全データを変換・複製する(プロジェクト丸ごと引越し用途)。
  `export_kasugai_project` / bridge `kasugaiExport` の
  `visible_data_only` 既定値を `None`(=設定値に従う)に変更し、
  明示指定は引き続き当該エクスポートのみ上書きとして機能する

## 4.24.0

- **KASUGAI Canvas UI 設定管理画面への入口をパネルに追加**。
  「Admin」ボタンからブラウザで `web/admin/ui-config-admin.html`
  (ローカルアプリ専用・既定 port 8510・CDN 非配信)を開き、
  エンジン別の UI 表示/非表示・コントロール初期値・起動タブを
  設定できる。Canvas サーバ未稼働時は通知して開かない。
  bridge `openKasugaiAdmin` からも同じ操作を呼べる(AI 制御対応)

## 4.23.0

- **非表示レイヤを .kasc に出力しない高速化**。
  `export_kasugai_project` / bridge `kasugaiExport` に
  `visible_data_only`(既定 ON)を追加。`| off` で出力される
  非表示レイヤ(`hidden_as_off=True` またはマップテーマ存在時)は
  レイヤ行を一切出力せず `skipped` へ記録する。
  Canvas のレイヤ一覧に読み込めない「未読込」エントリが残らず、
  データ変換・canvas_data/ へのコピー・スタイル書き出しの
  コストも掛からない。背景図グループ内の XYZ タイルなど
  `base:` 候補のみ従来通り `| off` 付きで出力する。
  `visible_data_only=False` で非表示レイヤも `| off` 行として
  全データを変換・複製する従来動作(プロジェクト丸ごと引越し用)
  に戻せる。
  あわせて `theme:` 行は .kasc に実際に出力されたレイヤのみを対象に
  するよう修正(出力対象外レイヤへの無効な参照を防ぐ)

## 4.22.0

- **Qt6 クラッシュ対策: ボタンイベント内の重い同期処理と messageBar 通知を次イベントループへ遅延**。
  `clicked` は `QAbstractButton::mouseReleaseEvent` 内で発火するため、
  「Export」「ZIP」「▶ Canvas」「▶ WebView」が行う同期エクスポート+
  `pushMessage`(QgsMessageBarItem 生成時のスタイルシート/アイコン解決)
  がイベント処理中に走り、Qt6 環境でアクセス違反を起こすことがあった。
  該当ボタンのハンドラを `QTimer.singleShot(0)` で次ティックへ送り、
  全 `pushMessage` 呼出し(40箇所)を `_push_message` ラッパー経由の
  遅延通知へ置き換え(QGIS 本体の Qt6 イベントハンドラ対策と同じ
  キューイング方針)。ラッパーは context=mainWindow 付き
  `singleShot` で呼出しスレッドに関わらず GUI スレッド実行を保証し、
  非対応環境では無 context `singleShot`→従来の即時通知へ順に退避する
- **修正: `image:` 行のタイトルが `{0}` リテラルのまま出力される不具合**。
  ラスタ PNG 焼き込み(baked)行の `.format` が末尾文字列にのみ
  適用されており、`.kasc` の image: 行タイトルが `{0}` になっていた
- **ベクター出力形式に `geojson`(WEB連携)モードを追加**。`native`/
  `recommended` に続く第3モードとして、全ベクター(FlatGeobuf/GeoParquet
  ソース・WFS/メモリ等を含む)を GeoJSON(EPSG:4326) へ変換し
  `canvas_data/` へ `geojson:` 行として配置する。`canvas_data/` が
  オープン標準の GeoJSON のみになるため KASUGAI Canvas 以外の
  WebGIS・GIS ツールでもそのまま読み込める相互運用向けモード。
  切替経路は既存と同じ4系統(パネル Format コンボ・設定ダイアログ
  Vector Export Format・`GET /kasugai?fmt=geojson`・bridge
  `kasugaiExport(vector_format='geojson')`、永続キーは共通の
  `kasugai_vector_format`)。GEOJSON 固定出力のため FlatGeobuf→
  Parquet のドライバフォールバックは使わない。
  UI ラベル `geojson (WEB interop → GeoJSON)`・ツールチップ・
  設定ダイアログの3モード説明文を i18n 9言語カタログへ登録し、
  SPEC.md・docs/spec.html・skills/webgis-convert.md・panel_base.ui を
  3モード記述へ同期(kasugai_canvas 側 docs/data-recommend.html の
  WEB連携ルートも「予定」から実装済みへ更新)
- **出力データフォルダを `canvas_data/` に統一**。従来 `link_files` の値で
  分かれていた出力先（`link_files=False` のサーバレス配布=`DATA/`、
  `link_files=True` の複写なしWeb化=`canvas_data/`）を、両モード共通で
  `canvas_data/` へ一本化。KASUGAI Canvas 本体のプロジェクト構造
  `projects/<id>/canvas_data/` とも一致するようになった。
  `.kasc` 内のデータ参照は `canvas_data/...` で出力され、旧 `DATA/` 構成の
  プロジェクトは Canvas 側（`/api/files`・参照解決・納品ローカル化）が
  後方互換で読む。あわせて SPEC.md・docs/・i18n・スキル・panel_base.ui・
  metadata.txt・verify 資産の `DATA/` 表記を `canvas_data/` へ同期
- ドキュメント修正: ネイティブ参照できないベクターの変換先は 4.17.0 以降
  **FlatGeobuf(EPSG:4326・空間インデックス付き) が第1候補**(非搭載時 Parquet、
  失敗時 GeoJSON フォールバック)だが、`docs/spec.html`/`SPEC.md` の
  .kasc 行生成規則表・`docs/technical.html`・bridge `kasugaiExport` docstring が
  旧「GeoJSON 変換」記述のままだったのを実装へ整合。
  `skills/webgis-convert.md` の where-eval 非対応時の回り先も同様に修正。
  あわせて `kasugai_export.py` の `_native_ref` docstring・関連コメントの
  「GeoJSON 再エクスポート/変換」表記をフォールバック変換の実態へ揃えた
  (kasugai_canvas 側 `docs/data-recommend.html` の WEBVIEW連携図も同期修正)

## 4.21.0

- **`embed_gpkg_style` を廃止しスタイル配布を .qml+`style=` の1系統に統一**。
  GPKG の `layer_styles` テーブルへ既定スタイルを書き込む
  opt-in 経路(元 .gpkg ファイルを更新する副作用があった)を
  `export_kasugai_project`・bridge `kasugaiExport` の引数ごと撤去
  (`_native_ref` の embed_style 引数・`_embed_gpkg_style` 関数も削除)。
  スタイルは全データ形式で `DATA/<slug>.qml`+`| style=` に一本化。
  既存コードで embed_gpkg_style を指定していた呼出しは引数削除に注意
- **パネルにベクター出力形式の直接切替を追加**。Web Distribution
  グループの Export 行の下に **Format:** コンボ
  (`comboBox_vector_format`)を新設し、
  `native (reference as-is)` / `recommended (FlatGeobuf → DATA/)`
  をドロップダウンで即切替できるようにした。
  設定ダイアログの Vector Export Format と同じ
  `kasugai_vector_format` を読み書きするため双方向に同期する
  (4.20.0 で追加した推奨形式スイッチの第4の切替経路)。
  選択は `on_vector_format_changed` →
  `kasugai_export.set_vector_export_mode()` で即保存され、
  Export ボタン・`/kasugai`(fmt 未指定時)・bridge の全経路に効く
- あわせて 4.20.0 で未登録だった設定ダイアログの
  Vector Export Format 関連文字列を i18n カタログ(9言語)へ登録
- `docs/spec.html`/`SPEC.md` に「ベクター出力形式(native/recommended)」
  「.qml スタイル出力」の2節を追加。推奨形式スイッチの4切替経路・
  永続/一時上書きの違い、.qml がデータ形式と独立に全モードで
  `| style=DATA/x.qml` 付きで出力される仕様を明文化


## 4.20.0

- **ベクター出力の「推奨形式スイッチ」(vector_format)を追加**。
  エクスポート全体を「推奨形式へ変換して DATA/ へ配置」するモードを
  3経路で切替可能にした
  - 設定ダイアログ新設 **Vector Export Format** グループ
    (`kasugai_vector_format`、ON/OFF の変換ルールを併記表示)
  - `GET /kasugai?fmt=recommended|native`
    （応答 JSON に `vector_format` を含む）
  - bridge `kasugaiExport(vector_format='recommended')`
  - **ON(recommended)**: gpkg/geojson/shp/csv/kml/wfs 等のソースを
    すべて FlatGeobuf へ EPSG:4326 で変換し DATA/ へ配置
    (`flatgeobuf:` 行。Canvas では `bbox=auto` の空間インデックス
    +Range 範囲読みが効く)。既に FlatGeobuf/GeoParquet のソースは
    `flatgeobuf:`/`geoparquet:`/`duckdb:+format=parquet` 参照を維持。
    subsetString・fields/where/limit は変換データへ焼き込み
  - **OFF(native・既定)**: 従来どおり読めるソースはそのまま参照
  - `export_kasugai_project` に `vector_format` 引数を追加
    (None は QSettings 解決)。`verify/features.json` に5件登録
- `skills/webgis-convert.md` に推奨形式スイッチの切替経路と
  変換ルールを追記


## 4.19.2

- `kascImport` の `bbox=` 判定を修正。`bbox=auto`/`bbox=off` 等の
  表示範囲連動クエリ指定(`gpkg:`/`duckdb:`/`flatgeobuf:`)を描画範囲制限
  の4数値として誤解して警告を出していたのを、モード値として除外するよう修正
  （Canvas 側で `flatgeobuf:` に `bbox=auto` 既定 ON の空間インデックス
  +Range 範囲読みが追加されたことへの同期）
- `skills/webgis-convert.md` の FlatGeobuf 行を更新:
  `bbox=auto` 既定 ON（表示範囲のみ部分読み）・`bbox=off` で全件、
  索引なし・Range 非対応サーバーは全件へフォールバックを明記


## 4.19.1

- `kascInspect`/`kascImport` の Canvas 専用オプション未適用報告を拡充。
  Canvas 側(CesiumJS 監査対応)で追加された `3dtiles:` の
  `tilestyle`/`tilecolor`/`tileshow`/`tilepointsize`/`sse`/`edl`、
  ベクター行の `scaledist`/`transldist`/`pixoffdist`/`splitdir`/
  `strot`/`subregion`、`wms:` の `infoformat` を、
  QGIS へ未適用のまま警告列挙する対象へ追加

## 4.19.0

- **QML 内ユーザー関数を組込み式へ自動展開**して出力。
  geo_userfunc 側で `@qgsfunction` 関数の docstring に
  `@expr: <式テンプレート>` を宣言すると、`saveNamedStyle` /
  テーマスタイル(`xmlData`)で出力した `.qml` を後処理し、
  DD `expression`・ルール `filter`・ラベル `fieldName`
  (isExpression)・`geometryModifier`・`weight_expression` 内の
  呼出しを `QgsExpression` ノードスパン単位で宣言式へ書き換える。
  配布 `.kasc`+`DATA/` が Canvas の関数実装なしに自己完結する
  （宣言の無い関数は従来通り残り、Canvas 側で警告+フォールバック）
  - 第一号: `line_width(0.2,0.08,15000,@map_scale)` →
    `clamp(0.08, 0.2*15000/@map_scale, 0.2)`
  - bridge `geo_userfunc.expansions()` で展開テーブルを取得

## 4.18.0

- **`.kasc` をプロジェクトファイル隣へ出力する「複写なし Web化」
  (link_files) を既定化**。`export_kasugai_project` に
  `link_files=True`(既定)を追加:
  - 出力先の優先順位: 明示 out_dir > QSettings
    ``kasugai_output_path`` > (link 時)プロジェクトファイル
    (.qgs/.qgz)のフォルダ > 既定出力先。保存済みプロジェクトは
    ``<プロジェクトdir>/kasugai_canvas.kasc`` に直接出力
  - 参照可能なデータは**原本を複写せず相対パスで参照**:
    プロジェクトdir配下は ``near.geojson`` 形式、1階層上
    (ワークスペース)は ``../up.gpkg`` 形式(Canvas サーバの外部
    プロジェクト @parent 解決で配信)。Shapefile/3D Tiles/ローカル
    XYZ ツリーも原本の場所をそのまま参照
  - 相対化できないファイル(2階層以上上・別ドライブ)と変換が必要な
    データのみ ``canvas_data/`` サブフォルダへ出力(従来の DATA/ の
    代替)。.qml スタイルも canvas_data/ へ
  - link 時のエンジン起動HTML(emit_launchers)は既定 OFF
    (サーバレス配布用途のみ・明示 True で生成可)
  - ``link_files=False`` で従来互換(out_dir/DATA/ へ全複写)
  - `existing_export` はプロジェクト隣接 .kasc も探索
  - bridge ``kasugaiExport`` に ``link_files`` 引数を追加
  - Canvas 側 `shared/kasc.js` も対応: 外部プロジェクトの ``..``
    参照を ``@parent`` へ変換し Cesium 以外のエンジンでも
    プロジェクト外の原本参照を配信できるようにした

## 4.17.0

- **`.kasc` ネイティブ参照の形式拡大＋フォールバック変換先を
  FlatGeobuf へ変更**。Canvas 対応形式(ogrsql: 行まで)を
  `_native_ref` が直接参照するよう拡張:
  - 新規ネイティブ参照: `.kml`/`.kmz`(`kml:`)、`.gpx`(`gpx:`)、
    `.topojson`(`.json`/`topojson=`)、`.czml`、`.igc`、
    `.gml`、`.zip`(Shapefile ZIP→`shp:`)、`.sqlite`/`db`/`mdb`→`ogrsql:`
  - Shapefile: `.shp` 指定時は `.dbf`/`.shx`/`.prj` 等の
    sidecar 一式を DATA/ へ複製して `shp:` 行を出力
  - QGIS `WFS` プロバイダレイヤ → `wfs:` 行(URL+typename を
    プロバイダ URI から再構成、version=2.0.0 既定)
  - リモート http(s)/vsicurl も同形式を直参照
  - `_export_geojson` → `_export_vector` に汎用化し、
    フォールバック変換先を FlatGeobuf(空間インデックス付き・
    GeoJSON より軽量・全エンジン対応)を第1候補へ変更。
    ドライバ非搭載/失敗時は Parquet→GeoJSON の順でフォールバック。
    `fields`/`where`/`limit` の焼き込みも同じ経路で行う
  - `kasc_import.py` も新行タイプ(`gpx`/`topojson`/`czml`/`esrijson`/
    `geojsonl`/`wkt`/`wkb`/`igc`/`polyline`/`gml` 等)をパース対象に追加
    (ogr で読めるものは QGIS レイヤ化、読めないものは skipped 報告)

## 4.16.0

- **`.kasc` エクスポートの属性フィールド選択・行フィルタ・地物数上限**
  (Issue #14)。bridge `kasugaiExport` と
  `export_kasugai_project` に `fields`/`where`/`limit` 引数を追加。
  いずれも全レイヤ共通値、または `{レイヤ名 or レイヤID: 値}` の
  レイヤ毎 dict を受け付ける(QGIS「ベクタレイヤを保存」ダイアログの
  フィールド選択、ogr2ogr の `-select`/`-where`/`-limit` 相当)。
  - `fields`: 出力する属性列名のリスト(カンマ区切り文字列も可)。
    `DATA/*.geojson` の properties が選択列のみになる。
    存在しない列名はそのレイヤを errors へ記録して除外
  - `where`: QgsExpression 式で出力地物を絞る。レイヤの
    プロバイダフィルタ(subsetString)とは AND 適用。
    式のパースエラーは errors へ記録してそのレイヤを除外
  - `limit`: レイヤ毎の出力地物数上限(1以上の整数。
    大容量レイヤの配信サイズ制御用)
  - いずれかを指定したベクターレイヤはネイティブ参照
    (`gpkg:`/`geojson:` 等)を使わず、QgsFeatureRequest+materialize で
    条件適用済みの地物を GeoJSON 変換で焼き込む。どのソース形式でも
    フィルタが出力データへ確実に反映される
    (.kasc 行形式・Canvas 側の変更は不要)
  - `layers` 結果の各レイヤ辞書に `filter` キーで適用条件を返す

## 4.15.0

- **Re:Earth CMS 連携を追加**(`reearth_cms.py` 新設、Issue #11)。
  Integration API(`https://api.cms.reearth.io/api`)を使い、
  ベクタレイヤを CMS アイテムとして登録(Phase 1)し、
  `.kasc`+`DATA/` 出力物を ZIP 化して CMS アセットとして
  アップロード・公開(Phase 2、assets.cms.reearth.io 公開URL取得)できる。
  bridge メソッド: `cmsStatus`/`cmsSettings`/`cmsSchema`/
  `cmsRegisterLayer`(属性→フィールドkey マッピングは同名自動対応＋
  dict 指定。`geometry_key` で地物ジオメトリを EPSG:4326 GeoJSON
  geometry として格納、`publish` で即公開)/`cmsUploadKasc`。
  インテグレーショントークンは環境変数 `REEARTH_CMS_TOKEN` 優先、
  未設定時は QSettings `reearth_cms_token`。bridge はトークン値を
  返さない(リポジトリへのコミット禁止)。読み取り側(CMSアイテムの
  レイヤ読み込み等)は kasugai_canvas#132 が担う
- **`ogrsql:` 行タイプの取り込みに対応**(`kasc_import.py`)。
  Canvas 側で新設された OGR SQL SELECT 行(`ogrsql:タイトル|SELECT ...`)を
  QGIS 側でもネイティブに復元する。`ogr.ExecuteSQL(dialect="OGRSQL")` を
  QGIS 内の GDAL で直接実行し、結果を memory プロバイダのベクターレイヤー
  として追加する。FROM 参照は QGIS プロジェクトレイヤー(表示名/レイヤーID)・
  `'ds'.'layer'` 形式・DATA/ 相対パス・http(s) URL(/vsicurl/)を解決し、
  クエリ末尾の Canvas オプション(`| off`/`| attr=`/`| render=` 等)は
  実行前に除去する。QGIS4 の `QgsGeometry().fromWkb`(インスタンスメソッド)・
  `ogr.Open`(OpenEx 非対応)に準拠
- **`where=` を「行の最終オプション・値は改行まで」の厳格規約へ変更**。
  式中に `|`(`||` 連結・`'a|b'` リテラル等)を含む subsetString も
  そのまま `where=` へ出力できるようになった(従来は `|` 含有で
  GeoJSON 変換へ逃がしていた)。`off` や他の `key=value` は
  `where=` より前に置く。`view:` の `;where=` は対象外(値に `|` 不可)。
  where-eval.js(クライアント評価)は `||` 文字列連結に対応済みのため
  `||` 含む式も `geojson:`/`flatgeobuf:`/`geoparquet:` でそのまま送出する
  (単独 `|` のビット演算・`%` 剰余は非対応のまま GeoJSON 焼き込み。
  `gpkg:`/`duckdb:` は SQL 評価でいずれもそのまま渡る)。
  書き出し順も `where=` を必ず行末に出すよう整理した
  (kasc_import.py 側も行末規約で `|` 含む式を復元)
- レイヤーフィルタ(subsetString)の `where=` 送出を全ネイティブ形式へ拡大。
  従来 `gpkg:`/`duckdb:` 系のみだった `where=` を
  `geojson:`/`flatgeobuf:`/`geoparquet:`(URL)行にも発行する
  (Canvas 側 shared/where-eval.js の OGR SQL WHERE句準拠クライアント
  評価。ローカル/URL・GeoJSON/FGB を含む全分岐で統一)。
  where-eval が解釈できない式(サブクエリ・未対応関数・QGIS式記法)は
  従来通り GeoJSON 変換でフィルタを地物へ焼き込む。
  ローカル Parquet は従来通り `duckdb:+format=parquet+where=` で SQL 評価
- kasc_import.py のメタ行タイプに `view:`/`html:`/`portal:`/`link:` を追加。
  `portal: … | html=ファイル/URL` のポータル全体HTML指定と
  HTML内 `data-view=`/`data-link=`/`data-cam=`/`data-base=`/`data-clear`/`data-close` の
  GIS操作属性も Canvas 側で実装済み(全エンジン共通の shared/portal.js で動作)
  Canvas 側の新行形式(ポータル開始画面・目的別ビューカード)を
  .kasc 逆取り込み時にレイヤ行と誤認しないよう読み飛ばし対象へ登録
- `skills/webgis-convert.md` を追加(geo_driver から移動)。
  geo_driver の同梱指示書集約がプラグイン別 `skills/` 対応になったため、
  KASUGAI Canvas 向け変換・kasugaiExport の手順書は本プラグインの責務として同梱する

## 4.14.0

- **`.kasc` 逆取り込み機能を追加**(kasc_import.py + bridge
  `kascInspect`/`kascImport`)。`kasugaiExport` の逆方向として、
  `.kasc+DATA/`(ローカルパスまたは http(s) URL)を QGIS プロジェクトへ
  再構成する。`xyz:`/`base:`→XYZラスタ、`wms:`/`wmts:`→WMSラスタ、
  `geojson:`/`gpkg:`/`geoparquet:`/`flatgeobuf:`/`shp:`/`kml:`→
  ベクター(ogr)、`duckdb:`/`csv:`/`tsv:`→delimitedtext(ローカル)または
  ogr、`mvt:`/`pmtiles:`→ベクタータイル、`3dtiles:`→TiledScene、
  `geotiff:`/`image:`→ラスタ、`fly_geojson:`→ベクター。
  `style=`(.qml・リモートは一時DL)・`minScale=`/`maxScale=`・
  `opacity=`・`where=`→subsetString・`attr=`/`出典`→attribution・
  タイトルの `/` → レイヤツリーグループ(`//` は排他グループ)・
  `| off`・`group:` 折りたたみ・`theme:` → マップテーマ・
  `bookmark:` → bookmarks.xml インポート・`cam:` → キャンバス
  中心/縮尺(送出側近似式 h=scale*0.2 の逆算)/回転を復元する。
  `bbox=` は Canvas の描画範囲制限として、
  setMapClippingRegion のあるQGIS系ではクリッピング領域、
  無い系(QGIS4)ではラスタの setExtent(レイヤCRSへ変換した矩形)
  へフォールバック適用する(ベクターは未対応として警告)。
  theme: のレイヤ照合は NFKC 正規化+リーフ名でも行い、
  空テーマは `レイヤ指定なし` と区別して警告する。
  `kascInspect` はプロジェクトを変更しない dry run(集計+参照解決)。
  応答は `added`/`skipped`(理由付き)/`warnings`(Canvas専用オプション=
  extrude/time等の未適用を列挙)を返す。既存 WebGIS → QGIS →
  再エクスポートの変換パイプラインの往路として、AIスキル
  `webgis-import` から呼ばれる想定
- `kascImport` に **`replace` オプション**(既定 False)を追加。
  取込レイヤへ `kasc_source` カスタムプロパティ(正規化した
  source キー)を付与し、replace=True では同キーの前回取込
  レイヤと取込専用に作成した空グループを除去してから取り込む
  冪等モード(応答 `replaced` に除去数)。同じ .kasc の
  再取り込みで重複しない
- **同梱 AI スキルを `skills/` に配置**(geo_driver の集約拡張で
  `qgis-plugin/<id>/skills/*.md` が全プラグインから読めるようになった
  ため責務プラグイン側へ移設): `skills/webgis-convert.md`
  (geo_driver から移動・Canvas 向け形式変換の手順書)と
  `skills/webgis-import.md`(新規・既存 WebGIS/.kasc の QGIS 取り込み
  手順書。`kascInspect`/`kascImport` と汎用 Web ソースの
  pyeval レシピを記載)の2本

## 4.13.1

- 個別利用時にGeoSuiteツールバーが表示されない不具合を修正。
  `_geo_toolbar()` に `ensure_visible` 引数を追加し、項目追加経路では
  ツールバーの可視状態を保証するようにした(ドライバ非稼働の個別利用では
  表示を強制する経路が無く、保存済みウィンドウ状態等でツールバーが
  非表示のままになり得た)。unload時のremoveAction経路は従来通り
  表示状態を変更しない

## 4.13.0

- Navara エンジン対応: KASUGAI Canvas の `navara` エンジン
  (`web/navara/`、.kasc 再生対応済み)を起動エンジンとして選択可能にした。
  `VALID_ENGINES`/`_LAUNCHER_ENGINES`・パネルの Engine コンボ・
  エンジン起動 HTML(`navara.html`・index.html のリンク一覧)・
  bridge `openExternal("navara")`・`/kasugai?engine=navara` が利用可能。
- metadata.txt の `tags` に `navara`/`gsimap`/`leaflet` を追加
  (plugins.qgis.org のタグ一覧を Canvas エンジン一式に合わせた)。
- パネル説明文・README/SPEC のエンジン列挙に Navara を追記
  (i18n 9言語カタログも同期)。

## 4.12.4

- plugins.qgis.org セキュリティスキャン対応: `except ... continue` 6箇所
  (kasugai_export.py 1箇所・server_manager.py 5箇所)のインライン抑制が
  `# nosec B110`(try/except/pass 用のID)になっており B112
  (try/except/continue)が抑制されず、4.12.3 がサイトスキャンで
  ブロックされていた問題を修正(`# nosec B112` へ訂正)。
- QGIS core から撤去され認識されなくなった非推奨フラグ `supportsQt6` を
  metadata.txt から削除(アップロード時の deprecation 警告対応。
  QGIS4 対応判定は qgisMinimumVersion/qgisMaximumVersion の範囲で行われる)。

## 4.12.3

- 公開前の実機動作確認で発見した不具合を修正: `_tree_layers()` が
  4.12.2 で 4 要素タプル `(layer, groups, visible, node)` を返すように
  なった際、更新漏れした 3 要素アンパック 6 箇所
  (kasugai_export の base:XYZ 検出・theme: 行生成 2 箇所、
  live_sync のタイトル写像、server_manager の writeback 解決・
  タイトル写像)により `kasugaiExport` が
  "too many values to unpack (expected 3)" で失敗していた問題を修正。
  あわせて kasugai_export.py の既存 flake8 E306 指摘を解消。


## 4.12.2

- QGIS レイヤツリーの凡例ノード順・ユーザーラベル・凡例表示名を
  `legendnode:` メタ行として出力し、グループの checked/unchecked/partial
  (中間)状態を `group:` 行の `checked=` オプションで出力するようにした(#63)。


## 4.12.1

- mvt:/pmtiles: 行タイプに対応した Canvas 向けに、QgsVectorTileLayer の
  XYZ テンプレート/TileJSON/PMTiles URL を mvt:/pmtiles: 行として出力するようにした
  (ローカル .mbtiles 等 URL 参照できないものは従来どおり理由付き skipped)。
  併せて未対応レイヤ種別の skipped 理由表記を整理済み(#50 方針)。


このファイルでは geo_webview プラグインの主な変更点を記録します。

記法は [Keep a Changelog](https://keepachangelog.com/ja/1.0.0/) に基づき、
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) に準拠します。

## バージョン形式: VA.B.C

- **A**: QGIS コア更新やプラグインアーキテクチャ大幅変更などのメジャー変更
- **B**: UI 変更・新機能追加・中規模な機能拡張
- **C**: 軽微な不具合修正・小改善・プロファイル/プラグインの微修正

## [4.12.0] - 2026-11-08

### Added

- **Live Driver MCP リレー(CDN ホスト版 AI チャット向け)**: 新エンドポイント
  `GET /live/mcp-discover`・`POST /live/mcp`(`live_mcp.py`)。
  KASUGAI Canvas の AI チャットはローカルアプリ(:8510)では
  `/api/qgis-live/mcp` リレー経由で Live Driver の MCP ツール
  (`qgis_pyeval`/`qgis_bridge_call`/`qgis_screenshot` 等)を使えるが、
  CDN ホスト版には相当するバックエンドが無かった。geo_webview の
  内蔵サーバは既に CORS + Private Network Access 対応済みのため、
  その経路に Live Driver `/mcp` へのリレーを載せて CDN からも
  同じツール群(Processing 解析・他プラグインの bridge_call 含む)へ
  到達できるようにした。
  - `GET /live/mcp-discover`: `~/.qgis-live/` レジストリを走査して
    稼働中セッションを検出し、ブラウザが登録すべきリレー URL
    (このサーバ自身の `/live/mcp`)を返す。トークンは返さない
  - `POST /live/mcp`: 検出したセッションの `/mcp` へ JSON-RPC を
    転送。トークンはレジストリから読みサーバ側で付与する
    (ブラウザは持たない)。セッション解決は毎回行うため QGIS 再起動で
    ポート・トークンが変わっても自動追随。`Mcp-Session-Id` を往復伝播
  - セキュリティ: `pyeval`=任意コード実行が乗るため **TCP ピアが
    loopback の接続のみ許可**(他の `/live/*` より露出が大きい)。
    ブラウザ発は既存 CORS 許可リストで制限され、応答ヘッダに
    `Access-Control-Expose-Headers: Mcp-Session-Id` を追加して
    セッション ID を JS から読めるようにした

## [4.11.0] - 2026-11-08

### Added

- **ライブ連携 逆方向オーサリング(.kasc → QGIS 書き戻し)**: 新エンドポイント
  `POST /live/writeback`。Canvas インスペクタでの表示/テーマ/フィルタ変更を
  `{layers:[{title,visible,where?}], theme?}` として受け取り、
  QGIS プロジェクトへ反映する。
  - `visible` → レイヤツリーのチェック状態(表示時は祖先グループもON)
  - `where` → ベクターレイヤの subsetString(空文字=解除)
  - `theme` → 同名マップテーマがあれば可視性+記録済みスタイルを一括適用
  - 適用中は `LiveSyncController.suppress()` で変更検出を抑止し、
    Canvas 由来の編集が再エクスポートとして Canvas へ往復しないようにした
- **ライブ連携 地物投入(Canvas → QGIS)**: 新エンドポイント
  `POST /live/features`。`{name, geojson, replace?}` の
  GeoJSON(FeatureCollection|Feature[])をスクラッチ(memory)レイヤとして
  プロジェクトへ投入する。ジオメトリ型混在は型ごとに分割、属性は
  `QgsJsonUtils` でフィールド化し、レイヤツリー先頭の「Canvas」
  グループへ追加。`kasugai_live_name` カスタムプロパティで同名再送を
  置換(既定 replace=true)。投入は通常のプロジェクト変更として
  live sync の差分エクスポートで Canvas へ往復する
- **bridge 新メソッド**: `liveWriteback(payload)` /
  `liveAddFeatures(name, geojson, replace)` —
  上記と同じ適用ロジックを bridge_call / MCP から実行可能
- **QGIS → Canvas 選択同期**: レイヤの selectionChanged を監視し
  `{layers:[{layer,ids,count}],rev}` を `_live.qgis_selection` 経由で
  `GET /live/state` に公開 + 稼働中 Canvas へ liveSync プッシュ
- **オンデマンド配信 API**:
  - `GET /live/layers` — kasc タイトル付きレイヤカタログ
  - `GET /live/features?layer=&bbox=&pt=&tol=&limit=&offset=` —
    範囲/地点指定の地物配信(GeoJSON+`_display`)
  - `GET /live/selection` — QGIS 側選択地物の GeoJSON
  - `GET /live/render?bbox=&w=&h=&layers=&bg=transparent` —
    EPSG:4326 範囲のマップ描画PNG(Canvas「QGIS描画」フォールバック用)

## [4.10.0] - 2026-11-07

### Added

- **QGIS4 3Dグローブビュー対応**: `<mapViewDocks3D>` のグローブビュー
  (シーンCRSが地心系 = `project.crs().toGeocentricCrs()`、
  通常 EPSG:4978)を正しく出力するようになった。
  - ビューごとの `<qgis3d><crs>` を読んでシーンCRSを解決
    (従来は常に `project.crs()` で変換していたため、シーンCRSと
    プロジェクトCRSが異なる場合に位置がずれていた)。
    地心系は `QgsCoordinateReferenceSystem.type()==Geocentric` で
    判定し、注視点の ECEF 座標を測地座標へ変換してカメラ位置を
    求める(非WGS84の地心系は EPSG:4979 経由)
  - グローブビューは `scene3d:` 行へ `globe=on` を付与
- **3Dアニメーション → FLYルート出力**: 3Dビューの
  `<animation3d>` キーフレーム(注視点+dist/pitch/yaw+時刻)から
  各時刻のカメラ位置を計算し、カメラ軌道を
  `fly_geojson:` 行 + `DATA/anim3d_<slug>.geojson` として出力。
  speed はカメラ軌道の3D総延長÷アニメーション時間(m/s)、
  `properties.fly` に speed/step/view=camera、`properties` に
  `source="qgis3dAnimation"`・`keyframes`・`duration` を埋め込む
  (キーフレーム2個未満は出力しない)

### Fixed

- **3Dビューのカメラ姿勢変換を QgsCameraPose 準拠へ修正**:
  QGIS ソース(`QgsCameraPose::updateCamera`/`updateCameraGlobe`・
  `rotationFromPitchHeadingAngles`)からカメラ位置を再導出し、
  従来の変換が高さと水平距離を入れ替えて出力していた問題を修正。
  - 正: 高さ=`dist·cos(pitch)`、水平距離=`dist·sin(pitch)`、
    カメラは注視点の方位 `(180−yaw)`° に位置
    (QGIS yaw は反時計回り正方向のため視線方位は `360−yaw`)
  - 出力 `p=` を QGIS pitch(0=真俯瞰・90=水平)から
    Cesium pitch(`pitch−90`)へ変換(従来の `p=−pitch` では
    俯瞰ビューが水平視点になっていた)
  - `zMap`(注視点の高さ)をカメラ高へ加算(従来は無視)

## [4.9.0] - 2026-11-07

### Added

- **ライブ双方向連携 (live sync)**: Canvas を QGIS のライブ連動ビュー化。
  - QSettings `kasugai_live_sync` / bridge `liveSyncStart` で有効化すると、
    レイヤ編集(地物追加/削除・ジオメトリ/属性変更)・スタイル変更・
    レイヤ追加/削除・ツリー可視性変更を 1.2 秒デバウンスで検出し、
    最後のエクスポート先へ**差分エクスポート**(未変更レイヤの
    GeoJSON/.qml/焼き付けPNG 書き出しを省略)する。構造変更時は全再出力。
  - エクスポート時 `.kasc` に `live: <base URL>` 行と `live.json`
    マニフェスト({rev, updated, changed})を出力。Canvas 側は
    live.json ポーリングまたは /api/command の `liveSync` プッシュで
    即時反映し、テキスト不変時は変更レイヤのみ再読込する。
  - **逆方向(Canvas → QGIS)**: 新エンドポイント
    `POST /live/camera`(Canvas カメラ → QGIS キャンバス中心/縮尺/回転)、
    `POST /live/selection`(Canvas 地物選択 → QGIS レイヤ選択。
    ids/bbox/点+buffer_m 指定)。`GET /live/state` が連携状態+
    キャンバス状態を返す。POST は /live/* のみ許可(CORS 既存許可リスト)。
  - bridge: `liveSyncStatus`/`liveSyncStart`/`liveSyncStop`/`liveSyncFlush`。

## [4.8.0] - 2026-11-07

### Added

- アトラス有効な印刷レイアウト → Canvas FLY ルート出力
  (`.kasc` エクスポート・bridge `kasugaiExport` の
  `emit_atlas=True`、既定 ON):
  - 各アトラスページの表示範囲(参照地図の extent)を巡回する
    `fly_geojson:` 行 + `DATA/atlas_<slug>.geojson` を生成。
    LineString 座標の Z 値にページ範囲を収める正典カメラ高を
    焼き込み、`properties.heightReference="MSL"` で
    Cesium 側の地形加算を抑止。ページ名一覧は
    `properties.pages`、速度・pitch(-85)・step 等は
    `properties.fly` へも埋め込む(リロード後も復元)
  - ページ順はアトラスのソート/フィルタを反映
    (`atlas.seekTo` 順)。レイアウト名は `Atlas: <名>` の
    ルートタイトルになる
  - Canvas 側: 2D プレイヤー(shared/player-api.js)で
    点ごとの高度を zoom ではなく height として渡すよう修正し、
    可変縮尺のページ巡回に対応。`fly_geojson` を
    NON_LAYER_TYPES に追加(テーマ適用でルートが `| off` に
    なる既存不具合の修正)
  - 印刷レイアウト本体の PDF 出力は従来どおり `/layouts`・
    `/layout-pdf`(Canvas 印刷ダイアログの「QGIS レイアウトPDF」)
    で、アトラスは全ページが 1 PDF に出力される

## [4.7.1] - 2026-11-07

### Added

- `.kasc` エクスポートの WMS/WMTS・グループ対応を強化:
  - `wms:` 行に `version=` を追加(ソースURIにバージョン指定がある
    場合のみ)。Canvas の GetMap 組み立てが 1.3.0→`CRS=` /
    それ以外→`SRS=` を正しく使い分けられるようになる
  - レイヤツリーの相互排他グループ(チェックで1つだけ表示)を
    Canvas の排他グループ指定どおり直系レイヤのタイトルを
    `親//レイヤ` の `//` 区切りで出力。Canvas 側では排他ラジオ
    グループとして再現される

## [4.7.0] - 2026-11-07

### Added

- QGIS 3Dビュー設定の反映を拡充(kasugai_canvas #60 対応):
  - `terrain:` 行に `generator=`(地形ジェネレータ種別)/`offset=`
    (elevation-offset)/`shading=on`(地形陰影)を追加。
    generator=flat は Canvas(Cesium)側で地形OFFとして反映
  - 新規 `scene3d:` 行: 3Dシーンの背景色(`background=#RRGGBB`・
    白以外)・スカイボックス(`skybox=on`)・影(`shadows=on`)・
    スクリーンスペースAO(`ao=on`)・Eye Dome Lighting(`edl=on`)を
    非既定値のみ出力。Canvas は背景色→シーン背景+空非表示、
    skybox→既定星空復帰、shadows→shadowMap 有効化として反映
  - 新規 `light:` 行: 平行光源(directional-light)をシーン座標の
    光源方向ベクトル(x=東,y=上,z=南)から方位/仰角へ変換し
    `az=`/`el=`/`intensity=`/`color=` として出力。
    Canvas は先頭カメラプリセットの ENU→ECEF 変換で
    `scene.light`(DirectionalLight)へ反映し地形ライティングを有効化
  - ベクターレイヤの3Dレンダラ立ち上げ(QgsVectorLayer3DRenderer の
    ポリゴン/ラインシンボル)をベクター行の `| extrude=<m>`・
    `| z=<m>` オプションとして出力。Canvas(Cesium)側で polygon の
    height/extrudedHeight へ反映(render=primitive 経路では無効)
- 残り未対応: QGIS スカイボックスのテクスチャ画像・点群3Dレンダラ・
  ポイントライト・3Dアニメーション(keyframes)

## [4.6.2] - 2026-11-07

### Fixed

- `embed_gpkg_style=True` で GPKG への layer_styles 書き込みが
  DATA/ へのコピー**後**に行われ、配布コピーにスタイルが含まれない
  問題を修正(4.6.1 と同類の「スタイルが配布物へ届かない」不具合)。
  埋め込みをコピー前に移動し、同一 GPKG の複数レイヤでは既存の
  配布コピーを同一名で上書き再コピーして全レイヤ分を反映するようにした。
  http(s) URL 参照の GPKG には書き込めないため対象外に変更
  (これまで警告なしで常に失敗していた)。temp GPKG の実機検証で
  配布コピーに全レイヤ分の layer_styles 行が入ることを確認
- QML 関連コードで QGIS 4.0 実機検証により到達不能と判明した
  理由不明のフォールバックを除去:
  `QgsSymbolLayerUtils.svgSymbolNameToPath` の1引数呼出し
  (2引数必須のため必ず TypeError→手動検索へ落ちていただけ)、
  同関数の外側 try/except と svg_paths 手動検索ループ
  (QGIS 側が同じパスを検索済みで重複)、
  `QgsMapLayerStyle.xmlData()` の非 str 分岐(常に str)、
  MapThemeLayerRecord の callable/getattr 防御分岐
  (`layer()`=メソッド・`usingCurrentStyle`/`currentStyle`=属性と実測)、
  `saveStyleToDatabase` の tuple 戻り値分岐(str のみ返す)。
  テーマのスタイル記録取得失敗は黙って捨てず warnings へ記録するよう変更

## [4.6.1] - 2026-11-07

### Fixed

- テーマ別名前付きスタイル `DATA/<slug>__<theme>.qml` のシンボル画像
  (SVG/ラスタ) が絶対パスのまま残り Canvas 側で解決できなかった問題を修正。
  テーマスタイルも `_export_qml_assets` を通し、参照を DATA/ 内の
  ファイル名へ書き換えるよう接続（実機検証で DM_1__2.qml の絶対パスが
  `DM_1_*.svg` 相対名へ書き換わることを確認）。

## [4.6.0] - 2026-11-07

- マップテーマのスタイル再現を強化: テーマが記録するレイヤー別の
  名前付きスタイル(MapThemeRecord.LayerRecord.styleName)を
  `DATA/<slug>__<theme>.qml` として出力し、`theme:` 行の該当タイトルに
  `;style=` を付与する。QGIS でテーマ別にスタイルを切り替えている
  プロジェクトを Canvas 側でも再現できる(kasugai_canvas 側が
  テーマ適用時に .qml を差し替え)
- .kasc 行と出力ファイルの紐付けは従来どおり slug 規則
  (`<slug>__<theme-slug>.qml`)

## [4.5.0] - 2026-11-07

- KASUGAI Canvas 連携エクスポートの再現度を強化(kasugai_canvas Issues #49-61 対応):
  - 時間対応レイヤ(QgsTemporal)を `time=`/`time_end=` オプションへ自動出力(#57)
  - ベクターレイヤの不透明度を `opacity=` として全ベクター行へ出力(#58)
  - レイヤ/地物ブレンドモード・未対応レンダラ(2.5D/反転ポリゴン/
    ジオメトリジェネレータ等)を warnings へ明示(#54/#58)
  - ヒートマップ/ポイントクラスタ/ポイント変位レンダラを Canvas 側の
    `heat=on`/`cluster=on` へマッピング(#54)
  - WMTS レイヤ(tileMatrixSet を持つ wms ソース)を `wmts:` 行として出力(#51)
  - 非GeoTIFFラスタ(JPEG/PNG/VRT/IMG/SDAT/GRIB 等)と再現不能なレンダラ設定
    (疑似カラー/ヒルシェード/ストレッチ/パレット)を QGIS で描画済み PNG へ
    焼き付け `image:` 行として出力(#52/#53)。multibandcolor のバンド選択は
    `bands=` として出力
  - 対象外レイヤ種別(メッシュ/ベクタータイル/点群/アノテーション/
    プラグイン/グループ)の skipped 理由を和訳で明示(#50)
  - レイヤーツリー詳細状態: グループ折りたたみを `group:` 行、
    カスタムレイヤー順(hasCustomLayerOrder)を行順で出力(#59)
  - 保存済み3Dビューを `cam:QGIS3D <名前>` 行(dist/pitch/yaw→位置・姿勢逆算)
    と `terrain:` 行(垂直誇張)として出力(#60)
  - プロジェクト保存時の自動再エクスポートを追加(#61)。
    QSettings `kasugai_auto_export` を true にすると projectSaved 直後に
    kasugaiExport(open_app=True) 相当を遅延実行し Canvas へ即時反映

## [4.4.0] - 2026-11-07

- レイヤの「縮尺による表示」設定（`hasScaleBasedVisibility` +
  `minimumScale`/`maximumScale`）を `.kasc` 行へ `| minScale=` / `| maxScale=`
  として出力するようにした。ベクター（geojson/gpkg/geoparquet/flatgeobuf/
  duckdb）、3dtiles、xyz/base、wms、geotiff の全レイヤ行が対象。
  KASUGAI Canvas 側で QGIS と同じ縮尺範囲（minScale=引き側限界→ズーム下限、
  maxScale=寄り側限界→ズーム上限）の表示/非表示として再現される。

## [4.3.0] - 2026-11-07

- GDAL ラスタレイヤ（GeoTIFF/COG）を `geotiff:` 行として `.kasc` に出力するようにした。
  ローカルの `.tif`/`.tiff`/`.gtif` は `DATA/` へ複製して相対参照し、
  `http(s)`/`/vsicurl/` の COG URL はそのまま参照する。
  レイヤ不透明度は `opacity=` へ、出典は `attr=` へ引き継ぐ。
  再生は KASUGAI Canvas（Cesium エンジン）の geotiff.js デコードで行い、
  EPSG:4326/3857 はタイル LOD、それ以外の座標系は四隅再投影のオーバーレイ描画となる。
  これまでは XYZ/WMS/3dtiles 以外のラスタがスキップ対象だった

## [Unreleased]

- `.kasc` 既定ベースマップ群の `淡色地図`/`全国最新写真`（GSI `pale`/`seamlessphoto`）に
  `minZoom=2` と `bbox=122,19,155,47` を追加。両タイルはズーム 2 未満および
  日本周辺の範囲外が存在せず、Canvas 側で global 表示時に大量の 404 タイル要求が
  発生していた（Cesium エンジン側でも `base:` 行の `minZoom`/`bbox` 解釈を実装済み）

## [4.2.2] - 2026-11-07 Canvas 連携のループバックアドレスを 127.0.0.1 へ統一

- Canvas 検出・登録・コマンド送信・生成URL の接続先を `localhost` から
  `127.0.0.1` へ統一。Canvas 本体・バックエンド検出・起動HTMLは
  一貫して `127.0.0.1:8510` を使う設計のため、`localhost` が `::1` 優先で
  解決される環境で `[::1]:8510` の無関係なサービスへ接続してしまい、
  検出失敗→`via: qgis-http` への静かなフォールバックが発生し得た
  （`detect_kasugai`/`register_kasugai_project`/`kasugai_command`/
  `build_kasugai_url`/`build_local_view_url`/`build_hosted_view_url`）
- 併せて Canvas 側(web/)も修正: `switchProject` がページ読込後に
  `/api/projects/register` で登録された外部プロジェクトを一覧未反映で
  「プロジェクトが見つかりません」としていた問題を解消
  （切替前にマニフェスト再読込するよう各エンジンで対応）

## [4.2.1] - 2026-11-06 未読込・破損レイヤのエクスポート対応

- `.kasc`+`DATA/` エクスポート(`export_kasugai_project`)で、レイヤツリー上
  `layer()` が `None` の未読込レイヤを黙って落としていた問題を修正。
  `_tree_layers()` がプロジェクトファイル(.qgs/.qgz)内の `<maplayer>`
  定義を layerId で照合して `readLayerXml` で再生成・再登録
  (スタイル等のプロジェクト設定も復元)し、layerTreeRegistryBridge/
  `resolveReferences` でノードへ解決させて本来のツリー位置で出力する。
  解決不能なものは skipped に「(未読込レイヤ)」として記録
- `isValid()` が False の破損レイヤ(読込時にソース未達等)も
  `setDataSource` で同一ソースの再オープンを試みる。復旧できたものは
  warnings に「破損レイヤを再読込」、不能なものは skipped に
  「(破損レイヤ)」として記録

## [4.2.0] - 2026-10-28 GSI Maps エンジン対応

- KASUGAI Canvas の `gsimaps`(地理院地図)エンジンを起動エンジンの
  選択肢に追加(`VALID_ENGINES`・`normalize_engine`)
  - `GET /kasugai?engine=gsimaps`・bridge `kasugaiExport`/`openExternal`・
    `setSettings(kasugai_engine)`・パネルの `Engine:` コンボで選択可
  - エクスポート時に `gsimaps.html` 起動ページも生成
    (`_LAUNCHER_ENGINES` に追加、`index.html` のエンジン一覧にも掲載)
- README/SPEC(英・日)/metadata.txt のエンジン列挙を5エンジンへ更新
- 内蔵 HTTP サーバーの CORS を許可リスト方式へ強化: 全応答で
  `Access-Control-Allow-Origin: *` を返していたのを、file://(null)・
  ホスト版エンジン(github.io・設定のカスタムURL)・ループバックの
  オリジンのみへエコーに変更。OPTIONS の Private Network Access 応答も
  許可オリジンのみ返し、任意サイトからのローカルデータ読み取りを遮断

## [4.1.0] - 2026-10-28 印刷レイアウト PDF 出力エンドポイント

- 内蔵 HTTP サーバーに印刷レイアウト関連の2エンドポイントを追加
  (KASUGAI Canvas 印刷ダイアログの「QGISレイアウトでPDF出力」が利用):
  - `GET /layouts` — プロジェクトの印刷レイアウト一覧を JSON で返す
    (`{ok, layouts:[{name,pages,w_mm,h_mm}]}`)
  - `GET /layout-pdf` — `QgsLayoutExporter` で印刷レイアウトを PDF 出力。
    `?layout=<name>` 省略時は先頭のレイアウト、`?dpi=` で 72–600(既定300)
- レイアウト操作は新設 `_MainThreadInvoker` で GUI スレッドへキューイング
  して実行(HTTPワーカースレッドからの直接呼出しを回避)、PDF出力は
  `_layout_lock` で直列化。一時PDFは送信前に削除
- SPEC.md / SPEC_JP.md のエンドポイント一覧を更新

## [4.0.4] - 2026-10-28 サイトスキャン指摘対応

- `kasugai_export._export_qml_assets()` の .qml パースを stdlib
  `xml.etree.ElementTree` から vendored `defusedxml.ElementTree` へ切替
  (B405/B314 指摘をコード側で解消。geo_import と同じく ElementTree
  facade のみ同梱: `__init__.py`/`common.py`/`ElementTree.py`/`LICENSE`)
- 配布ZIPダウンロード `_download()` に https スキーム検証を追加し、
  `kasugai_download_url()` も https のみ採用へ(B310 指摘に対し
  # nosec の位置を修正した上で実コードでも http を拒否)
- `server_manager.py`(カーソル追跡イベントフィルタ)と
  `settings_dialog.py`(レジストリ自動検出)の try/except/pass に
  # nosec B110 と理由コメントを明示
- `.bandit` に `exclude = defusedxml` と B405 スキップを追加、
  `.flake8` に `defusedxml/*.py` の per-file-ignores を追加

## [4.0.3] - 2026-10-27 配布前チェックの lint findings 0 化

- flake8(プラグイン同梱 `.flake8` 設定)で残っていた 4 findings を解消:
  - `plugin.py` の未使用 import `from qgis.core import Qgis` を除去(F401)
  - `panel.py` のツールチップ翻訳呼出し2件の継続行インデントを修正(E128)
  - `kasugai_export.py` の過剰な空行を整理(E303)
- 機能変更なし(配布 ZIP 作成前の plugins.qgis.org スキャン相当
  チェック通過のための整理)

## [4.0.2] - 2026-10-27 生成HTMLのロケール対応とカタログ整理

- エクスポート起動HTML(`index.html`・`<engine>.html`)を
  日本語ベタ書き(`lang="ja"`固定)から英語ソース＋`__T_*__`
  トークン方式へ改修。`kasugai_export._localize_page()` が
  `i18n_json.translate_text()` で `geo_webview.page` コンテキストを
  引き、QGISのUI言語に追従した起動HTMLを出力する
  (未対応言語は従来通り英語)。JS内メッセージも同一仕組みで置換
- `/present` 共有ページの表示文字列(操作ヒント・ナビボタン
  title/tooltip・HUDラベル・独立ビュー表示)を同じ仕組みで
  ローカライズ(`server_manager._localize_page()`)
- `i18n/*.json` 9言語へ `geo_webview.page` コンテキスト41キーを追加
- ソースから参照されなくなった旧文言のカタログキー39件を除去
  (旧「▶ Open」・`+ kasugai_canvas.zip` 時代のツールチップ・
  削除済み OGC/ビューア経路のメッセージ・旧インストール通知等)
- なお `panel.py` のエンジンコンボ再構成(`addItem("Cesium (3D)")` 等)
  と `ZIP`/`📁` ボタンラベルは tr() 未マークのまま(固有名詞のため
  実害なし)

## [4.0.1] - 2026-10-27 KASUGAI 出力 UI の未翻訳文字列を9言語カタログへ追記

- `i18n_tool.py check` で検出されたカタログ未登録26キー
  (実行時は全言語で英語フォールバックしていた)を
  `i18n/*.json` 9言語全てへ追記:
  - `geo_webview` コンテキスト 19件:
    「▶ Canvas」「▶ WebView」ボタン、Export/ZIP/📁/↺/? の
    ツールチップ、保存先選択ダイアログと成否メッセージ、
    起動フォールバック通知(`Exported to {0}. {1}` /
    `KASUGAI Canvas is not running…` / `Local delivery…` /
    `Serverless delivery…` / `No engine available…`)等
  - `QMapPermalinkPanelBase` コンテキスト 7件
    (panel_base.ui 側の同一文字列)
- 翻訳は ja/de/es/fr/it/pt/ru/zh/hi を作成。`{0}`/`{1}`/
  `<channel>` 等のプレースホルダと製品名は保持
- なお `kasugai_export.py` の起動HTMLテンプレート
  (`_ENGINE_LAUNCHER_HTML`/`_LAUNCHER_INDEX_HTML`)は
  `lang="ja"` 固定の日本語ベタ書きのまま残存(生成HTMLの
  `translate_text` 化は別途対応が必要)

## [4.0.0] - 2026-10-27 マルチエンジンを主軸としたメジャー更新

主な変更: **マルチエンジン**（Cesium / MapLibre / OpenLayers / Leaflet）
対応を本プラグインの主軸として確立し、配信アーキテクチャと
ドキュメントをこれを中心に全面再構成した。

- マルチエンジン配信アーキテクチャの確立:
  - 同じ `.kasc`+`DATA/` を4エンジンで再生（`?engine=` / `<engine>.html`）
  - エンジン本体は GitHubPages CDN（kasugai-canvas-web、
    `stable`/`unstable` チャンネル）から配信し、
    データのみ自ホスト/WebGIS から供給する構成を既定化
  - 起動HTMLはローカル探索（`./ ../ ../../ /`）→ ホスト版への
    フォールバックで CDN/同梱の混在にも対応
- パネルを3行構成に整理（保存行/CDN行/起動行）し、
  【エクスポート】【ZIP】【▶ WebView】【▶ Canvas】を機能の柱として明確化
- 専用ドキュメントサイトを新設: `docs/`（index + architecture /
  features / engines / getting-started / technical / license）。
  正式ドキュメントは本サイトとし、`DOC_JP.md` を生成元として
  `scripts/build_geo_webview_docs.py` で自動生成
  （左サイドバー目次・Mermaid 構成図・3本柱カード）。
  README は最小構成（概要＋リンク＋クイックスタート）へ縮小
- 配布 ZIP から `docs/` を除外（build-plugin-zip.py の除外強化）
- パネル「Web配信」グループの枠上（右上）に `?` ヘルプボタンを追加:
  ドキュメントサイト（GitHub Pages）をブラウザで開く

## [3.37.0] - 2026-10-27 ZIP をダウンロード方式へ変更（エクスポート時生成を廃止）

- パネル【エクスポート】で `kasugai_canvas.zip` を生成しなくなった
  （`.kasc`+`DATA/`+`<engine>.html`+`index.html` のみ出力。
  bridge `kasugaiExport(emit_zip=True)` は従来通りZIP生成可）
- パネルに【ZIP】ボタンを追加（CDN 行に配置）: エクスポート物一式を
  `kasugai_canvas_<チャンネル>.zip` としてブラウザでダウンロードする
  （ファイル名は CDN コンボのチャンネルを反映。例 stable →
  `kasugai_canvas_stable.zip`、カスタムURLは末尾パス要素）
- `/export-data/kasugai_canvas*.zip` はファイル未生成でも
  オンデマンドで ZIP を固めて返すようにした
  （`Content-Disposition: attachment` 付き。常に直近エクスポートの最新内容。
  エクスポート実行時は残存した旧ZIPを除去して陳腐化を防止）
- 出力される `index.html` に「パッケージ ZIP」セクションを追加
  （サーバレス WEB 配信経路の下。HTTP 配信時のみ有効）
- README/README_JP: 連携構成図を最終形に整理
  （外部HTTPサーバー→WebGIS 改名、ZIP ダウンロード→静的ホスト/Re:Earth
  の2系統配線、CDN→WebGIS 配線追加、サブグラフ順序整理、
  ArcGIS ノード簡素化）＋ セクション4「WebGIS」に
  外部ホスト配信の2パターン（CDN 利用/同一ホスト同梱）比較を追記
