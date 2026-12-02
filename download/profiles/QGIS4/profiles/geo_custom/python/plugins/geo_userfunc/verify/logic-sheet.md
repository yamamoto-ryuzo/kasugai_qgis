# geo_userfunc — 完全ロジックシート

- 種別: qgis_plugin / バージョン: 1.0.12
- 生成: 2026-12-01T22:31:12+09:00 / 機能数: 55

## トポロジ

```mermaid
flowchart LR
  subgraph ENTRY["操作入口"]
    UI["メニュー/ダイアログ"]
    AI["AI/bridge_call"]
  end
  subgraph LOGIC["実装"]
    entry_point___init___py_classFactory["classFactory<br/><i>entry_point</i>"]
    action_GeoUserfuncBridge_run["run<br/><i>action</i>"]
    action_MacroRegistry_run["run<br/><i>action</i>"]
    action_plugin_initGui["initGui<br/><i>action</i>"]
    action_plugin_unload["unload<br/><i>action</i>"]
    dialog_GeoUserfuncManagerDialog["GeoUserfuncManagerDialog<br/><i>dialog</i>"]
    dialog__FunctionEditDialog["_FunctionEditDialog<br/><i>dialog</i>"]
    ui_GeoUserfuncManagerDialog__on_item_changed["_on_item_changed<br/><i>ui_control</i>"]
    ui_MacroRegistry_on_changed["on_changed<br/><i>ui_control</i>"]
    bridge_addSource["addSource<br/><i>bridge_method</i>"]
    bridge_deleteFunction["deleteFunction<br/><i>bridge_method</i>"]
    bridge_dependencies["dependencies<br/><i>bridge_method</i>"]
    bridge_evalExpression["evalExpression<br/><i>bridge_method</i>"]
    bridge_expansions["expansions<br/><i>bridge_method</i>"]
    bridge_fetchFromUrl["fetchFromUrl<br/><i>bridge_method</i>"]
    bridge_history["history<br/><i>bridge_method</i>"]
    bridge_listFunctions["listFunctions<br/><i>bridge_method</i>"]
    bridge_listMacros["listMacros<br/><i>bridge_method</i>"]
    bridge_listSources["listSources<br/><i>bridge_method</i>"]
    bridge_openLibraryDir["openLibraryDir<br/><i>bridge_method</i>"]
    bridge_openManager["openManager<br/><i>bridge_method</i>"]
    bridge_pluginInfo["pluginInfo<br/><i>bridge_method</i>"]
    bridge_readFunction["readFunction<br/><i>bridge_method</i>"]
    bridge_reload["reload<br/><i>bridge_method</i>"]
    bridge_removeSource["removeSource<br/><i>bridge_method</i>"]
    bridge_run["run<br/><i>bridge_method</i>"]
    bridge_saveFunction["saveFunction<br/><i>bridge_method</i>"]
    bridge_setEnabled["setEnabled<br/><i>bridge_method</i>"]
    bridge_status["status<br/><i>bridge_method</i>"]
    bridge_testFunction["testFunction<br/><i>bridge_method</i>"]
    bridge_updateFromUpstream["updateFromUpstream<br/><i>bridge_method</i>"]
    integration_bridge_py_488["QDesktopServices.openUrl<br/><i>integration</i>"]
    integration_bridge_py_711["QDesktopServices.openUrl<br/><i>integration</i>"]
    integration_manager_dialog_py_251["QDesktopServices.openUrl<br/><i>integration</i>"]
    integration_manager_dialog_py_291["QDesktopServices.openUrl<br/><i>integration</i>"]
    ai_bridge_route["bridge_call経由全到達<br/><i>ai_integration</i>"]
    ai_catalog["describe_plugins登録<br/><i>ai_integration</i>"]
    ai_pluginInfo["pluginInfo自己記述<br/><i>ai_integration</i>"]
    logic_fn___init___py_classFactory["classFactory<br/><i>logic_fn</i>"]
    logic_fn_deps_py_extract_plugin_deps["extract_plugin_deps<br/><i>logic_fn</i>"]
    logic_fn_functions_line_width_py_line_width["line_width<br/><i>logic_fn</i>"]
    logic_fn_functions_user_functions_py_closeProject["closeProject<br/><i>logic_fn</i>"]
    logic_fn_functions_user_functions_py_han2zen["han2zen<br/><i>logic_fn</i>"]
    logic_fn_functions_user_functions_py_openProject["openProject<br/><i>logic_fn</i>"]
    logic_fn_functions_user_functions_py_saveProject["saveProject<br/><i>logic_fn</i>"]
    logic_fn_functions_user_functions_py_zen2han["zen2han<br/><i>logic_fn</i>"]
    logic_fn_history_py_append_record["append_record<br/><i>logic_fn</i>"]
    logic_fn_history_py_read_history["read_history<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_catalog["catalog<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_install_translator["install_translator<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_lang_code["lang_code<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_lookup["lookup<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_translate_text["translate_text<br/><i>logic_fn</i>"]
    logic_fn_library_py_analyze_source["analyze_source<br/><i>logic_fn</i>"]
    logic_fn_library_py_library_dir["library_dir<br/><i>logic_fn</i>"]
  end
  AI --> bridge_addSource & bridge_deleteFunction & bridge_dependencies & bridge_evalExpression & bridge_expansions & bridge_fetchFromUrl & bridge_history & bridge_listFunctions …
  UI --> action_GeoUserfuncBridge_run & action_MacroRegistry_run & action_plugin_initGui & action_plugin_unload & dialog_GeoUserfuncManagerDialog & dialog__FunctionEditDialog & ui_GeoUserfuncManagerDialog__on_item_changed & ui_MacroRegistry_on_changed
  LOGIC --> QGIS["QGIS API / iface / QgsProject"]
  LOGIC --> EXT["外部連携(HTTP/subprocess/ファイル)"]
```

