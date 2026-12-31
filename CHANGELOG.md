# Changelog

## [Unreleased]

## [2.10.3] - 2026-12-31

### Changed
- 更新通知を大きなバナーからタイトル右側のコンパクトな「今すぐ更新」ボタンへ変更。更新バージョンと notes はボタンの tooltip / 確認ダイアログへ集約し、「あとで」ボタンを廃止
- 同梱 geo_webview を 6.2.2 → 6.3.0 へ更新。QGIS 起動時・プロジェクト読込時・新規プロジェクト作成時の DEM プリセット自動補完を廃止し、Canvas タブの **DEM / 3D Terrain** グループにある **Add DEM Presets** ボタンから必要時だけ明示登録する方式へ変更。KASC Import 時の既定 DEM 登録と bridge `demPresets(force=True)` は維持。あわせて Canvas Live / KASC Import のチェックボックスを2列化し、グループ余白と空ステータス行を削減
- geo_webview 側の自動補完廃止に伴い、QGIS 子プロセスへの `KASUGAI_QGIS_LAUNCH=1` マーカー注入を廃止
- プロファイル同梱物の更新のため本リリースは full update（update.json `full=true`）

## [2.10.2] - 2026-12-31

### Changed
- 同梱 geo_webview を 6.2.2 へ更新。DEM プリセット自動補完を `projectRead`/`newProjectCreated`/`initializationCompleted` からの遅延1回処理へ変更し、無題かつ空の起動直後 scratch project をスキップして起動対象プロジェクト読込後へ追加するように修正。重複イベントは集約し、既存 DEM/同一 key・URL は再利用。自動追加で起動プロジェクトが dirty のまま残らないよう `QgsProject.blockDirtying` を次のイベントループまで保持
- プロファイル同梱物の更新のため本リリースは full update（update.json `full=true`）

## [2.10.1] - 2026-12-30

### Added
- QGIS 子プロセスへランチャー経由起動を示す `KASUGAI_QGIS_LAUNCH=1` を設定。同梱 geo_webview 側はこのマーカー（旧ランチャーでは `PORTAL_USERROLE`）を検出した場合だけ DEM プリセット自動補完を行い、QGIS 直接起動ではレイヤを自動追加しないように変更

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 6.2.0 → 6.2.1 へ更新。プロファイル同梱物の更新のため本リリースは full update（update.json `full=true`）

## [2.10.0] - 2026-12-30

### Added
- 外部 AI 制御用 MCP サーバー (`POST /mcp`) を追加。`initialize` / `tools/list` / `tools/call`、ランチャー操作ツール、将来の REST 追加に追従する loopback 限定 `rest_request` を提供
- MCP `tools/list` の公開名を `qgis_<操作>` 規約へ統一し、既存の接頭辞なし呼び出しも継続対応
- `POST /launch` に `keep_server` を追加。`true` の場合は QGIS 起動後もランチャー API を維持し、MCP `qgis_launch_qgis` では省略時 `true` を補う
- MCP 実サーバー疎通テスト `scripts/test_mcp.py` を追加

### Changed
- 同梱 geo_custom プロファイルのプラグイン群を更新（フルアップデート）。geo_webview を 6.0.0 → 6.2.0 へ更新し、AI ワークスペース/エンジンランタイムの Export 時即時配置、`index.html` からの AGENTS workspace・canvas-engine 一括後取得、Markdown の UTF-8 charset 配信、Canvas 7.4.7 同梱ランタイムを反映。geo_legend を 2.10.2 → 2.10.3 へ更新し、geo_driver 1.0.9 のドキュメント差分も再同期
- プロファイル同梱物の更新のため本リリースは full update（update.json `full=true`）

## [2.9.16] - 2026-12-25

- 同梱プラグイン geo_webview を **6.0.0** へ更新(フルアップデート) — メジャーバージョンアップ。ローカル完結サーバー付き配布と完全 Web 化の到達版。エクスポート物は同梱 canvas-server.exe(7.4.6)のダブルクリックだけで byte Range 対応ローカルサーバー+WebView2 地図アプリとして動き、「ホスト版CDNで開く」は WebView2 内で直接遷移(LNA 制限なし)

## [2.9.15] - 2026-12-25

- 同梱プラグイン geo_webview を 5.4.4 へ更新(フルアップデート) — サーバレスエクスポートのランチャー「ホスト版CDNで開く」を同一タブ遷移に変更。canvas-server の WebView2 では target=_blank の新規ウィンドウが開けず無反応だった問題を解消し、WebView2 内で CDN エンジンが直接開く。同梱 canvas-server.exe も 7.4.6 へ更新(タイトルバーとコンテンツの完全分離・コンパス等 fixed UI の重なり解消・ドラッグ移動修正・最大化時クリップ補正)

## [2.9.14] - 2026-12-25

