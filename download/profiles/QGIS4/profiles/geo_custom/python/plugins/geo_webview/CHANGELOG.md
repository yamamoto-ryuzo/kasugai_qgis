# 変更履歴(Changelog)

メジャーバージョンごとの集約。個別バージョンの詳細は git コミット履歴を参照。

## V6 — ローカル完結サーバー付き配布と完全 Web 化 (6.0.0 / 2026-12-25)

QGIS プロジェクトのエクスポート物が、インストール不要・コーディング不要で「ローカル環境でも動くサーバー付き」の配布単位となったメジャー版。エクスポートフォルダをそのままコピーするだけで、受け取った側は同梱 `canvas-server.exe` のダブルクリック一つで byte Range 対応ローカルサーバー+WebView2 地図アプリとして開ける。CDN ホスト版エンジンとの組み合わせでサーバーレスの完全 Web 公開(静的ホストへのアップロードのみ)にも到達。

- 6.3.0: Canvas タブに **DEM / 3D Terrain** グループと **Add DEM Presets** ボタンを追加。QGIS 起動時・プロジェクト読込時・新規プロジェクト作成時の DEM 自動補完と kasugai_qgis ランチャー起動判定を廃止し、必要なときだけ手動で `DEM` グループへ非表示プリセットレイヤを登録する方式へ変更。登録は冪等で既存 DEM/同一 key・URL を再利用し、KASC Import 時の既定 DEM 登録と bridge `demPresets(force=True)` は維持。Canvas Live/KASC Import のチェックボックスを2列グリッドへ compact 化し、グループ余白を削減、未使用の空ステータス行は非表示化。9言語カタログと仕様/使い方ドキュメントを同期
- 6.2.2: DEM プリセット自動補完のトリガーを `projectRead`/`newProjectCreated`/`initializationCompleted` からの遅延1回処理へ変更。無題かつ空の起動直後 scratch project はスキップし、kasugai_qgis でプロジェクト付き起動した場合は起動対象プロジェクトの読込後に追加する。重なったイベントは pending フラグで集約し、既存 DEM/同一 key・URL の再利用で重複追加を防ぐ。自動挿入中は `QgsProject.blockDirtying` を次のイベントループまで保持し、元が clean なプロジェクトでは dirty を残さない。scratch project の保存確認ダイアログでプロジェクト読込が止まる問題と、起動プロジェクトが自動追加だけで保存待ちになる問題を回避
- 6.2.1: DEM プリセット自動補完を kasugai_qgis ランチャー経由起動（`KASUGAI_QGIS_LAUNCH=1`、旧ランチャーでは `PORTAL_USERROLE`）へ限定。QGIS 直接起動では `DEM` グループを自動追加しない。KASC Import 時の明示的な DEM 登録と bridge `demPresets(force=True)` は従来どおり利用可能
- 6.2.0 開発ツリー更新: AI workspace / Engine distribution が両方 OFF の場合でも、エクスポートランチャー `index.html` に AGENTS 取得ボタンと `canvas-engine.zip` 一括取得ボタンを常に残すように変更。チェックは即時配置と新規 ZIP 同梱だけを制御し、後取得導線は残す。エンジンは個別エンジンごとではなく `canvas-engine.zip` 一括取得。個別 `<engine>.html` の setup 節は従来どおり Engine distribution OFF では省略
- 6.2.0 開発ツリー更新: AI 開発ワークスペース・`ui.config.sample.json`・canvas-engine.zip 相当のエンジン本体を Export 時点で即時取得する方式へ変更。取得元はローカル Canvas `web/`/配布 ZIP を優先し、無ければホスト版配布物を使う。取得失敗時は Export を成功扱いのまま warnings に記録し、ランチャー `index.html` にエンジン取得と AGENTS 取得の2つの後取得ボタンを残す（`ui.config.sample.json` は管理者向け節）。Export 配置では engine ZIP/web/ 側の portal `index.html` を root へ展開せず、プロジェクトランチャーを保持する。OFF 時は即時配置と ZIP 同梱を抑制するが、`index.html` の後取得ボタンは残し、既存ファイルは削除しない
- 6.2.0 開発ツリー更新: `canvas-server.exe` の `/api/setup-engine` が、export フォルダに既存 `index.html` がある場合はそれを保持してエンジン本体だけを展開するように修正。`canvas-engine.zip` 内のエンジン単独利用向け root `index.html` による上書きで、プロジェクト案内・AI workspace 案内が消える問題を防止。Canvas 側 `run.py` は `web/developer-workspace/` を engine ZIP から除外し、AI workspace を独立したチェック/API で配布する設計を維持
- 6.2.0 開発ツリー更新: `canvas-server.exe` と内蔵 HTTP サーバーの `/export-data/` が Markdown (`AGENTS.md` / SKILL) を `text/markdown; charset=utf-8` で返すようにし、ブラウザ/WebView2で直接開いた際の文字化けを防止。canvas-server は text 系応答全般へ UTF-8 charset を明示
- 6.2.0: Web タブに **Engine distribution (canvas-engine.zip)** チェック（QSettings `kasugai_engine_distribution`、既定 ON）を追加。有効時は Export 時点でローカル Canvas `web/`・ローカル/ホスト版 `canvas-engine.zip` からエンジン本体を即時配置し、新規 ZIP へ同梱する。ランチャーには修復・後取得用のエンジン取得ボタンを残し、取得失敗時は warnings へ記録する。OFF 時は即時配置と ZIP 同梱を抑制するが、`index.html` の一括後取得ボタンは残し、既存ファイルは削除せず CDN ホスト版エンジンへのリンクは残す。bridge `kasugaiExport` に `emit_engine_distribution` 上書きを追加。ZIP フィルタと 9言語カタログを同期
- 6.2.0: AI 開発ワークスペース（`AGENTS.md`+`.agents/skills/`+`canvas_data/plugins/README.md`）と `ui.config.sample.json` を Export 時点で即時配置する方式へ変更。正本は KASUGAI Canvas の `web/developer-workspace/` で、ローカル Canvas・プラグイン同梱 ZIP・ホスト配布物を fallback 順に使う。Web タブに **AI workspace** チェック（QSettings `kasugai_developer_workspace`、既定 ON）を追加し、有効時はランチャー `index.html` に AGENTS 取得ボタンを残す（即時配置済みなら実行時に隠れ、取得失敗時の後取得/修復経路になる）。OFF 時は即時配置と ZIP 同梱を抑制し、`index.html` の後取得ボタンは残す（既存ファイルは削除しない）。bridge `kasugaiExport` に `emit_developer_workspace` 上書きを追加。canvas-server は `POST /api/setup-developer-workspace` / `POST /api/setup-ui-config` を提供し、workspace 展開をホワイトリスト限定・既存ファイル非上書きで行う。CDN 配布を優先しつつ、小型アセットは canvas-server.exe 埋め込みへフォールバックするため、CDN 未同期やオフラインでもボタンから配置できる。canvas-server 経由の手動リンクもローカル `/api/.../download` を使う。9言語カタログを同期
- 6.1.0: Lizmap/QGIS Server の WMS/WMTS 行へ既定 `proxy=on` を出力し、Canvas ローカル `/api/fetch` 経由のタイル取得を可能にする。KASC Import は `proxy=` を `kasugai_opts` に保持し、再エクスポートで明示的な `proxy=off` も維持。あわせて Canvas の WMS 任意パラメータ(`bgcolor=`/`time=`/`elevation=`/`dim_<名前>=`/`exceptions=`/`sld=`/`sld_body=`/`featurecount=`/`legendformat=` 等)も QGIS 描画へは未適用と警告しつつ `kasugai_opts` へ保持し、import→再エクスポートで欠落しないようにする
- 6.0.2: 静的エクスポートでも `title:` 行を出力（QgsProject.title() 優先・未設定時はファイル名。従来は Live KASC のみ）。KASC Import ではプロジェクトタイトル未設定時のみ `title:` を QgsProject.title へ書き戻す往復に対応（qml-webgis-project 監査: プロジェクトタイトル意味論の静的経路欠落を修正）
- 6.0.1: QGIS プロジェクトカスタム変数を `var: 名前 | 値` 行としてエクスポート/Live KASC へ出力し、KASC Import で QgsProject customVariables へ書き戻す往復に対応。Canvas 側では QML 式の `@名前`・`var('名前')` として解決される。あわせて QML field configurationFlags の HideFromWms/HideFromWfs（旧 excludeAttributesWMS/WFS 含む）が Canvas 属性表示へ反映される
- canvas-server: フレームレス+カスタムタイトルバー(ナビ・最小化/最大化/閉じる・ドラッグ移動)。ページ全体がバーの下に収まる完全分離構造(Canvas 7.4.6)
- 「ホスト版CDNで開く」は WebView2 内で直接遷移し、ブラウザの Local Network Access 制限を受けず CDN エンジン+ローカルデータが動作
  - 追記(開発ツリーの同梱バイナリ更新): 新しい WebView2 ランタイム(Edge 159 系)では LNA 制限が適用され PermissionRequested 未ハンドルでサイレント拒否されることが判明したため、`bin/canvas-server.exe` を権限ハンドラ付き(Other=LocalNetworkAccess を許可)へ差し替え。通常ブラウザ経由では Chrome の許可プロンプト承認が必要な点は変わらない