## 機能別ロジック

### entry_point.__init__.py:classFactory — classFactory

- kind: `entry_point` / source: `__init__.py:5`
- signature: `classFactory(iface)`
- 要約: 
- needs_runtime=False / standalone_ok=True

```mermaid
flowchart LR
  E_entry_point___init___py_classFactory["QGIS起動"] --> H_entry_point___init___py_classFactory["classFactory"]
  H_entry_point___init___py_classFactory --> OUT["結果"]
```

- 検証: 単独=import→呼出→戻り値assert / 連携=pyeval で属性実在+必要なら呼出
- 結果: **pass** 2026-12-01T21:52:10+09:00 — standalone経路のみ(要runtime依存無し)

### action.GeoUserfuncBridge.run — run

- kind: `action` / source: `bridge.py:383`
- signature: `run(name, layer_id=None, feature_id=None, args=None, confirm=False)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_GeoUserfuncBridge_run["メニュー/ツールバー"] --> H_action_GeoUserfuncBridge_run["run"]
  H_action_GeoUserfuncBridge_run --> R_action_GeoUserfuncBridge_run["QGIS/ランタイムAPI"]
  R_action_GeoUserfuncBridge_run --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### action.MacroRegistry.run — run

- kind: `action` / source: `registry.py:93`
- signature: `run(macro_id, context)`
- 要約: 登録マクロを実行して結果をdictで返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_MacroRegistry_run["メニュー/ツールバー"] --> H_action_MacroRegistry_run["run"]
  H_action_MacroRegistry_run --> R_action_MacroRegistry_run["QGIS/ランタイムAPI"]
  R_action_MacroRegistry_run --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### action.plugin.initGui — initGui

- kind: `action` / source: `plugin.py:127`
- signature: `initGui()`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_plugin_initGui["メニュー/ツールバー"] --> H_action_plugin_initGui["initGui"]
  H_action_plugin_initGui --> R_action_plugin_initGui["QGIS/ランタイムAPI"]
  R_action_plugin_initGui --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### action.plugin.unload — unload

- kind: `action` / source: `plugin.py:151`
- signature: `unload()`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_plugin_unload["メニュー/ツールバー"] --> H_action_plugin_unload["unload"]
  H_action_plugin_unload --> R_action_plugin_unload["QGIS/ランタイムAPI"]
  R_action_plugin_unload --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### dialog.GeoUserfuncManagerDialog — GeoUserfuncManagerDialog

- kind: `dialog` / source: `manager_dialog.py:84`
- signature: `GeoUserfuncManagerDialog`
- 要約: ユーザー関数ライブラリの管理ダイアログ。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_dialog_GeoUserfuncManagerDialog["UI操作"] --> H_dialog_GeoUserfuncManagerDialog["GeoUserfuncManagerDialog"]
  H_dialog_GeoUserfuncManagerDialog --> R_dialog_GeoUserfuncManagerDialog["QGIS/ランタイムAPI"]
  R_dialog_GeoUserfuncManagerDialog --> OUT["結果"]
```

- 検証: 単独= / 連携=openDialog→screenshot→closeDialog
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### dialog._FunctionEditDialog — _FunctionEditDialog

- kind: `dialog` / source: `manager_dialog.py:41`
- signature: `_FunctionEditDialog`
- 要約: 1ファイルのソース編集ダイアログ(構文検証付き保存)。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_dialog__FunctionEditDialog["UI操作"] --> H_dialog__FunctionEditDialog["_FunctionEditDialog"]
  H_dialog__FunctionEditDialog --> R_dialog__FunctionEditDialog["QGIS/ランタイムAPI"]
  R_dialog__FunctionEditDialog --> OUT["結果"]
```

- 検証: 単独= / 連携=openDialog→screenshot→closeDialog
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.GeoUserfuncManagerDialog._on_item_changed — _on_item_changed

- kind: `ui_control` / source: `manager_dialog.py:225`
- signature: `_on_item_changed(item)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_GeoUserfuncManagerDialog__on_item_changed["UIシグナル"] --> H_ui_GeoUserfuncManagerDialog__on_item_changed["_on_item_changed"]
  H_ui_GeoUserfuncManagerDialog__on_item_changed --> R_ui_GeoUserfuncManagerDialog__on_item_changed["QGIS/ランタイムAPI"]
  R_ui_GeoUserfuncManagerDialog__on_item_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.MacroRegistry.on_changed — on_changed