- 同梱プラグイン geo_webview を 5.4.3 へ更新(フルアップデート) — QGIS 起動直後からプロジェクトが dirty になり、プロジェクトを開く操作や終了のたびに「現在のプロジェクトを保存しますか?」が毎回出る問題を修正。DEM プリセット自動補完による自動レイヤ追加後、追加前が clean なプロジェクトでは dirty フラグをクリアするようにした。あわせて startup.py の Viewer read-only 適用も同様の dirty 化を起こさないよう修正(変更が必要な場合のみ書き込み+適用後の dirty クリア)

## [2.9.13] - 2026-12-25

- 同梱プラグイン geo_webview を 5.4.2 へ更新(フルアップデート) — エクスポートランチャーの管理者向け明確化(details 折りたたみ+冒頭注記)、ui.config.json による UI カスタマイズ案内と sample 同梱。添付 canvas-server.exe は Canvas 7.4.5 版(フレームレス+カスタムタイトルバー: 戻る/進む/リロード・最小化/最大化/閉じる・ドラッグ移動・端リサイズ、Cesium WebGL 緑画面修正)へ更新。KASUGAI Canvas 7.4.5 の凡例ピン背景修正・プラグインタブ位置統一・ui.config kasc 隣接読み込みを含む

## [2.9.12] - 2026-12-25

- 同梱プラグイン geo_webview を 5.4.1 へ更新(フルアップデート) — エクスポートランチャー index.html の目的別再設計(エクスポートの説明+3系統誘導+エンジンカード)、エンジン未検出ページの刷新(ホスト版エンジンカード+紹介文・canvas-engine.zip ワンクリック配置ボタン)、9言語 i18n 22キー追加。添付 canvas-server.exe は Canvas 7.4.4 版(WebView2 ナビゲーションボタン+`/api/setup-engine` エンジンセットアップ API)へ更新

## [2.9.11] - 2026-12-24

- 同梱プラグイン geo_webview を 5.4.0 へ更新(フルアップデート) — byte Range 対応ミニサーバー canvas-server.exe のエクスポート添付、エクスポートランチャーとドキュメントへの Range 要件明示(9言語)。KASUGAI Canvas 7.4.2(2D 大規模データのビューポートクエリ化・GPKG 空間索引直接走査・Leaflet ラベルハング修正)と組み合わせてサーバレス Web 配信の大規模データ耐性を改善
## [2.9.10] - 2026-12-20

### Changed
- 同梱 geo_custom プロファイルの `geo_webview` を 5.2.11 へ更新（Canvas との直接パス連携・日本語 percent-encoded 相対パスの逆取り込み修正、Live/QGIS 連携機能を反映）。`geo_driver` 1.0.9、QFieldSync v4.24.3 も同梱更新。プロファイル同梱物の更新のため full update（`update.json` `full=true`）

## [2.9.9] - 2026-12-15

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.42.1 → 5.0.0 へ更新（「連携」タブを「Canvas」タブへ再編し Live View / Main View の起動・表示モード(overlay/dock)・CDN 選択(stable/unstable/canvas/custom・参照ボタン付き)を1画面に集約。パネルボタンをツールバーと同じアイコン+表記に統一。CDN 参照ボタンのダイアログ不具合修正、CDN コンボの選択表示修正。ドキュメント全面刷新 — 実機スクリーンショット・ガイド画像・実演動画・必要なシステム節・画像クリック拡大ライトボックス）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.8] - 2026-12-13

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.42.0 → 4.42.1 へ更新（Open Canvas Main View の起動・終了高速化、同一 engine/mode/URL の二重起動防止、親 QGIS 死亡時の埋め込み Canvas 孤児プロセス防止、Live sync の GUI フリーズ解消）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.7] - 2026-12-13

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.40.1 → 4.42.0 へ更新（KASC Import で同名の排他グループと通常グループを別ノードへ復元。QGIS の DEM グループを terrain ソース専用として `terrain:` 行で往復し、既登録 terrain endpoint は重複追加せず再利用。DEM/背景図グループの末尾固定順を含む）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.6] - 2026-12-12

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.40.0 → 4.40.1 へ更新（plugins.qgis.org セキュリティスキャンで 4.40.0 が BLOCKED となった Bandit B110 指摘を inline nosec で解消した修正版。動作変更なし）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.5] - 2026-12-12

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.39.0 → 4.40.0 へ更新（DEM 非含有プロジェクト起動時に非表示の Re:Earth Terrain/地理院 DEM 参照プリセットを自動追加。Open Canvas Main View 埋め込みは `panel=collapsed` でもナビゲーションを方位コンパス＋最小化ボタンの compass-only 表示へ変更）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.4] - 2026-12-12