- 内包エンジンなら外部通信なしの完全ローカル動作。ランチャーから1クリックで CDN から自動配置可能
- Cesium(3D)・MapLibre・OpenLayers・Leaflet・GSI Maps・Navara のマルチエンジンをブラウザ/WebView2 同一表示で提供

## V5 — Canvas タブ再編・KASC 往復の完全化・サーバー付きエクスポート (5.0.0〜5.4.4 / 2026-12)

- **5.0**: 「連携」タブを「Canvas」タブへ再編(Live View/Main View 起動・表示モード・CDN 選択を1画面に集約)。ドキュメント全面刷新(実機スクリーンショット・ガイド画像・実演動画・ライトボックス)
- **5.1〜5.2**: KASC Import の往復精度を完全化 — Canvas 専用オプション(正規名・エイリアス・WFS/タイル系クエリ・polyline/FlatGeobuf sidecar 等)を `kasugai_opts` に保持し import→再エクスポートで欠落しない仕組みを網羅化。`wfs:` 行の WFS プロバイダ往復・純メタ行(`plugin:`/`legend:` 等)の再送出・日本語ローカル相対パス修正。Main View 初期表示の高速化(約2.5〜2.9秒)
- **5.3**: qgis-native 完全参照エクスポート(変換せず QGIS データ源を直接参照)
- **5.4**: byte Range 対応ミニサーバー `canvas-server.exe` をエクスポートへ添付(5.4.0)。ランチャー index.html を目的別構成へ再設計し管理者向けページとして明確化、エンジン未検出時は CDN からの1クリック配置に対応。ui.config.json によるコーディング不要の UI カスタマイズ案内。起動時 dirty 化(DEM 自動補完由来の保存確認ダイアログ)を修正。「ホスト版CDNで開く」を同一タブ遷移化し WebView2 内で CDN エンジンが直接開くように

