# AGENTS.md

AI エージェントがこのリポジトリで作業する際のルール。

## プロジェクト概要

- Rust (Axum) 製の QGIS ランチャー。HTTP API サーバー（既定ポート 8500）と Web UI を提供する
- Web UI は `public/index.html`。`include_str!` で EXE に埋め込まれるため、UI 変更の反映には再ビルドが必要
- GUI 起動（引数なし）では axum をバックグラウンドスレッドで立て、メインスレッドの wry/tao イベントループで WebView2 ウィンドウに `http://127.0.0.1:<port>/` を表示する。URI 位置引数を渡すとヘッドレス（外部プロセス連携用）。GUI 表示は WebView2 専用で、Runtime 非搭載時はエラー終了
- バージョンは `Cargo.toml` が唯一の正。`run.py` が `setup.nsi` / `update.json` / `qgis_settings.json` に自動同期する

## QGIS Live Harness 連携

- `scripts/sync_bundle_plugins.py` が `qgis-plugin/<id>` を正本として `download/profiles/*/profiles/*/python/plugins/<id>` の同梱プラグインをミラー同期する（`run.py --build` でも自動実行、`run.py --sync-plugins` で単独実行）。正本は `KASUGAI_HARNESS_DIR` → 兄弟リポジトリ `../qgis_live_harness/qgis-plugin` の順で解決する。バンドル側に既存のプラグインのみが対象で、サードパーティ製は触らない

## QGIS プラグインリポジトリ連携

- Rust 本体が起動時に exe 隣接の `profiles/` 内プラグインを QGIS プラグインリポジトリと照合し、新しい安定版があれば ZIP をダウンロードして置き換える。既定では 24 時間間隔。対象は既にバンドルされているプラグインのみで、experimental / deprecated は除外する
- 設定は `qgis_settings.json` の `plugin_repository_sync`（既定 true）、`plugin_repository_sync_interval_hours`、`plugin_repository_allow_experimental`、`plugin_repository_url` で行う
- `download/profiles` だけを同期するときは `python run.py --sync-repo-plugins` を使う。同期ロジックは Rust 本体にあり、Python は `qgis_launcher --sync-profile-plugins-only --sync-profile-plugins-dir <download/profiles>` を呼び出すだけである
- Web UI の「設定」タブには手動同期ボタンと前回結果表示がある。API は `GET /api/plugin-repo-sync`（状態）と `POST /api/plugin-repo-sync`（強制同期）。最終結果は `%LOCALAPPDATA%\kasugai_qgis\plugin_repo_sync_state.json` に保存される
- `run.py --build` ではリリース EXE 作成後に同じ Rust 同期を best-effort で実行する。ネットワーク不通時は警告を出して既存 `download/profiles` でビルドを続行する

## ビルド・実行

- 型チェック: `cargo check`
- 開発実行（ヘッドレス起動 + ブラウザ自動オープン）: `python run.py`
- リリース一式ビルド: `python run.py --build`
- バージョンアップ + リリースビルド: `python run.py --bump X.Y.Z`
- git タグ作成: `python run.py --tag`

## テスト

- **Web UI の動作確認は必ず Playwright で行うこと**
  - `python run.py`（または `cargo run`）でサーバーを起動し、`http://127.0.0.1:8500/` に対して Playwright でブラウザ操作・検証を行う
  - 確認対象の例: タブ切り替え、各フォームの表示順・初期値、起動/保存ボタンの挙動、ステータス表示
  - 目視やスクリーンショット貼り付けだけで完了とせず、Playwright による操作で実際の挙動を検証する
- API 単体の確認は `curl` 等で `/health`, `/settings`, `/launch` などを叩いてもよいが、UI に関わる変更は Playwright での確認を必須とする
- 注意: `POST /launch` を `keep_server` 省略で実行するとサーバーは QGIS 起動後に自動停止する（v2.0.5 以降）。外部 AI 継続制御が必要な場合は `keep_server: true` を指定する。テスト時はサーバーの再起動が必要になる場合がある

## 言語方針

- **リポジトリの基本言語は日本語**とする。ドキュメント・コードコメント・`public/index.html` のリテラルテキスト（`data-i18n` 適用前の初期表示）は日本語で記述する
- **アプリの翻訳（i18n）の基準言語は英語**とする。`public/i18n/en.json` がフォールバック辞書であり、`t()` はキー未登録時に en の値を返す
- 新しい翻訳キーを追加するときは `en.json` を正本として先に追加し、全言語の辞書（`public/i18n/*.json`）でキー数を一致させる
- 対応言語は `public/i18n.js` の `SUPPORTED_LANGUAGES` で管理。言語追加は同配列と辞書ファイルの追加に加え、`src/main.rs` の `/i18n/<lang>.json` 配信ルートの登録が必要（辞書は `include_str!` で EXE に埋め込まれる）
- UI に文言を追加するときは `data-i18n` / `data-i18n-ph` / `data-i18n-args` 属性、または JS 内で `t('key', {params})` を使う。動的生成要素は描画後に `applyI18n()` を呼ぶ（`renderRawForm()` 内で実施済み）

## リリース手順

1. `python run.py --bump X.Y.Z` でバージョン更新 + ビルド一式生成（整合性チェックまで自動実行）
   - 「リリース」はバージョンアップを必ず含む。git タグは必須ではない
   - `download/` 配下（プロファイル・ini・ProjectFiles 等のデータ同梱物）を変更した場合は `python run.py --bump X.Y.Z --full-update` を使う。`update.json` の `full=true` により既存インストールが差分 EXE ではなく全体インストーラーを取得する。非指定時は `full=false` に戻る
2. `CHANGELOG.md` に変更内容を追記。**`README.md` の機能一覧・バージョン記述なども変更があれば必ず更新する**
3. コミット後、`python run.py --tag` でタグ作成 → `git push origin main --follow-tags` → GitHub Pages ビルドのトリガー → リモート `update.json` のバージョン確認まで自動実行する
   - push 済みでタグが不要な場合は `python run.py --publish` で push + Pages デプロイ確認のみ実行できる
   - Pages 反映に数分かかることがあるが、未反映のままではクライアント側の更新チェックが「更新なし」を返すため、確認が取れるまでこのコマンドを完了としない