- kind: `ui_control` / source: `registry.py:112`
- signature: `on_changed(fn)`
- 要約: 登録内容が変わったとき呼ぶリスナを追加(UI同期用)。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_MacroRegistry_on_changed["UIシグナル"] --> H_ui_MacroRegistry_on_changed["on_changed"]
  H_ui_MacroRegistry_on_changed --> R_ui_MacroRegistry_on_changed["QGIS/ランタイムAPI"]
  R_ui_MacroRegistry_on_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### bridge.addSource — addSource

- kind: `bridge_method` / source: `bridge.py:555`
- signature: `addSource(file, url)`
- 要約: sources.jsonへ更新元を追加する(ユーザdir側)。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_addSource["AI/bridge_call"] --> H_bridge_addSource["addSource"]
  H_bridge_addSource --> R_bridge_addSource["QGIS/ランタイムAPI"]
  R_bridge_addSource --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call addSource → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.deleteFunction — deleteFunction

- kind: `bridge_method` / source: `bridge.py:469`
- signature: `deleteFunction(name)`
- 要約: ライブラリ内ファイルを削除する。反映はreload()。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_deleteFunction["AI/bridge_call"] --> H_bridge_deleteFunction["deleteFunction"]
  H_bridge_deleteFunction --> R_bridge_deleteFunction["QGIS/ランタイムAPI"]
  R_bridge_deleteFunction --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call deleteFunction → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.dependencies — dependencies

- kind: `bridge_method` / source: `bridge.py:695`
- signature: `dependencies(name)`
- 要約: ファイルの他プラグインbridge依存をASTから抽出して返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_dependencies["AI/bridge_call"] --> H_bridge_dependencies["dependencies"]
  H_bridge_dependencies --> R_bridge_dependencies["QGIS/ランタイムAPI"]
  R_bridge_dependencies --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call method → 応答構造と副作用assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.evalExpression — evalExpression

- kind: `bridge_method` / source: `bridge.py:411`
- signature: `evalExpression(expression, layer_id=None, feature_id=None)`
- 要約: 式を評価して結果を返す。式関数の動作確認用。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_evalExpression["AI/bridge_call"] --> H_bridge_evalExpression["evalExpression"]
  H_bridge_evalExpression --> R_bridge_evalExpression["QGIS/ランタイムAPI"]
  R_bridge_evalExpression --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call evalExpression → 応答assert
- 結果: **pass** 2026-12-01T22:32:02+09:00 — 修正後コードを実機QGISへalias importし feature_id指定で属性値 alpha を取得できることを確認 [fix-runtime-probe/results.json]

### bridge.expansions — expansions

- kind: `bridge_method` / source: `bridge.py:344`
- signature: `expansions()`
- 要約: @expr: 宣言のある式関数の展開テーブルを返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_expansions["AI/bridge_call"] --> H_bridge_expansions["expansions"]
  H_bridge_expansions --> R_bridge_expansions["QGIS/ランタイムAPI"]
  R_bridge_expansions --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call method → 応答構造と副作用assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.fetchFromUrl — fetchFromUrl

- kind: `bridge_method` / source: `bridge.py:508`
- signature: `fetchFromUrl(url, name=None)`
- 要約: http/httpsのURLから.pyを取得してライブラリへ保存しreloadする。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_fetchFromUrl["AI/bridge_call"] --> H_bridge_fetchFromUrl["fetchFromUrl"]
  H_bridge_fetchFromUrl --> R_bridge_fetchFromUrl["QGIS/ランタイムAPI"]
  R_bridge_fetchFromUrl --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call fetchFromUrl → 応答assert
- 結果: **skip** 2026-12-01T21:54:20+09:00 — 外部URL取得でライブラリを変更するため、今回はsaveFunction相当で代替 [full-runtime-latest.json]

### bridge.history — history

- kind: `bridge_method` / source: `bridge.py:594`
- signature: `history(fn=None, limit=100)`
- 要約: run/evalExpression の実行履歴を新しい順に返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_history["AI/bridge_call"] --> H_bridge_history["history"]
  H_bridge_history --> R_bridge_history["QGIS/ランタイムAPI"]
  R_bridge_history --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call method → 応答構造と副作用assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.listFunctions — listFunctions

- kind: `bridge_method` / source: `bridge.py:340`
- signature: `listFunctions()`
- 要約: ライブラリ内ファイルの一覧と登録済み式関数を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listFunctions["AI/bridge_call"] --> H_bridge_listFunctions["listFunctions"]
  H_bridge_listFunctions --> R_bridge_listFunctions["QGIS/ランタイムAPI"]
  R_bridge_listFunctions --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listFunctions → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.listMacros — listMacros