## V4 — マルチエンジン化とライブ双方向連携の確立 (4.0.0〜4.45.0 / 2026-10〜12)

- **4.0**: マルチエンジンを主軸としたメジャー更新。生成 HTML のロケール対応・9言語 i18n カタログ整備
- **4.9〜4.12**: ライブ双方向連携(live sync)の確立 — エクスポート不要の `/live/kasc` オンデマンド生成、Canvas→QGIS 逆通知(カメラ/選択)、逆方向オーサリング(.kasc→QGIS 書き戻し)・地物投入、Live Driver MCP リレー(CDN ホスト版 AI チャット向け)
- **4.14〜4.15**: `.kasc` 逆取り込み(KASC Import)機能、Re:Earth CMS 連携
- **4.16〜4.23**: エクスポート品質向上 — 属性フィールド選択・行フィルタ・地物数上限、QML ユーザー関数の組込み式展開、ベクター出力形式スイッチ(native/recommended)、スタイル配布を .qml+`style=` の1系統に統一、非表示レイヤ除外による高速化、表示中のみ変換
- **4.29**: XYZ タイルエクスポート(ベクター→XYZ 焼き付け・タイル⇔ベクターの縮尺自動振り分け)
- **4.30〜4.36**: 2画面 live 運用の確立 — Open Canvas Live View(外部ブラウザ一本化、QGIS4 の Software 描画強制で埋め込み WebGL 不可のため)、Live タブ新設による QGIS 側制御集約、ライブモードでベクターをネイティブ形式のまま配信、カメラ位置セマンティクス統一、通常 WebView との完全分離
- **4.37〜4.42**: Canvas Main View 追加(QGIS 内埋め込みの常駐3Dビュー・起動高速化・孤児プロセス防止)、DEM プリセット自動補完(起動時の地形レイヤ登録)、排他グループ/同名グループの復元、DEM グループの terrain 専用往復、PMTiles v3 仕様の Canvas 同期
- **4.43〜4.45**: ドキュメント整備 — ツールバーセクション新設・ボタン別詳細ページ・実機スクリーンショット・実演動画・画像拡大ライトボックス
- 随時: plugins.qgis.org セキュリティスキャン(Bandit・Qt6 Check)対応、QGIS クラッシュ修正(スレッドセーフティ)

## V3 (〜3.37.0)

- 記録は 3.37.0 のみ: エクスポート ZIP をダウンロード方式へ変更(エクスポート時生成を廃止)。それより前の詳細は未記録

## V1 / V2

- upstream(geo_webview)由来の初期系列。本 CHANGELOG に記録なし
