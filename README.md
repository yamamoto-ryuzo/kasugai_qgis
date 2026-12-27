# kasugai_qgis

QGIS / QField 起動用ランチャー（Rust + AXUM）。v2.0.0 からは Web UI / HTTP API で操作します。スタンドアロン起動時の UI は内蔵 WebView2 ウィンドウに `http://127.0.0.1:8500/` を表示します（要 WebView2 Runtime）。

- ドキュメント・ダウンロード: <https://yamamoto-ryuzo.github.io/kasugai_qgis/docs/>
- 初回インストーラー: [kasugai_qgis-setup.exe](https://yamamoto-ryuzo.github.io/kasugai_qgis/public/kasugai_qgis-setup.exe)
- ライセンス: [GPL-3.0-only](LICENSE)

## 主な機能

- QGIS / QField の Web UI 起動
- プロファイル・プロジェクト・QGIS バージョンの切り替え
- 起動中 QGIS プロセスの一覧・終了
- プロジェクト選択（検出一覧＋「参照…」ボタンで `.qgz`/`.qgs` ファイルを直接指定可）
- ユーザーロール制御（Viewer / Editor / Administrator）
- クラウドドライブ自動割り当て（`drive_mappings`）
- ローカル自動同期（`local_sync`）
- NSIS ベースの自動更新
- QGIS プラグインリポジトリから配布 `profiles/` 内プラグインを自動更新（Web UI で手動確認・結果表示も可能）
- 外部連携可能な AXUM HTTP API（URI 位置引数つき起動でヘッドレス動作）
- 外部 AI 制御用 MCP サーバー（`POST /mcp`。設定・プロファイル/プロジェクト取得、QGIS 起動、汎用 REST ブリッジをツール化）

## 外部 AI 制御

`GET /health` に加えて `POST /mcp` で JSON-RPC 2.0 / MCP の `initialize`・`tools/list`・`tools/call` を提供します。既定は `http://127.0.0.1:8500/mcp` です。主なツールは `qgis_server_info`、`qgis_get_settings`、`qgis_save_settings`、`qgis_list_qgis_versions`、`qgis_list_profiles`、`qgis_list_projects`、`qgis_launch_qgis`、将来の REST 追加に追従する `qgis_rest_request` です。ツール名は `qgis_<操作>` 規約で、旧名（接頭辞なし）での呼び出しも受理します。

`POST /launch` のリクエストでは `keep_server: true` を指定すると、QGIS 起動後もランチャー API を維持できます。MCP の `qgis_launch_qgis` では省略時に `keep_server=true` を補うため、外部 AI は起動後のプロセス確認や後続操作を継続できます。省略時の REST 直接呼び出しは従来通り起動後に自動停止します。

詳細は [ドキュメント](https://yamamoto-ryuzo.github.io/kasugai_qgis/docs/) を参照してください。

# 免責事項

本システムは個人のPCで作成・テストされたものです。  
ご利用によるいかなる損害も責任を負いません。

<p align="center">
  <a href="https://giphy.com/explore/free-gif" target="_blank">
    <img src="https://github.com/yamamoto-ryuzo/QGIS_portable_3x/raw/master/imgs/giphy.gif" width="500" title="avvio QGIS">
  </a>
</p>