### Changed
- 同梱 geo_custom プロファイルのプラグイン群を更新: geo_webview 4.36.1 → 4.39.0（Open Canvas Main View: QGISメインキャンバスへ別プロセスのKASUGAI CanvasをWin32埋め込みしメインディスプレイ化。埋め込み中はQGIS 2D描画を停止してCPU抑制、closeで復帰。Canvas本体パネルのみ畳む panel=collapsed 連携、bridge canvasMainView でAI制御可能）、geo_excel 1.10.2 → 1.10.4、geo_legend 2.10.1 → 2.10.2、geo_search 4.5.4 → 4.5.5、geo_userfunc 1.0.12 → 1.0.13。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.3] - 2026-12-03

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.36.0 → 4.36.1 へ更新（Live View の3Dカメラ位置セマンティクスを QGIS 画面中央地表点基準へ統一し、傾斜表示時にブラウザ画面が急に跳ぶ問題を修正。回転時の mpp3857 を実幅算出へ修正、Canvas→QGIS 逆通知の座標分離。静的 WebView/Export は不変更）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.2] - 2026-12-02

### Changed
- 同梱 geo_custom プロファイルの geo_webview を 4.35.3 → 4.36.0 へ更新（通常 WebView/Export と Live View の完全分離により、Live モード未使用時にエクスポート済み WebView が QGIS キャンバスへ追従して画面が勝手に移動する問題を構造的に防止。旧 exported WebView live sync 廃止、follow/qgis_follow カメラ双方向追従の排他化）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.9.1] - 2026-12-02

### Fixed
- 起動時・設定取得時・設定保存時に `current_project` の実在確認を行い、存在しないプロジェクトパスが残らないように修正。無効・未設定の場合はプロジェクト探索パスで見つかった先頭の既存プロジェクトを初期選択とし、1件も存在しない場合は空白で起動する。QGIS 起動時にも指定プロジェクトを再確認し、削除済みファイルが指定されてもデフォルトプロジェクトへフォールバックする

## [2.9.0] - 2026-12-02

### Added
- QGIS プラグインリポジトリから配布プロファイル内プラグインを自動更新する機能を追加。ランチャー起動時に exe 隣接 `profiles/` 内のバンドル済みプラグインをリポジトリ XML と照合し、対象 QGIS バージョンに対応する新しい安定版があれば ZIP を取得して原子的に置き換える。既定24時間間隔、experimental/deprecated は既定対象外。`plugin_repository_sync` / `plugin_repository_sync_interval_hours` / `plugin_repository_allow_experimental` / `plugin_repository_url` で設定可能
- 開発・リリース用に `python run.py --sync-repo-plugins` を追加。`run.py --build` でもリリース EXE 作成後に同じ Rust 同期処理を best-effort で実行する
- Web UI の設定タブに「プラグイン更新を確認」ボタン、最終確認日時、前回同期結果（更新プラグイン・バージョン・エラー）の表示を追加。`GET /api/plugin-repo-sync` で状態、`POST /api/plugin-repo-sync` で強制同期を実行できる
- 同梱プラグインを QGIS プラグインリポジトリ公開版へ更新（qfieldsync v4.24.1、geo_driver 1.0.7、geo_excel 1.10.2、geo_import 2.10.19、geo_userfunc 1.0.12 等）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.8.2] - 2026-11-24

### Changed
- 同梱 geo_custom プロファイルの Harness プラグインを最新へ同期（geo_driver 1.0.5→1.0.6。コード変更なしの再発行版で、旧ID `qgis_live_driver` 残置による QGIS 終了時クラッシュの検証済みリリース）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.8.1] - 2026-11-24

### Fixed
- `cmd.exe /C` 経由の .bat 起動で、空白を含むパス（exe フォルダ配下の ini/startup.py、プロジェクトパス等）があると QGIS が静かに起動失敗する問題を修正。cmd /C は引用符が3個以上あると「先頭と末尾の引用符を剥がす」特殊規則に切り替わるため、Rust の `arg()` 自動クォートでは `"C:\Program Files\..."` が `C:\Program` として解釈されていた。引数を先に組み立ててコマンドライン全体を `"..."` で囲み `raw_arg` で渡す方式に変更し、空白・日本語を含むインストール先（例: OneDrive 配下）からでも確実に起動できるようにした
- 同梱 geo_custom プロファイルの Harness プラグインを最新へ同期（geo_driver 1.0.1→1.0.5・geo_webview 4.26.2→4.35.3・geo_import 2.10.15→2.10.18 他全9プラグイン）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.8.0] - 2026-11-20

### Added
- `GET /api/pick-file` を追加（`rfd` ファイル選択ダイアログ・`.qgs`/`.qgz` フィルタ）。起動タブ「プロジェクト」横の「参照…」ボタンから任意のプロジェクトファイルを選択肢へ挿入して選択可能。一覧外の保存値も選択肢へ復元挿入される

### Changed
- プロジェクト指定を一本化。「プロジェクト直接指定」入力行を廃止し、参照…ボタンによる選択肢挿入に統一
- 起動用 QGIS のフォールバックを簡素化。`executable` 無効・未指定時は `get_available_qgis_versions()` の先頭候補（①レジストリ既定の親 ②ProgramFiles ③OSGeo4W の優先順位）を採用
- システム既定 QGIS を候補一覧の常時先頭に配置（従来は一覧内検出時に位置据置きで、UI 自動選択・フォールバック先頭が既定とは限らなかった）
- docs: `docs/startup.html` の起動フロー図を実装忠実版に再構成。図3-1「QGIS Version 選択肢の作成」と図3-2「外部 POST /launch 時の実行ファイル解決」を新設し、青枠（図3-1 対応）・黄枠（図3-2 対応）の色分けで対応関係を明示