- kind: `bridge_method` / source: `bridge.py:364`
- signature: `listMacros()`
- 要約: 実行可能マクロ一覧(ライブラリ内+登録済み)を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listMacros["AI/bridge_call"] --> H_bridge_listMacros["listMacros"]
  H_bridge_listMacros --> R_bridge_listMacros["QGIS/ランタイムAPI"]
  R_bridge_listMacros --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listMacros → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.listSources — listSources

- kind: `bridge_method` / source: `bridge.py:550`
- signature: `listSources()`
- 要約: sources.json のupstream更新元一覧を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listSources["AI/bridge_call"] --> H_bridge_listSources["listSources"]
  H_bridge_listSources --> R_bridge_listSources["QGIS/ランタイムAPI"]
  R_bridge_listSources --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listSources → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.openLibraryDir — openLibraryDir

- kind: `bridge_method` / source: `bridge.py:704`
- signature: `openLibraryDir()`
- 要約: ライブラリフォルダをOSのファイルマネージャで開く。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_openLibraryDir["AI/bridge_call"] --> H_bridge_openLibraryDir["openLibraryDir"]
  H_bridge_openLibraryDir --> R_bridge_openLibraryDir["QGIS/ランタイムAPI"]
  R_bridge_openLibraryDir --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call openLibraryDir → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.openManager — openManager

- kind: `bridge_method` / source: `bridge.py:503`
- signature: `openManager()`
- 要約: 管理ダイアログを開く。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_openManager["AI/bridge_call"] --> H_bridge_openManager["openManager"]
  H_bridge_openManager --> R_bridge_openManager["QGIS/ランタイムAPI"]
  R_bridge_openManager --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call openManager → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.pluginInfo — pluginInfo

- kind: `bridge_method` / source: `bridge.py:310`
- signature: `pluginInfo()`
- 要約: プラグインの自己記述(id/summary/when_to_use/methods)を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_pluginInfo["AI/bridge_call"] --> H_bridge_pluginInfo["pluginInfo"]
  H_bridge_pluginInfo --> R_bridge_pluginInfo["QGIS/ランタイムAPI"]
  R_bridge_pluginInfo --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call pluginInfo → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.readFunction — readFunction

- kind: `bridge_method` / source: `bridge.py:457`
- signature: `readFunction(name)`
- 要約: ライブラリ内ファイルのソースを返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_readFunction["AI/bridge_call"] --> H_bridge_readFunction["readFunction"]
  H_bridge_readFunction --> R_bridge_readFunction["QGIS/ランタイムAPI"]
  R_bridge_readFunction --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call readFunction → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.reload — reload

- kind: `bridge_method` / source: `bridge.py:488`
- signature: `reload()`
- 要約: ライブラリを再スキャンして全再登録する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_reload["AI/bridge_call"] --> H_bridge_reload["reload"]
  H_bridge_reload --> R_bridge_reload["QGIS/ランタイムAPI"]
  R_bridge_reload --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call reload → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.removeSource — removeSource

- kind: `bridge_method` / source: `bridge.py:580`
- signature: `removeSource(file)`
- 要約: sources.jsonから更新元を削除する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_removeSource["AI/bridge_call"] --> H_bridge_removeSource["removeSource"]
  H_bridge_removeSource --> R_bridge_removeSource["QGIS/ランタイムAPI"]
  R_bridge_removeSource --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call removeSource → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.run — run

- kind: `bridge_method` / source: `bridge.py:383`
- signature: `run(name, layer_id=None, feature_id=None, args=None, confirm=False)`
- 要約: マクロを実行する。共有レジストリ優先、次にライブラリ内。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_run["AI/bridge_call"] --> H_bridge_run["run"]
  H_bridge_run --> R_bridge_run["QGIS/ランタイムAPI"]
  R_bridge_run --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call run → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.saveFunction — saveFunction

- kind: `bridge_method` / source: `bridge.py:462`
- signature: `saveFunction(name, source)`
- 要約: 構文検証してからライブラリへ保存する。反映はreload()。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_saveFunction["AI/bridge_call"] --> H_bridge_saveFunction["saveFunction"]
  H_bridge_saveFunction --> R_bridge_saveFunction["QGIS/ランタイムAPI"]
  R_bridge_saveFunction --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call saveFunction → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.setEnabled — setEnabled

- kind: `bridge_method` / source: `bridge.py:477`
- signature: `setEnabled(name, enabled=True)`
- 要約: ファイルの有効/無効をmanifestへ保存してreloadする。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_setEnabled["AI/bridge_call"] --> H_bridge_setEnabled["setEnabled"]
  H_bridge_setEnabled --> R_bridge_setEnabled["QGIS/ランタイムAPI"]
  R_bridge_setEnabled --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call setEnabled → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.status — status

- kind: `bridge_method` / source: `bridge.py:328`
- signature: `status()`
- 要約: ライブラリの実行時状態を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_status["AI/bridge_call"] --> H_bridge_status["status"]
  H_bridge_status --> R_bridge_status["QGIS/ランタイムAPI"]
  R_bridge_status --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call status → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.testFunction — testFunction