### Removed
- 「最近の起動」機能を撤去。`POST /launch` 時の `launch_history.json` 追記・`GET /api/recent`・起動タブの履歴一覧と `relaunch()`・関連 i18n キー（全10言語）を削除
- i18n キー `label_custom_project` / `tip_custom_project` / `ph_custom_project`（全10言語）を撤去

### Fixed
- `executable` 指定パスの存在チェックを追加。無効・未指定時は検出候補へフォールバックし、候補なし・全 spawn 失敗時は `{ok:false}` を返してサーバー継続（不存在パスを `cmd.exe /C` に渡して静かに失敗する従来のサイレント失敗と、失敗時もサーバーが停止する問題を解消）。UI も失敗応答をエラー表示するよう修正
- `reset_profiles` の `profiles\` 不在時フォールバックを削除。`%APPDATA%\QGIS\QGIS{major}\` 直下のディレクトリを削除対象にしなくなった（`profiles\` 直下のみ削除）
- 同梱 geo_custom プロファイルの Harness プラグインを最新へ同期（geo_driver 1.0.0→1.0.1: unload 時の Qt 破棄済みメニュー操作による access violation 対策 `_qt_dead` ガード追加）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.7.0] - 2026-11-20

### Changed
- 起動履歴の保存上限を 50 件 → 10 件に変更（`LAUNCH_HISTORY_MAX`）
- Web UI: 「最近の起動」は最新1件のみをクリック式一覧に表示し、2件目以降はドロップダウン（選択式）へ移動。選択すると同条件で再起動。言語切替時に一覧・ドロップダウンを再描画するようにした
- 同梱 geo_custom プロファイルの Harness プラグインを最新へ同期（geo_driver 0.16.2→1.0.0・geo_webview 4.22.0→4.26.2・geo_import 2.10.14→2.10.15・geo_legend 2.9.0→2.9.1）。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

## [2.6.0] - 2026-11-18

### Added
- 起動履歴・起動中プロセス管理を追加。`POST /launch` 時にプロファイル×プロジェクト×日時を `launch_history.json`（settings_dir、最大50件）へ追記し、`GET /api/recent` で返却。起動タブの「最近の起動」一覧はクリックで同条件再起動
- `GET /api/processes` を追加。`--profile` 引数を持つ QGIS プロセス（= 本ランチャー経由起動）を PID・プロファイル・経過秒つきで列挙し、起動タブへ一覧表示。`POST /api/processes/:pid/kill` で終了可能（taskkill /T /F。`--profile` 帰属を再検証し無関係プロセスや PID 再利用の誤終了を防止）
- Web UI: 起動タブに「プロジェクト直接指定」入力欄を追加。`.qgz/.qgs` パスを直接書けばドロップダウン選択より優先して起動
- Web UI: 各要素にホバー時のポップアップ説明（ツールチップ）を追加。`i18n.js` に `data-i18n-title` 属性による title 属性の翻訳機能を追加し、全タブ・フォーム・ボタン（動的生成される drive_mappings パネル・path_aliases 行を含む）に説明文を設定
- Web UI: フォルダパス入力欄に「参照…」ボタンを追加し、`GET /api/pick-folder`（`rfd` によるネイティブのフォルダ選択ダイアログ）でフォルダを選択可能に。対象は sync_src / sync_dst / local_cache / robocopy_src / project_root / パスエイリアス
- Web UI: `GET /api/drive-letters` を追加し、drive_mappings の `drive` を未使用ドライブレターのドロップダウンで選択可能に（設定済みレターは使用中でも候補に残る）
- Web UI: ヘッダー右上に「ヘルプ」リンクを追加し、`GET /api/open-docs` でドキュメントサイト（GitHub Pages）を既定ブラウザで開けるようにした
- Web UI: path_aliases サブタブに用途説明（名前付きパス置換・BOX 既定値・環境変数可）を追加
- パスエイリアス画面を「クラウドパス」ステータスページに変更。BOX Drive / OneDrive（個人・法人）/ Google Drive for Desktop / SharePoint（ライブラリ）の準備手順・エイリアス基準・この PC で検出された実際の解決結果を `GET /api/cloud-paths` で表示（ユーザー編集 UI は廃止、path_aliases は生 JSON でのみ編集）
- `resolve_path` の組み込みエイリアスを拡張（既存の BOX に加え ONEDRIVE=%OneDrive%、ONEDRIVECOMMERCIAL=%OneDriveCommercial%、GDRIVE=検出した Google ドライブのマイドライブ）。path_aliases の同名定義で上書き可能
- Web UI: local_sync サブタブに起動時ミラー同期の仕組みを説明する注記を追加し、各フィールドラベル・ツールチップを実態に即した文言に修正。sync_src / sync_dst が空白の場合 project_root を使うことをプレースホルダで明示。推奨利用方法（同期先をドライブ割当して QGIS の参照先にすると誤編集も次回起動でリセットされる）を注記と docs/local-sync.html に明記

### Changed
- local_sync: バージョン判定による差分同期を廃止し、汎用のフォルダミラー（SYNC_SRC → SYNC_DST を robocopy /MIR、EXCLUDE_DIRS で除外）に簡素化。`qfield_version` / `qgis_version` / `portable_profile_version` の設定キーと `qgislocalsync.config` の `QFIELD_VERSION` / `QGIS_VERSION` / `PORTABLE_PROFILE_VERSION` は廃止（解釈されなくなる）。QField*/QGIS*/portable_profile の特別扱いと LOCAL_QFIELD_VERSION / LOCAL_QGIS_VERSION / portable.ver の読み書き、kasugai_qgis_version による自己更新判定を削除。Web UI からもバージョン入力欄を撤去
- Web UI: 未翻訳だった要素を i18n 化。詳細設定タブの各フィールドラベルと起動タブのロール選択肢（Viewer / Editor / Administrator）を10言語辞書に登録
- Web UI: 表示文言の規約を統一。ナビゲーション（タブ・サブタブ）とフィールドラベルは自然な訳文のみを表示し、JSON キー名はツールチップ先頭の `key:` 表記で確認できるようにした
- Web UI: `mode`（subst / sync / mount）をドロップダウン化し、`read_only` は mount 選択時のみ有効（他モードではグレーアウト）に変更。drive_mappings パネル内に subst 系と rclone 系フィールドの区切り線を追加
- Web UI: path_aliases が空のとき空の入力行を1つ表示するように変更
- 同梱 geo_custom プロファイルの Harness プラグインを最新へ同期（geo_webview 4.22.0=canvas_data/ 統一・geo_driver 0.16.2・geo_search 4.5.2・geo_legend 2.9.0・geo_report 2.10.0・geo_excel 1.10.0・geo_import 2.10.14・geo_userfunc 1.0.9）。geo_launcher 1.1.2 を同梱プラグインへ新規追加。プロファイル同梱物の変更のため本リリースは full update（update.json `full=true`）

### Fixed
- Web UI: drive 未入力のパネルでモード等を変更すると入力中の値が初期化される問題を、下書き（driveDrafts）として保持するよう修正

### Removed
- Web UI: クラウドパス ステータスページから SharePoint（ライブラリ）の項目を削除。`GET /api/cloud-paths` の providers から sharepoint を外し、検出関数 `detect_sharepoint_folders` と i18n キー `cloud_name_sharepoint` / `cloud_prep_sharepoint`（全10言語）を撤去。docs/drive-mappings.html の SharePoint 行も削除。SharePoint 同期フォルダを参照したい場合は従来どおり `path_aliases` に任意名で定義すればよい

## [2.5.5] - 2026-11-13

### Fixed
- 配布プロファイルのシード元を exe 直下の `profiles/` に固定。これまで `resolved_settings_dir`（実効 `qgis_settings.json` の所在）の `profiles/` を使っていたため、`project_root` が共有ドライブ上にあり `qgis_settings.json` を含む環境では `project_root\profiles` が配布元となり、インストーラーで更新した `$INSTDIR\profiles` が `%APPDATA%` へ反映されなかった。起動時シード・バンドルプラグイン同期・「プロファイル強制更新」(reset) のすべてで exe 直下を正本とするよう修正し、解決した配布元パスを起動ログに出力するようにした

## [2.5.4] - 2026-11-13

### Added
- 起動時に配布バンドル同梱プラグインをインストール済みプロファイルへバージョン同期する機能を追加。`profiles/<QGIS*>/profiles/<name>/python/plugins/<id>` の `metadata.txt` バージョンを比較し、バンドル版が新しい場合のみそのプラグインをミラー上書き（削除→再コピー）する。junction/symlink 配置（ハーネス開発モード）は外部管理のため対象外。あわせて `[PythonPlugins]` に有効化キーが無いプラグインを `=true` で追記する（既存の `=false` は尊重）
- `run.py --bump X.Y.Z --full-update` オプションを追加。`update.json` の `full=true` を設定し、既存インストールが差分 EXE ではなく全体インストーラー（プロファイル等のデータ込み）を取得するようにする。`download/` 配下を更新したリリースで指定する

### Changed
- 全体インストーラーが `$INSTDIR\profiles` を配置する前に旧バンドルを削除するように変更（配布物から消えたファイルが残存しない）

## [2.5.3] - 2026-11-13

### Changed
- 配布プロファイル（`download/profiles/QGIS4/profiles/geo_custom`）を現行プロファイルへ更新。qfieldsync・Qgis2threejs を新規同梱し、QGIS4.ini のプラグイン有効フラグを更新（geo_driver/geo_excel/geo_userfunc が新規インストール時から有効になる）

## [2.5.2] - 2026-11-13

### Fixed
- プロジェクト選択が空になる問題を修正。`project_root` が `Q:\` 等のドライブルートの場合 `/projects` が `Q:\\dir\file.qgs` のような二重区切りパスを返し、保存済み `current_project`（`Q:\dir\file.qgs`）と文字列が一致せず復元に失敗していた。`/projects` の返却パスを `components()` で正規化し、あわせて保存値が選択肢に一致しない/未設定の場合は先頭候補を自動選択するようにした

## [2.5.1] - 2026-11-13

### Changed
- `POST /launch` 実行時に起動選択（プロファイル・ロール・QGIS 実行ファイル・プロジェクト）を `qgis_settings.json` へ自動保存するようにした。従来は「起動設定を保存」ボタンを押した場合のみ `current_project` が記録されていたため、次回起動時にプロジェクト選択が毎回空になっていた。起動に成功した時点の選択が次回起動の初期値になる

## [2.5.0] - 2026-11-13

### Fixed
- Web UI: `i18n.js` の読み込みに失敗した場合（サーバー再起動直後にキャッシュのページが描画された場合等）に初期化スクリプト全体が停止し、言語セレクタを含む全ドロップダウンが空になる問題を修正。`i18n.js` 未読込時は `/health` の復旧を待ってページを自動リロードし、初期データ読み込み（`initI18n` + `reloadAll`）も最大30回リトライするようにした
- 配布設定 `download/qgis_settings.json` の `current_project` が表示用文字列になっていたのを実パスに修正

### Changed
- GUI 起動時のサーバー起動待ちを `GET /health` ポーリング（最大60秒）から mpsc チャネルによる bind 完了通知（最大90秒）へ変更。同一プロセス内のスレッド間起動なのに HTTP ポーリングしていた冗長さを解消し、ポート奪取リトライ込みの待ち時間にも余裕を持たせた
- GUI 表示を WebView2 専用に変更し、既定ブラウザへのフォールバックを廃止（`opener` 依存・WebView2 Runtime 検出ロジックを削除。Runtime 非搭載時はエラーメッセージを出して終了）
- WebView2 ウィンドウを 1200×850 から 800×850 に縮小（コンテンツの max-width:720px に合わせ、右側の余白を解消）
- `copy_profiles_at_startup` を簡素化: インストール済み QGIS のバージョン検出と `profiles\QGIS{major}\` ソース解決を廃止し、起動フォルダの `profiles\` 直下を `%APPDATA%\QGIS\` へそのままコピーする方式に変更（`profiles\QGIS4\` → `%APPDATA%\QGIS\QGIS4\`）。`startup.py` 掃除の走査先を `<ver>\profiles\<name>\python\startup.py`（QGIS が実際に読む階層）に修正
- ドキュメントを `index.md` から `docs/` 配下の静的サイトへ移行（左サイドバーナビ + ページ分割 + Mermaid 起動フロー図）。ルート `index.html` は `docs/` へのリダイレクトに変更

### Added
- `LICENSE`（GPL-3.0）と `THIRD_PARTY_LICENSES.md`（依存・同梱ソフトウェアのライセンス一覧。商用利用可否の整理を含む）を追加

### Fixed
- 配布プロファイルのコピー元を `project_root` 基準から `resolved_settings_dir`（実効 `qgis_settings.json` のあるディレクトリ＝インストール先）へ統一。`project_root` をプロジェクト用ドライブ等の別ディレクトリに設定している環境で `<project_root>\profiles` が見つからずシードがスキップされ、`--profile` が空の新規プロファイルを指していた問題を修正（`GET /profiles` の列挙元と一致させた）。`POST /reset` の再コピー元も同様に統一

### Removed
- CLI モード（`--cli`）を廃止。CLI 起動専用だった `--profile` / `--qgis-executable` / `--dev` 引数もあわせて削除し、QGIS の起動は Web UI / HTTP API（`POST /launch`）経路に統一
- ヘッドレス API サーバーモード専用の `--server` 引数を廃止。通常起動は常に WebView2 ウィンドウを開き、ヘッドレス起動は URI 位置引数に統一
- `kasugai-qgis:` カスタムプロトコル（HKCU レジストリ登録・「停止後に残ったブラウザタブからの再起動」経路）を廃止。Web UI の「ランチャーを再起動」ボタンとプロトコル遷移・`/health` ポーリング復帰ロジックも削除。外部からの起動は呼び出し側が `qgis_launcher.exe <URI>` を spawn する方式に統一（URI 位置引数はヘッドレス化トリガーとして存続）
- デバッグ用の `--list-qgis` 引数を廃止（検出一覧は Web UI / `GET /qgis` で確認可能）
- `--open-browser` 引数を廃止（GUI 起動が既定動作のため no-op 化していた。インストーラーのショートカット・完了ページ・更新後再起動からも除去）
- QGIS Live Harness 連携の開発モード（`dev_mode` 設定・起動タブの「開発モード」チェックボックス・`WEBENGINE_*` 環境変数注入）と `GET /live-sessions`（稼働セッション表示）を廃止。harness 連携は手動で環境変数を設定して行う運用とする

## [2.3.0] - 2026-10-22

### Changed
- スタンドアロン起動時の UI 表示を既定ブラウザ（`opener`）から内蔵 WebView2 ウィンドウ（wry/tao）へ変更。既定ブラウザの関連付けに依存せず確実に起動し、ウィンドウを閉じるとサーバーごと終了する。WebView2 Runtime 非搭載環境のみ従来通り既定ブラウザへフォールバック
- 引数なし起動でも UI ウィンドウが開くようにした（従来はサーバーのみ起動して何も表示されなかった）
- `kasugai-qgis:` プロトコル経由の起動は従来通りヘッドレス（ウィンドウを開かない）。残ったタブ・KASUGAI 埋め込みペインが自ら `/health` をポーリングして復帰する方式を維持

### Added
- QGIS Live Harness 連携の開発モード（`dev_mode` 設定 / 起動タブの「開発モード」チェックボックス / CLI `--dev`）。QGIS 起動時に `QTWEBENGINE_REMOTE_DEBUGGING`・`QTWEBENGINE_CHROMIUM_FLAGS`・`WEBENGINE_AUTOOPEN`・`WEBENGINE_LIVE_DIR`・`WEBENGINE_LOG_PATH` を注入し、junction 配置（dev モード）確定時のみ `WEBENGINE_DEV_SRC` も立てる。harness ルートは `KASUGAI_HARNESS_DIR` または exe 祖先の `qgis-plugin/geo_driver/metadata.txt` から検出
- `GET /live-sessions`：`~/.qgis-live` レジストリから稼働中の geo_driver セッションを返し、起動タブに稼働中 PID を表示（i18n キー `label_dev_mode` / `live_session_active` / `live_session_none` を全10言語に追加）
- `scripts/sync_bundle_plugins.py`：`<harness>/qgis-plugin/kasugai_qgis` 配置時、同梱プラグイン（geo_search・geo_webview・geo_report・geo_import・QGIS-legendView-main）を repo 側の正本へミラー同期。`run.py --build` に統合、`--sync-plugins` で単独実行も可

### Changed
- `download/profiles` 同梱の repo 管理プラグインを repo 側の最新へ更新（geo_search 3.3.2→4.4.0、geo_webview 3.10.3→3.17.0、geo_report 2.2.6→2.9.0、geo_import V2.3.45→2.10.0、QGIS-legendView-main 2.0.16→2.6.1）

### Fixed
- `--cli` 起動時に配布プロファイルのコピー（`copy_profiles_at_startup`）が実行されず、未シード環境で `--profile` が空プロファイルを指していた問題を修正
- `GET /profiles` が配布側 `profiles/QGIS{major}` バージョン別コンテナや空ディレクトリをプロファイル名として誤列挙していた問題を修正（`QGIS{major}/profiles/` 内を実プロファイルとして列挙）
- `GET /live-sessions` で dead セッションの stale レジストリ（`~/.qgis-live/*.json`）を自動削除するようにした（起動直後120秒以内のファイルは誤削除防止のため保持）

## [2.2.1] - 2026-10-07

### Changed
- 「Axum サーバーを停止」ボタンを赤色に変更し、誤操作しにくい見た目にした
- サーバー停止の確認ダイアログに「停止するとこの画面は操作できなくなる」旨を追記（全10言語）
- サーバー停止後の案内画面を「再起動するか閉じるか」の選択肢が分かる文言に更新（全10言語）

## [2.2.0] - 2026-10-06

### Added
- カスタムプロトコル `kasugai-qgis:` を HKCU に自己登録し、サーバー停止後に残ったブラウザタブからランチャーを再起動できるようにした
  - サーバー未接続時に「ランチャーを再起動」ボタンを表示し、起動後は `/health` をポーリングしてタブを自動リロード
  - プロトコル URI は `Args` の位置引数 `uri` で受け取り、トリガーとしてのみ使用
- サーバー停止後にタブを `window.close()` で閉じる試行を追加。ブラウザにブロックされた場合は「このタブは閉じて構いません」の案内画面へ置き換え（QGIS 起動後 / サーバー停止ボタン / 更新適用の3経路）

### Changed
- サーバー未接続時のエラーメッセージを生の `Failed to fetch` から分かりやすい案内文へ変更（i18n キー `status_server_unreachable` を全10言語に追加）

### Fixed
- `qgis_settings.json` の `QgisSettings` への変換失敗がサイレントにデフォルト値へフォールバックしていた問題を修正し、ファイルパスと理由を stderr に出力するようにした

## [2.1.0] - 2026-10-06

### Added
- Web UI の多言語対応（i18n）を導入
  - `public/i18n.js` と 10 言語の辞書（en 正本 / ja, zh, zh-tw, ko, es, fr, de, pt, ru）
  - タブバーに言語切替セレクタを追加（localStorage で永続化、初期値はブラウザ言語から検出）
- AGENTS.md を追加（作業ルール・テスト手順・言語方針）

### Changed
- 起動タブのフィールド順を プロジェクト→プロジェクトファイルバージョン→QGIS バージョン に変更
- プロジェクトのバージョンに一致する QGIS が無い場合、メッセージを出してシステム既定（.qgs 関連付け）へフォールバックする旨を明示

### Fixed
- QGIS バージョンが未選択になる問題を修正（レジストリ取得の 8.3 短縮パスを正規化し、設定値が選択肢に一致しない場合は先頭を選択）
- `GET /update` が tokio パニックで空応答になる問題を修正（`check_nsis_update` を `spawn_blocking` へ移動）

## [2.0.5] - 2026-10-06

### Changed
- QGIS 起動後（`POST /launch`）にランチャーサーバーを自動停止するように変更
- Web UI の起動時メッセージをサーバー自動停止の案内に更新

## [2.0.2] - 2026-07-29

### Added
- EXE アイコン埋め込み（`build.rs`）
- ファビコン配信用エンドポイント
- ブラウザ自動起動機能
- 多重起動防止機能

### Changed
- Windows サブシステム化
- インストーラー・ショートカットを AGENTS.md 仕様に合わせて整備
  - ショートカットに `--open-browser` オプションを付与
  - `RequestExecutionLevel` を `admin` に修正
- `update.json` を 2.0.2 に更新

## [2.0.1] - 2026-07-29

### Removed
- QGIS3 プロファイルサポートを削除
  - `download/profiles/QGIS4/profiles/geo_custom/QGIS/QGIS3.ini` を廃止

### Changed
- QGIS バージョン自動検出と QGIS4 プロファイル配信を一本化
- Web UI (`public/index.html`) を QGIS4 仕様に更新
- `index.md` ドキュメントを 2.0.1 仕様に更新
- `update.json` のバージョンを 2.0.1 に更新

## [2.0.0] - 2026-07-29

### Added
- AXUM ベースの HTTP API サーバー機能を追加
  - `GET /` — 操作 UI (`public/index.html`) を返す
  - `GET /health` — 生存確認
  - `GET /settings` / `POST /settings` — 設定読み書き
  - `GET /profiles` / `GET /projects` / `GET /qgis` — 選択候補一覧
  - `POST /launch` — QGIS 起動
  - `POST /reset` — プロファイル初期化
  - `GET /project-version` — プロジェクトファイルの QGIS バージョン取得
  - `GET /update` / `POST /update/apply` — 手動更新確認・適用
  - `GET /api/v1/server/info` — サーバー情報取得
  - `POST /api/v1/server/stop` — サーバー停止
- ブラウザベースの操作 UI (`public/index.html`)
  - タブ形式：起動 / 探索パス / 詳細設定 / 設定
  - プロファイル・QGIS バージョン・プロジェクトのドロップダウン選択
  - 生 JSON エディタによる `qgis_settings.json` 直接編集
  - `project_root` と API 待ち受けポートの編集・保存
  - サーバー停止ボタン
- 新しい CLI 引数 `--server` / `--port`（Tauri サイドカー対応）

### Changed
- API サーバーモードは `--server` オプションで有効化。未指定時は QGIS を通常起動する
- 待ち受けポートのデフォルトを 8500 に統一し、`qgis_settings.json` の `api_server_port` も参照
- `project_root` 解決時、対象フォルダ内に `qgis_settings.json` があれば再読み込み
- `reset_profiles` およびローカル自動同期の対象ディレクトリを `project_root` に統一

### Removed
- FLTK ベースの GUI を削除
- `fltk` 依存と `gui` feature を削除

## [1.4.1] - 2026-07-25

### Changed
- バージョンを 1.4.1 に更新

## [1.4.0] - 2026-07-25

### Added
- NSIS ベースの自動更新機能を追加
  - `qgis_settings.json` に `update_url` と `update_check` を設定することで、起動時にリモートの `update.json` を確認
  - 新しいバージョンがあれば NSIS インストーラーをダウンロードして実行し、自身を更新
  - 更新後は新しいプロセスを起動して終了する
- GitHub Pages 用の標準更新 URL を設定
  - `update_url`: `https://yamamoto-ryuzo.github.io/kasugai_qgis/update.json`
- `installer/setup.nsi`: 本体 `qgis_launcher.exe` のみを更新する軽量 NSIS インストーラースクリプト
- `installer/build.bat`: NSIS インストーラー生成バッチ
- `update.json`: GitHub Pages 配信用更新情報ファイル
- `download/kasugai_qgis_1.4.0_x64-setup.exe`: 初版リリース用 NSIS インストーラー

### Changed
- `download/qgis_settings.json` の例に `update_url` と `update_check` を追加

---

## [1.x.x] 以前

- QGIS / QField 起動ランチャー機能
- プロファイル・プロジェクト・QGIS バージョン選択 GUI
- ユーザーロール制御（Viewer / Editor / Administrator）
- クラウドドライブ自動割り当て（`drive_mappings`）
- ローカル自動同期（`local_sync` / `qgislocalsync.config`）