- kind: `bridge_method` / source: `bridge.py:603`
- signature: `testFunction(name, cases=None)`
- 要約: 式関数/マクロを複数ケースで実行し pass/fail を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_testFunction["AI/bridge_call"] --> H_bridge_testFunction["testFunction"]
  H_bridge_testFunction --> R_bridge_testFunction["QGIS/ランタイムAPI"]
  R_bridge_testFunction --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call method → 応答構造と副作用assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.updateFromUpstream — updateFromUpstream

- kind: `bridge_method` / source: `bridge.py:495`
- signature: `updateFromUpstream()`
- 要約: sources.json のURLからファイルを再取得してreloadする。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_updateFromUpstream["AI/bridge_call"] --> H_bridge_updateFromUpstream["updateFromUpstream"]
  H_bridge_updateFromUpstream --> R_bridge_updateFromUpstream["QGIS/ランタイムAPI"]
  R_bridge_updateFromUpstream --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call updateFromUpstream → 応答assert
- 結果: **skip** 2026-12-01T21:54:20+09:00 — 登録済みupstreamを上書き取得するためユーザー環境では非実行 [full-runtime-latest.json]

### integration.bridge.py:488 — QDesktopServices.openUrl

- kind: `integration` / source: `bridge.py:488`
- signature: `QDesktopServices.openUrl(…)`
- 要約: 外部連携呼出
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_integration_bridge_py_488["呼出元"] --> H_integration_bridge_py_488["QDesktopServices.openUrl"]
  H_integration_bridge_py_488 --> R_integration_bridge_py_488["QGIS/ランタイムAPI"]
  R_integration_bridge_py_488 --> OUT["結果"]
```

- 検証: 単独= / 連携=連携先の実在/生成物を確認
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 連携呼出点の記録(実連携実行はbridge_method等で確認)

### integration.bridge.py:711 — QDesktopServices.openUrl

- kind: `integration` / source: `bridge.py:711`
- signature: `QDesktopServices.openUrl(…)`
- 要約: 外部連携呼出
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_integration_bridge_py_711["呼出元"] --> H_integration_bridge_py_711["QDesktopServices.openUrl"]
  H_integration_bridge_py_711 --> R_integration_bridge_py_711["QGIS/ランタイムAPI"]
  R_integration_bridge_py_711 --> OUT["結果"]
```

- 検証: 単独= / 連携=連携先の実在/生成物を確認
- 結果: **skip** 2026-12-01T21:52:10+09:00 — 連携呼出点の記録(実連携実行はbridge_method等で確認)

### integration.manager_dialog.py:251 — QDesktopServices.openUrl

- kind: `integration` / source: `manager_dialog.py:251`
- signature: `QDesktopServices.openUrl(…)`
- 要約: 外部連携呼出
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_integration_manager_dialog_py_251["呼出元"] --> H_integration_manager_dialog_py_251["QDesktopServices.openUrl"]
  H_integration_manager_dialog_py_251 --> R_integration_manager_dialog_py_251["QGIS/ランタイムAPI"]
  R_integration_manager_dialog_py_251 --> OUT["結果"]
```

- 検証: 単独= / 連携=連携先の実在/生成物を確認
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 連携呼出点の記録(実連携実行はbridge_method等で確認)

### integration.manager_dialog.py:291 — QDesktopServices.openUrl

- kind: `integration` / source: `manager_dialog.py:291`
- signature: `QDesktopServices.openUrl(…)`
- 要約: 外部連携呼出
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_integration_manager_dialog_py_291["呼出元"] --> H_integration_manager_dialog_py_291["QDesktopServices.openUrl"]
  H_integration_manager_dialog_py_291 --> R_integration_manager_dialog_py_291["QGIS/ランタイムAPI"]
  R_integration_manager_dialog_py_291 --> OUT["結果"]
```

- 検証: 単独= / 連携=連携先の実在/生成物を確認
- 結果: **skip** 2026-12-01T21:52:10+09:00 — 連携呼出点の記録(実連携実行はbridge_method等で確認)

### ai.bridge_route — bridge_call経由全到達

- kind: `ai_integration` / source: `bridge.py`
- signature: ``
- 要約: 全bridge_methodがAI経路で呼べる
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ai_bridge_route["AI経路"] --> H_ai_bridge_route["bridge_call経由全到達"]
  H_ai_bridge_route --> R_ai_bridge_route["QGIS/ランタイムAPI"]
  R_ai_bridge_route --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call 全method→ok/error記録
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 15メソッド到達可能

### ai.catalog — describe_plugins登録

- kind: `ai_integration` / source: `geo_driver経由`
- signature: ``
- 要約: カタログに載り呼出可能か
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ai_catalog["AI経路"] --> H_ai_catalog["describe_plugins登録"]
  H_ai_catalog --> R_ai_catalog["QGIS/ランタイムAPI"]
  R_ai_catalog --> OUT["結果"]
```

- 検証: 単独= / 連携=describe_plugins→plugins[]にid実在+methods非空
- 結果: **pass** 2026-12-01T21:52:10+09:00 — describe_plugins: methods=21

### ai.pluginInfo — pluginInfo自己記述

- kind: `ai_integration` / source: `bridge.py`
- signature: `pluginInfo()`
- 要約: summary/when_to_use/methodsの正確性
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ai_pluginInfo["AI経路"] --> H_ai_pluginInfo["pluginInfo自己記述"]
  H_ai_pluginInfo --> R_ai_pluginInfo["QGIS/ランタイムAPI"]
  R_ai_pluginInfo --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call pluginInfo→メタ一致assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 自己記述あり

### logic_fn.__init__.py:classFactory — classFactory

- kind: `logic_fn` / source: `__init__.py:5`
- signature: `classFactory(iface)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn___init___py_classFactory["呼出元"] --> H_logic_fn___init___py_classFactory["classFactory"]
  H_logic_fn___init___py_classFactory --> R_logic_fn___init___py_classFactory["QGIS/ランタイムAPI"]
  R_logic_fn___init___py_classFactory --> OUT["結果"]
```

- 検証: 単独= / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.deps.py:extract_plugin_deps — extract_plugin_deps

- kind: `logic_fn` / source: `deps.py:53`
- signature: `extract_plugin_deps(source)`
- 要約: ソース中の他プラグイン参照を抽出する。
- needs_runtime=False / standalone_ok=True

```mermaid
flowchart LR
  E_logic_fn_deps_py_extract_plugin_deps["呼出元"] --> H_logic_fn_deps_py_extract_plugin_deps["extract_plugin_deps"]
  H_logic_fn_deps_py_extract_plugin_deps --> OUT["結果"]
```

- 検証: 単独=import→呼出→戻り値assert / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **pass** 2026-12-01T21:52:10+09:00 — standalone import+attr実在

### logic_fn.functions/line_width.py:line_width — line_width

- kind: `logic_fn` / source: `functions/line_width.py:5`
- signature: `line_width(base, minimum, ref_scale, scale, feature, parent)`
- 要約: 縮尺連動の線幅(mm)を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_functions_line_width_py_line_width["呼出元"] --> H_logic_fn_functions_line_width_py_line_width["line_width"]
  H_logic_fn_functions_line_width_py_line_width --> R_logic_fn_functions_line_width_py_line_width["QGIS/ランタイムAPI"]
  R_logic_fn_functions_line_width_py_line_width --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **removed** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval) / removed in current source

### logic_fn.functions/user_functions.py:closeProject — closeProject

- kind: `logic_fn` / source: `functions/user_functions.py:13`
- signature: `closeProject()`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_functions_user_functions_py_closeProject["呼出元"] --> H_logic_fn_functions_user_functions_py_closeProject["closeProject"]
  H_logic_fn_functions_user_functions_py_closeProject --> R_logic_fn_functions_user_functions_py_closeProject["QGIS/ランタイムAPI"]
  R_logic_fn_functions_user_functions_py_closeProject --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **removed** 2026-11-15T22:33:28+09:00 — 属性/シンボル実在確認(pyeval) / removed in current source

### logic_fn.functions/user_functions.py:han2zen — han2zen

- kind: `logic_fn` / source: `functions/user_functions.py:41`
- signature: `han2zen(moji, feature, parent)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_functions_user_functions_py_han2zen["呼出元"] --> H_logic_fn_functions_user_functions_py_han2zen["han2zen"]
  H_logic_fn_functions_user_functions_py_han2zen --> R_logic_fn_functions_user_functions_py_han2zen["QGIS/ランタイムAPI"]
  R_logic_fn_functions_user_functions_py_han2zen --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **removed** 2026-11-15T22:33:28+09:00 — 属性/シンボル実在確認(pyeval) / removed in current source

### logic_fn.functions/user_functions.py:openProject — openProject

- kind: `logic_fn` / source: `functions/user_functions.py:5`
- signature: `openProject()`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_functions_user_functions_py_openProject["呼出元"] --> H_logic_fn_functions_user_functions_py_openProject["openProject"]
  H_logic_fn_functions_user_functions_py_openProject --> R_logic_fn_functions_user_functions_py_openProject["QGIS/ランタイムAPI"]
  R_logic_fn_functions_user_functions_py_openProject --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **removed** 2026-11-15T22:33:28+09:00 — 属性/シンボル実在確認(pyeval) / removed in current source

### logic_fn.functions/user_functions.py:saveProject — saveProject

- kind: `logic_fn` / source: `functions/user_functions.py:9`
- signature: `saveProject()`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_functions_user_functions_py_saveProject["呼出元"] --> H_logic_fn_functions_user_functions_py_saveProject["saveProject"]
  H_logic_fn_functions_user_functions_py_saveProject --> R_logic_fn_functions_user_functions_py_saveProject["QGIS/ランタイムAPI"]
  R_logic_fn_functions_user_functions_py_saveProject --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **removed** 2026-11-15T22:33:28+09:00 — 属性/シンボル実在確認(pyeval) / removed in current source

### logic_fn.functions/user_functions.py:zen2han — zen2han

- kind: `logic_fn` / source: `functions/user_functions.py:18`
- signature: `zen2han(moji, feature, parent)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_functions_user_functions_py_zen2han["呼出元"] --> H_logic_fn_functions_user_functions_py_zen2han["zen2han"]
  H_logic_fn_functions_user_functions_py_zen2han --> R_logic_fn_functions_user_functions_py_zen2han["QGIS/ランタイムAPI"]
  R_logic_fn_functions_user_functions_py_zen2han --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **removed** 2026-11-15T22:33:28+09:00 — 属性/シンボル実在確認(pyeval) / removed in current source

### logic_fn.history.py:append_record — append_record

- kind: `logic_fn` / source: `history.py:13`
- signature: `append_record(path, record)`
- 要約: 履歴JSONLへ1レコード追記する。
- needs_runtime=False / standalone_ok=True

```mermaid
flowchart LR
  E_logic_fn_history_py_append_record["呼出元"] --> H_logic_fn_history_py_append_record["append_record"]
  H_logic_fn_history_py_append_record --> OUT["結果"]
```

- 検証: 単独=import→呼出→戻り値assert / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **pass** 2026-12-01T21:52:10+09:00 — standalone import+attr実在

### logic_fn.history.py:read_history — read_history

- kind: `logic_fn` / source: `history.py:22`
- signature: `read_history(path, target=None, limit=100)`
- 要約: 履歴JSONLを新しい順で返す。target指定で対象名に絞り込む。
- needs_runtime=False / standalone_ok=True

```mermaid
flowchart LR
  E_logic_fn_history_py_read_history["呼出元"] --> H_logic_fn_history_py_read_history["read_history"]
  H_logic_fn_history_py_read_history --> OUT["結果"]
```

- 検証: 単独=import→呼出→戻り値assert / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **pass** 2026-12-01T21:52:10+09:00 — standalone import+attr実在

### logic_fn.i18n_json.py:catalog — catalog

- kind: `logic_fn` / source: `i18n_json.py:49`
- signature: `catalog(plugin_dir, lang=None)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_i18n_json_py_catalog["呼出元"] --> H_logic_fn_i18n_json_py_catalog["catalog"]
  H_logic_fn_i18n_json_py_catalog --> R_logic_fn_i18n_json_py_catalog["QGIS/ランタイムAPI"]
  R_logic_fn_i18n_json_py_catalog --> OUT["結果"]
```

- 検証: 単独= / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.i18n_json.py:install_translator — install_translator

- kind: `logic_fn` / source: `i18n_json.py:90`
- signature: `install_translator(plugin_dir)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_i18n_json_py_install_translator["呼出元"] --> H_logic_fn_i18n_json_py_install_translator["install_translator"]
  H_logic_fn_i18n_json_py_install_translator --> R_logic_fn_i18n_json_py_install_translator["QGIS/ランタイムAPI"]
  R_logic_fn_i18n_json_py_install_translator --> OUT["結果"]
```

- 検証: 単独= / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.i18n_json.py:lang_code — lang_code

- kind: `logic_fn` / source: `i18n_json.py:35`
- signature: `lang_code()`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_i18n_json_py_lang_code["呼出元"] --> H_logic_fn_i18n_json_py_lang_code["lang_code"]
  H_logic_fn_i18n_json_py_lang_code --> R_logic_fn_i18n_json_py_lang_code["QGIS/ランタイムAPI"]
  R_logic_fn_i18n_json_py_lang_code --> OUT["結果"]
```

- 検証: 単独= / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.i18n_json.py:lookup — lookup

- kind: `logic_fn` / source: `i18n_json.py:66`
- signature: `lookup(cat, context, source)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_i18n_json_py_lookup["呼出元"] --> H_logic_fn_i18n_json_py_lookup["lookup"]
  H_logic_fn_i18n_json_py_lookup --> R_logic_fn_i18n_json_py_lookup["QGIS/ランタイムAPI"]
  R_logic_fn_i18n_json_py_lookup --> OUT["結果"]
```

- 検証: 単独= / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.i18n_json.py:translate_text — translate_text

- kind: `logic_fn` / source: `i18n_json.py:83`
- signature: `translate_text(plugin_dir, context, source, lang=None)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_i18n_json_py_translate_text["呼出元"] --> H_logic_fn_i18n_json_py_translate_text["translate_text"]
  H_logic_fn_i18n_json_py_translate_text --> R_logic_fn_i18n_json_py_translate_text["QGIS/ランタイムAPI"]
  R_logic_fn_i18n_json_py_translate_text --> OUT["結果"]
```

- 検証: 単独= / 連携=runtime import/inspect + 呼出経路または代表動作で検証
- 結果: **removed** 2026-12-01T21:45:34+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.library.py:analyze_source — analyze_source

- kind: `logic_fn` / source: `library.py:76`
- signature: `analyze_source(src, path='<string>')`
- 要約: ソースをAST解析し、関数/フック/マクロの定義を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_library_py_analyze_source["呼出元"] --> H_logic_fn_library_py_analyze_source["analyze_source"]
  H_logic_fn_library_py_analyze_source --> R_logic_fn_library_py_analyze_source["QGIS/ランタイムAPI"]
  R_logic_fn_library_py_analyze_source --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### logic_fn.library.py:library_dir — library_dir

- kind: `logic_fn` / source: `library.py:44`
- signature: `library_dir()`
- 要約: 稼働ライブラリdir(<profile>/python/geo_userfunc/)を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_library_py_library_dir["呼出元"] --> H_logic_fn_library_py_library_dir["library_dir"]
  H_logic_fn_library_py_library_dir --> R_logic_fn_library_py_library_dir["QGIS/ランタイムAPI"]
  R_logic_fn_library_py_library_dir --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

## 検証マトリクス

| 機能 | kind | 単独 | 連携 | 結果 |
|---|---|---|---|---|
| entry_point.__init__.py:classFactory | entry_point | ○ | - | pass |
| action.GeoUserfuncBridge.run | action | - | ○ | removed |
| action.MacroRegistry.run | action | - | ○ | pass |
| action.plugin.initGui | action | - | ○ | pass |
| action.plugin.unload | action | - | ○ | pass |
| dialog.GeoUserfuncManagerDialog | dialog | - | ○ | pass |
| dialog._FunctionEditDialog | dialog | - | ○ | pass |
| ui.GeoUserfuncManagerDialog._on_item_changed | ui_control | - | ○ | pass |
| ui.MacroRegistry.on_changed | ui_control | - | ○ | pass |
| bridge.addSource | bridge_method | - | ○ | pass |
| bridge.deleteFunction | bridge_method | - | ○ | pass |
| bridge.dependencies | bridge_method | - | ○ | pass |
| bridge.evalExpression | bridge_method | - | ○ | pass |
| bridge.expansions | bridge_method | - | ○ | pass |
| bridge.fetchFromUrl | bridge_method | - | ○ | skip |
| bridge.history | bridge_method | - | ○ | pass |
| bridge.listFunctions | bridge_method | - | ○ | pass |
| bridge.listMacros | bridge_method | - | ○ | pass |
| bridge.listSources | bridge_method | - | ○ | pass |
| bridge.openLibraryDir | bridge_method | - | ○ | pass |
| bridge.openManager | bridge_method | - | ○ | pass |
| bridge.pluginInfo | bridge_method | - | ○ | pass |
| bridge.readFunction | bridge_method | - | ○ | pass |
| bridge.reload | bridge_method | - | ○ | pass |
| bridge.removeSource | bridge_method | - | ○ | pass |
| bridge.run | bridge_method | - | ○ | pass |
| bridge.saveFunction | bridge_method | - | ○ | pass |
| bridge.setEnabled | bridge_method | - | ○ | pass |
| bridge.status | bridge_method | - | ○ | pass |
| bridge.testFunction | bridge_method | - | ○ | pass |
| bridge.updateFromUpstream | bridge_method | - | ○ | skip |
| integration.bridge.py:488 | integration | - | ○ | removed |
| integration.bridge.py:711 | integration | - | ○ | skip |
| integration.manager_dialog.py:251 | integration | - | ○ | removed |
| integration.manager_dialog.py:291 | integration | - | ○ | skip |
| ai.bridge_route | ai_integration | - | ○ | pass |
| ai.catalog | ai_integration | - | ○ | pass |
| ai.pluginInfo | ai_integration | - | ○ | pass |
| logic_fn.__init__.py:classFactory | logic_fn | - | ○ | removed |
| logic_fn.deps.py:extract_plugin_deps | logic_fn | ○ | - | pass |
| logic_fn.functions/line_width.py:line_width | logic_fn | - | ○ | removed |
| logic_fn.functions/user_functions.py:closeProject | logic_fn | - | ○ | removed |
| logic_fn.functions/user_functions.py:han2zen | logic_fn | - | ○ | removed |
| logic_fn.functions/user_functions.py:openProject | logic_fn | - | ○ | removed |
| logic_fn.functions/user_functions.py:saveProject | logic_fn | - | ○ | removed |
| logic_fn.functions/user_functions.py:zen2han | logic_fn | - | ○ | removed |
| logic_fn.history.py:append_record | logic_fn | ○ | - | pass |
| logic_fn.history.py:read_history | logic_fn | ○ | - | pass |
| logic_fn.i18n_json.py:catalog | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:install_translator | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:lang_code | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:lookup | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:translate_text | logic_fn | - | ○ | removed |
| logic_fn.library.py:analyze_source | logic_fn | - | ○ | pass |
| logic_fn.library.py:library_dir | logic_fn | - | ○ | pass |