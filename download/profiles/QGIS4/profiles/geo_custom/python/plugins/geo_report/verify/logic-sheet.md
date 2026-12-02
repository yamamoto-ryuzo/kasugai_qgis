# geo_report — 完全ロジックシート

- 種別: qgis_plugin / バージョン: 2.10.1
- 生成: 2026-12-01T21:52:10+09:00 / 機能数: 51

## トポロジ

```mermaid
flowchart LR
  subgraph ENTRY["操作入口"]
    UI["メニュー/ダイアログ"]
    AI["AI/bridge_call"]
  end
  subgraph LOGIC["実装"]
    entry_point___init___py_classFactory["classFactory<br/><i>entry_point</i>"]
    action_GeoReport_initGui["initGui<br/><i>action</i>"]
    action_GeoReport_run["run<br/><i>action</i>"]
    action_GeoReport_unload["unload<br/><i>action</i>"]
    dialog_LayoutFileSelectDialog["LayoutFileSelectDialog<br/><i>dialog</i>"]
    dialog_LayoutSelectorDialog["LayoutSelectorDialog<br/><i>dialog</i>"]
    ui_GeoReport__on_dock_visibility_changed["_on_dock_visibility_changed<br/><i>ui_control</i>"]
    ui_LayoutFileSelectDialog_on_file_double_clicked["on_file_double_clicked<br/><i>ui_control</i>"]
    ui_LayoutFileSelectDialog_on_selection_changed["on_selection_changed<br/><i>ui_control</i>"]
    ui_LayoutSelectorDialog__on_layouts_changed["_on_layouts_changed<br/><i>ui_control</i>"]
    ui_LayoutSelectorDialog_on_item_selected["on_item_selected<br/><i>ui_control</i>"]
    ui_LayoutSelectorDialog_on_layout_selected["on_layout_selected<br/><i>ui_control</i>"]
    ui_LayoutSelectorDialog_on_property_changed["on_property_changed<br/><i>ui_control</i>"]
    ui_LayoutSelectorDialog_on_tab_changed["on_tab_changed<br/><i>ui_control</i>"]
    bridge_addStandardLayout["addStandardLayout<br/><i>bridge_method</i>"]
    bridge_closePanel["closePanel<br/><i>bridge_method</i>"]
    bridge_createLayout["createLayout<br/><i>bridge_method</i>"]
    bridge_duplicateLayout["duplicateLayout<br/><i>bridge_method</i>"]
    bridge_itemProperties["itemProperties<br/><i>bridge_method</i>"]
    bridge_layoutInfo["layoutInfo<br/><i>bridge_method</i>"]
    bridge_listItems["listItems<br/><i>bridge_method</i>"]
    bridge_listLayouts["listLayouts<br/><i>bridge_method</i>"]
    bridge_listPropertyFiles["listPropertyFiles<br/><i>bridge_method</i>"]
    bridge_listStandardLayouts["listStandardLayouts<br/><i>bridge_method</i>"]
    bridge_loadLayoutProperties["loadLayoutProperties<br/><i>bridge_method</i>"]
    bridge_manageLayouts["manageLayouts<br/><i>bridge_method</i>"]
    bridge_openLayoutManager["openLayoutManager<br/><i>bridge_method</i>"]
    bridge_openPanel["openPanel<br/><i>bridge_method</i>"]
    bridge_pluginInfo["pluginInfo<br/><i>bridge_method</i>"]
    bridge_previewLayout["previewLayout<br/><i>bridge_method</i>"]
    bridge_previewThumbnails["previewThumbnails<br/><i>bridge_method</i>"]
    bridge_printOptions["printOptions<br/><i>bridge_method</i>"]
    bridge_refresh["refresh<br/><i>bridge_method</i>"]
    bridge_removeLayout["removeLayout<br/><i>bridge_method</i>"]
    bridge_renameLayout["renameLayout<br/><i>bridge_method</i>"]
    bridge_saveLayoutProperties["saveLayoutProperties<br/><i>bridge_method</i>"]
    bridge_selectLayout["selectLayout<br/><i>bridge_method</i>"]
    bridge_setItemProperties["setItemProperties<br/><i>bridge_method</i>"]
    bridge_showPrintArea["showPrintArea<br/><i>bridge_method</i>"]
    bridge_status["status<br/><i>bridge_method</i>"]
    ai_bridge_route["bridge_call経由全到達<br/><i>ai_integration</i>"]
    ai_catalog["describe_plugins登録<br/><i>ai_integration</i>"]
    ai_pluginInfo["pluginInfo自己記述<br/><i>ai_integration</i>"]
    logic_fn___init___py_classFactory["classFactory<br/><i>logic_fn</i>"]
    logic_fn___init___py_log_message["log_message<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_catalog["catalog<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_install_translator["install_translator<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_lang_code["lang_code<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_lookup["lookup<br/><i>logic_fn</i>"]
    logic_fn_i18n_json_py_translate_text["translate_text<br/><i>logic_fn</i>"]
    logic_fn_plugin_py_log_message["log_message<br/><i>logic_fn</i>"]
  end
  AI --> bridge_addStandardLayout & bridge_closePanel & bridge_createLayout & bridge_duplicateLayout & bridge_itemProperties & bridge_layoutInfo & bridge_listItems & bridge_listLayouts …
  UI --> action_GeoReport_initGui & action_GeoReport_run & action_GeoReport_unload & dialog_LayoutFileSelectDialog & dialog_LayoutSelectorDialog & ui_GeoReport__on_dock_visibility_changed & ui_LayoutFileSelectDialog_on_file_double_clicked & ui_LayoutFileSelectDialog_on_selection_changed …
  LOGIC --> QGIS["QGIS API / iface / QgsProject"]
```

## 機能別ロジック

### entry_point.__init__.py:classFactory — classFactory

- kind: `entry_point` / source: `__init__.py:57`
- signature: `classFactory(iface)`
- 要約: Load GeoReport class from plugin.py.
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_entry_point___init___py_classFactory["QGIS起動"] --> H_entry_point___init___py_classFactory["classFactory"]
  H_entry_point___init___py_classFactory --> R_entry_point___init___py_classFactory["QGIS/ランタイムAPI"]
  R_entry_point___init___py_classFactory --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **pass** 2026-12-01T21:52:10+09:00 — classFactory→プラグインロード済

### action.GeoReport.initGui — initGui

- kind: `action` / source: `plugin.py:392`
- signature: `initGui()`
- 要約: Create the menu entries and toolbar icons inside the QGIS GUI.
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_GeoReport_initGui["メニュー/ツールバー"] --> H_action_GeoReport_initGui["initGui"]
  H_action_GeoReport_initGui --> R_action_GeoReport_initGui["QGIS/ランタイムAPI"]
  R_action_GeoReport_initGui --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### action.GeoReport.run — run

- kind: `action` / source: `plugin.py:488`
- signature: `run()`
- 要約: Run method that performs all the real work
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_GeoReport_run["メニュー/ツールバー"] --> H_action_GeoReport_run["run"]
  H_action_GeoReport_run --> R_action_GeoReport_run["QGIS/ランタイムAPI"]
  R_action_GeoReport_run --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### action.GeoReport.unload — unload

- kind: `action` / source: `plugin.py:424`
- signature: `unload()`
- 要約: Removes the plugin menu item and icon from QGIS GUI.
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_action_GeoReport_unload["メニュー/ツールバー"] --> H_action_GeoReport_unload["unload"]
  H_action_GeoReport_unload --> R_action_GeoReport_unload["QGIS/ランタイムAPI"]
  R_action_GeoReport_unload --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call/generic trigger→実在確認
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### dialog.LayoutFileSelectDialog — LayoutFileSelectDialog

- kind: `dialog` / source: `plugin.py:2742`
- signature: `LayoutFileSelectDialog`
- 要約: レイアウトファイル選択ダイアログ
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_dialog_LayoutFileSelectDialog["UI操作"] --> H_dialog_LayoutFileSelectDialog["LayoutFileSelectDialog"]
  H_dialog_LayoutFileSelectDialog --> R_dialog_LayoutFileSelectDialog["QGIS/ランタイムAPI"]
  R_dialog_LayoutFileSelectDialog --> OUT["結果"]
```

- 検証: 単独= / 連携=openDialog→screenshot→closeDialog
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### dialog.LayoutSelectorDialog — LayoutSelectorDialog

- kind: `dialog` / source: `plugin.py:658`
- signature: `LayoutSelectorDialog`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_dialog_LayoutSelectorDialog["UI操作"] --> H_dialog_LayoutSelectorDialog["LayoutSelectorDialog"]
  H_dialog_LayoutSelectorDialog --> R_dialog_LayoutSelectorDialog["QGIS/ランタイムAPI"]
  R_dialog_LayoutSelectorDialog --> OUT["結果"]
```

- 検証: 単独= / 連携=openDialog→screenshot→closeDialog
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.GeoReport._on_dock_visibility_changed — _on_dock_visibility_changed

- kind: `ui_control` / source: `plugin.py:438`
- signature: `_on_dock_visibility_changed(visible)`
- 要約: ドックウィジェットの表示状態が変更されたときの処理
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_GeoReport__on_dock_visibility_changed["UIシグナル"] --> H_ui_GeoReport__on_dock_visibility_changed["_on_dock_visibility_changed"]
  H_ui_GeoReport__on_dock_visibility_changed --> R_ui_GeoReport__on_dock_visibility_changed["QGIS/ランタイムAPI"]
  R_ui_GeoReport__on_dock_visibility_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutFileSelectDialog.on_file_double_clicked — on_file_double_clicked

- kind: `ui_control` / source: `plugin.py:2845`
- signature: `on_file_double_clicked(item)`
- 要約: ファイルがダブルクリックされた時の処理
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutFileSelectDialog_on_file_double_clicked["UIシグナル"] --> H_ui_LayoutFileSelectDialog_on_file_double_clicked["on_file_double_clicked"]
  H_ui_LayoutFileSelectDialog_on_file_double_clicked --> R_ui_LayoutFileSelectDialog_on_file_double_clicked["QGIS/ランタイムAPI"]
  R_ui_LayoutFileSelectDialog_on_file_double_clicked --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutFileSelectDialog.on_selection_changed — on_selection_changed

- kind: `ui_control` / source: `plugin.py:2836`
- signature: `on_selection_changed(current, previous)`
- 要約: 選択が変更された時の処理
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutFileSelectDialog_on_selection_changed["UIシグナル"] --> H_ui_LayoutFileSelectDialog_on_selection_changed["on_selection_changed"]
  H_ui_LayoutFileSelectDialog_on_selection_changed --> R_ui_LayoutFileSelectDialog_on_selection_changed["QGIS/ランタイムAPI"]
  R_ui_LayoutFileSelectDialog_on_selection_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutSelectorDialog._on_layouts_changed — _on_layouts_changed

- kind: `ui_control` / source: `plugin.py:1103`
- signature: `_on_layouts_changed(*args)`
- 要約: レイアウト構成の変更時に一覧を再読込する
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutSelectorDialog__on_layouts_changed["UIシグナル"] --> H_ui_LayoutSelectorDialog__on_layouts_changed["_on_layouts_changed"]
  H_ui_LayoutSelectorDialog__on_layouts_changed --> R_ui_LayoutSelectorDialog__on_layouts_changed["QGIS/ランタイムAPI"]
  R_ui_LayoutSelectorDialog__on_layouts_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutSelectorDialog.on_item_selected — on_item_selected

- kind: `ui_control` / source: `plugin.py:1715`
- signature: `on_item_selected(current, previous)`
- 要約: 
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutSelectorDialog_on_item_selected["UIシグナル"] --> H_ui_LayoutSelectorDialog_on_item_selected["on_item_selected"]
  H_ui_LayoutSelectorDialog_on_item_selected --> R_ui_LayoutSelectorDialog_on_item_selected["QGIS/ランタイムAPI"]
  R_ui_LayoutSelectorDialog_on_item_selected --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutSelectorDialog.on_layout_selected — on_layout_selected

- kind: `ui_control` / source: `plugin.py:1259`
- signature: `on_layout_selected(current, previous)`
- 要約: レイアウトが選択された時の処理
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutSelectorDialog_on_layout_selected["UIシグナル"] --> H_ui_LayoutSelectorDialog_on_layout_selected["on_layout_selected"]
  H_ui_LayoutSelectorDialog_on_layout_selected --> R_ui_LayoutSelectorDialog_on_layout_selected["QGIS/ランタイムAPI"]
  R_ui_LayoutSelectorDialog_on_layout_selected --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutSelectorDialog.on_property_changed — on_property_changed

- kind: `ui_control` / source: `plugin.py:1851`
- signature: `on_property_changed()`
- 要約: プロパティが変更された時の処理（リアルタイム更新のための準備）
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutSelectorDialog_on_property_changed["UIシグナル"] --> H_ui_LayoutSelectorDialog_on_property_changed["on_property_changed"]
  H_ui_LayoutSelectorDialog_on_property_changed --> R_ui_LayoutSelectorDialog_on_property_changed["QGIS/ランタイムAPI"]
  R_ui_LayoutSelectorDialog_on_property_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### ui.LayoutSelectorDialog.on_tab_changed — on_tab_changed

- kind: `ui_control` / source: `plugin.py:1210`
- signature: `on_tab_changed(index)`
- 要約: タブが切り替わったときの処理。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_ui_LayoutSelectorDialog_on_tab_changed["UIシグナル"] --> H_ui_LayoutSelectorDialog_on_tab_changed["on_tab_changed"]
  H_ui_LayoutSelectorDialog_on_tab_changed --> R_ui_LayoutSelectorDialog_on_tab_changed["QGIS/ランタイムAPI"]
  R_ui_LayoutSelectorDialog_on_tab_changed --> OUT["結果"]
```

- 検証: 単独= / 連携=親dialog経由で操作・状態assert
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

### bridge.addStandardLayout — addStandardLayout

- kind: `bridge_method` / source: `bridge.py:529`
- signature: `addStandardLayout(name=…)`
- 要約: 標準レイアウトテンプレートをプロジェクトへ追加する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_addStandardLayout["AI/bridge_call"] --> H_bridge_addStandardLayout["addStandardLayout"]
  H_bridge_addStandardLayout --> R_bridge_addStandardLayout["QGIS/ランタイムAPI"]
  R_bridge_addStandardLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call addStandardLayout → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [results.json]

### bridge.closePanel — closePanel

- kind: `bridge_method` / source: `bridge.py:332`
- signature: `closePanel()`
- 要約: ドックパネルを閉じる。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_closePanel["AI/bridge_call"] --> H_bridge_closePanel["closePanel"]
  H_bridge_closePanel --> R_bridge_closePanel["QGIS/ランタイムAPI"]
  R_bridge_closePanel --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call closePanel → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.createLayout — createLayout

- kind: `bridge_method` / source: `bridge.py:697`
- signature: `createLayout(name)`
- 要約: 空の印刷レイアウトを新規作成する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_createLayout["AI/bridge_call"] --> H_bridge_createLayout["createLayout"]
  H_bridge_createLayout --> R_bridge_createLayout["QGIS/ランタイムAPI"]
  R_bridge_createLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call createLayout → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.duplicateLayout — duplicateLayout

- kind: `bridge_method` / source: `bridge.py:685`
- signature: `duplicateLayout(layout, new_name=…)`
- 要約: レイアウトを複製する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_duplicateLayout["AI/bridge_call"] --> H_bridge_duplicateLayout["duplicateLayout"]
  H_bridge_duplicateLayout --> R_bridge_duplicateLayout["QGIS/ランタイムAPI"]
  R_bridge_duplicateLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call duplicateLayout → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.itemProperties — itemProperties

- kind: `bridge_method` / source: `bridge.py:429`
- signature: `itemProperties(item=…)`
- 要約: アイテムのプロパティを返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_itemProperties["AI/bridge_call"] --> H_bridge_itemProperties["itemProperties"]
  H_bridge_itemProperties --> R_bridge_itemProperties["QGIS/ランタイムAPI"]
  R_bridge_itemProperties --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call itemProperties → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.layoutInfo — layoutInfo

- kind: `bridge_method` / source: `bridge.py:606`
- signature: `layoutInfo()`
- 要約: 選択中レイアウトの情報テキストを返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_layoutInfo["AI/bridge_call"] --> H_bridge_layoutInfo["layoutInfo"]
  H_bridge_layoutInfo --> R_bridge_layoutInfo["QGIS/ランタイムAPI"]
  R_bridge_layoutInfo --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call layoutInfo → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.listItems — listItems

- kind: `bridge_method` / source: `bridge.py:408`
- signature: `listItems()`
- 要約: 選択中レイアウトのアイテム一覧を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listItems["AI/bridge_call"] --> H_bridge_listItems["listItems"]
  H_bridge_listItems --> R_bridge_listItems["QGIS/ランタイムAPI"]
  R_bridge_listItems --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listItems → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.listLayouts — listLayouts

- kind: `bridge_method` / source: `bridge.py:339`
- signature: `listLayouts()`
- 要約: プロジェクトの印刷レイアウト一覧を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listLayouts["AI/bridge_call"] --> H_bridge_listLayouts["listLayouts"]
  H_bridge_listLayouts --> R_bridge_listLayouts["QGIS/ランタイムAPI"]
  R_bridge_listLayouts --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listLayouts → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [results.json]

### bridge.listPropertyFiles — listPropertyFiles

- kind: `bridge_method` / source: `bridge.py:620`
- signature: `listPropertyFiles()`
- 要約: ~/QGIS_Layouts の保存済みプロパティJSON一覧を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listPropertyFiles["AI/bridge_call"] --> H_bridge_listPropertyFiles["listPropertyFiles"]
  H_bridge_listPropertyFiles --> R_bridge_listPropertyFiles["QGIS/ランタイムAPI"]
  R_bridge_listPropertyFiles --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listPropertyFiles → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.listStandardLayouts — listStandardLayouts

- kind: `bridge_method` / source: `bridge.py:523`
- signature: `listStandardLayouts()`
- 要約: 同梱 composer/*.qpt の標準レイアウト名一覧を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_listStandardLayouts["AI/bridge_call"] --> H_bridge_listStandardLayouts["listStandardLayouts"]
  H_bridge_listStandardLayouts --> R_bridge_listStandardLayouts["QGIS/ランタイムAPI"]
  R_bridge_listStandardLayouts --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listStandardLayouts → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.loadLayoutProperties — loadLayoutProperties

- kind: `bridge_method` / source: `bridge.py:479`
- signature: `loadLayoutProperties(path)`
- 要約: JSONからプロパティを読み込み選択中レイアウトへ適用。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_loadLayoutProperties["AI/bridge_call"] --> H_bridge_loadLayoutProperties["loadLayoutProperties"]
  H_bridge_loadLayoutProperties --> R_bridge_loadLayoutProperties["QGIS/ランタイムAPI"]
  R_bridge_loadLayoutProperties --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call loadLayoutProperties → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — focused probe with absolute existing JSON path passed [focused-probes.json]

### bridge.manageLayouts — manageLayouts

- kind: `bridge_method` / source: `bridge.py:504`
- signature: `manageLayouts()`
- 要約: QGISレイアウトマネージャ(削除・名前変更・複製が可能)を開く。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_manageLayouts["AI/bridge_call"] --> H_bridge_manageLayouts["manageLayouts"]
  H_bridge_manageLayouts --> R_bridge_manageLayouts["QGIS/ランタイムAPI"]
  R_bridge_manageLayouts --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call manageLayouts → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.openLayoutManager — openLayoutManager

- kind: `bridge_method` / source: `bridge.py:496`
- signature: `openLayoutManager()`
- 要約: 選択中レイアウトをレイアウトデザイナで開く。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_openLayoutManager["AI/bridge_call"] --> H_bridge_openLayoutManager["openLayoutManager"]
  H_bridge_openLayoutManager --> R_bridge_openLayoutManager["QGIS/ランタイムAPI"]
  R_bridge_openLayoutManager --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call openLayoutManager → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.openPanel — openPanel

- kind: `bridge_method` / source: `bridge.py:320`
- signature: `openPanel()`
- 要約: レイアウト選択ドックパネルを開く。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_openPanel["AI/bridge_call"] --> H_bridge_openPanel["openPanel"]
  H_bridge_openPanel --> R_bridge_openPanel["QGIS/ランタイムAPI"]
  R_bridge_openPanel --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call openPanel → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [results.json]

### bridge.pluginInfo — pluginInfo

- kind: `bridge_method` / source: `bridge.py:283`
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

### bridge.previewLayout — previewLayout

- kind: `bridge_method` / source: `bridge.py:724`
- signature: `previewLayout(layout=…, format=…, dpi=…, path=…, includeBase64=…)`
- 要約: レイアウトを一時描画し生成ファイルのパスを返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_previewLayout["AI/bridge_call"] --> H_bridge_previewLayout["previewLayout"]
  H_bridge_previewLayout --> R_bridge_previewLayout["QGIS/ランタイムAPI"]
  R_bridge_previewLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listLayouts → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.previewThumbnails — previewThumbnails

- kind: `bridge_method` / source: `bridge.py:777`
- signature: `previewThumbnails(layouts=…, dpi=…)`
- 要約: 全(または指定)レイアウトのサムネイルPNGを一括生成する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_previewThumbnails["AI/bridge_call"] --> H_bridge_previewThumbnails["previewThumbnails"]
  H_bridge_previewThumbnails --> R_bridge_previewThumbnails["QGIS/ランタイムAPI"]
  R_bridge_previewThumbnails --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call listLayouts → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.printOptions — printOptions

- kind: `bridge_method` / source: `bridge.py:382`
- signature: `printOptions(options=…)`
- 要約: スケール・角度の取得/設定。{scale, angle} を渡すと設定。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_printOptions["AI/bridge_call"] --> H_bridge_printOptions["printOptions"]
  H_bridge_printOptions --> R_bridge_printOptions["QGIS/ランタイムAPI"]
  R_bridge_printOptions --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call printOptions → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.refresh — refresh

- kind: `bridge_method` / source: `bridge.py:593`
- signature: `refresh()`
- 要約: アイテム情報とレイアウト情報を再読込する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_refresh["AI/bridge_call"] --> H_bridge_refresh["refresh"]
  H_bridge_refresh --> R_bridge_refresh["QGIS/ランタイムAPI"]
  R_bridge_refresh --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call refresh → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.removeLayout — removeLayout

- kind: `bridge_method` / source: `bridge.py:655`
- signature: `removeLayout(layout)`
- 要約: レイアウトを削除する(確認なし)。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_removeLayout["AI/bridge_call"] --> H_bridge_removeLayout["removeLayout"]
  H_bridge_removeLayout --> R_bridge_removeLayout["QGIS/ランタイムAPI"]
  R_bridge_removeLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call removeLayout → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.renameLayout — renameLayout

- kind: `bridge_method` / source: `bridge.py:665`
- signature: `renameLayout(layout, new_name)`
- 要約: レイアウト名を変更する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_renameLayout["AI/bridge_call"] --> H_bridge_renameLayout["renameLayout"]
  H_bridge_renameLayout --> R_bridge_renameLayout["QGIS/ランタイムAPI"]
  R_bridge_renameLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call renameLayout → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.saveLayoutProperties — saveLayoutProperties

- kind: `bridge_method` / source: `bridge.py:463`
- signature: `saveLayoutProperties(path=…)`
- 要約: 選択中レイアウトのアイテムプロパティをJSONへ保存。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_saveLayoutProperties["AI/bridge_call"] --> H_bridge_saveLayoutProperties["saveLayoutProperties"]
  H_bridge_saveLayoutProperties --> R_bridge_saveLayoutProperties["QGIS/ランタイムAPI"]
  R_bridge_saveLayoutProperties --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call saveLayoutProperties → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — focused probe with absolute existing output directory passed [focused-probes.json]

### bridge.selectLayout — selectLayout

- kind: `bridge_method` / source: `bridge.py:358`
- signature: `selectLayout(layout)`
- 要約: レイアウトを選択する(index/名前)。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_selectLayout["AI/bridge_call"] --> H_bridge_selectLayout["selectLayout"]
  H_bridge_selectLayout --> R_bridge_selectLayout["QGIS/ランタイムAPI"]
  R_bridge_selectLayout --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call selectLayout → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [results.json]

### bridge.setItemProperties — setItemProperties

- kind: `bridge_method` / source: `bridge.py:444`
- signature: `setItemProperties(item, properties)`
- 要約: アイテムのプロパティを部分適用する。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_setItemProperties["AI/bridge_call"] --> H_bridge_setItemProperties["setItemProperties"]
  H_bridge_setItemProperties --> R_bridge_setItemProperties["QGIS/ランタイムAPI"]
  R_bridge_setItemProperties --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call setItemProperties → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.showPrintArea — showPrintArea

- kind: `bridge_method` / source: `bridge.py:395`
- signature: `showPrintArea(visible=…)`
- 要約: 印刷範囲の地図上表示を切り替える。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_showPrintArea["AI/bridge_call"] --> H_bridge_showPrintArea["showPrintArea"]
  H_bridge_showPrintArea --> R_bridge_showPrintArea["QGIS/ランタイムAPI"]
  R_bridge_showPrintArea --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call showPrintArea → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

### bridge.status — status

- kind: `bridge_method` / source: `bridge.py:300`
- signature: `status()`
- 要約: パネル・選択レイアウト・印刷範囲表示の状態を返す。
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_bridge_status["AI/bridge_call"] --> H_bridge_status["status"]
  H_bridge_status --> R_bridge_status["QGIS/ランタイムAPI"]
  R_bridge_status --> OUT["結果"]
```

- 検証: 単独= / 連携=bridge_call status → 応答assert
- 結果: **pass** 2026-12-01T21:54:20+09:00 — 実機 bridge_call 検証 pass [full-runtime-latest.json]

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
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 18メソッド到達可能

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
- 結果: **pass** 2026-12-01T21:52:10+09:00 — describe_plugins: methods=25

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

- kind: `logic_fn` / source: `__init__.py:57`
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

### logic_fn.__init__.py:log_message — log_message

- kind: `logic_fn` / source: `__init__.py:41`
- signature: `log_message(message, level=…)`
- 要約: QGIS のログメッセージタブに出力
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn___init___py_log_message["呼出元"] --> H_logic_fn___init___py_log_message["log_message"]
  H_logic_fn___init___py_log_message --> R_logic_fn___init___py_log_message["QGIS/ランタイムAPI"]
  R_logic_fn___init___py_log_message --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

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

### logic_fn.plugin.py:log_message — log_message

- kind: `logic_fn` / source: `plugin.py:59`
- signature: `log_message(message, level=…)`
- 要約: QGIS のログメッセージタブに出力
- needs_runtime=True / standalone_ok=False

```mermaid
flowchart LR
  E_logic_fn_plugin_py_log_message["呼出元"] --> H_logic_fn_plugin_py_log_message["log_message"]
  H_logic_fn_plugin_py_log_message --> R_logic_fn_plugin_py_log_message["QGIS/ランタイムAPI"]
  R_logic_fn_plugin_py_log_message --> OUT["結果"]
```

- 検証: 単独= / 連携=pyeval で属性実在+必要なら呼出
- 結果: **pass** 2026-12-01T21:52:10+09:00 — 属性/シンボル実在確認(pyeval)

## 検証マトリクス

| 機能 | kind | 単独 | 連携 | 結果 |
|---|---|---|---|---|
| entry_point.__init__.py:classFactory | entry_point | - | ○ | pass |
| action.GeoReport.initGui | action | - | ○ | pass |
| action.GeoReport.run | action | - | ○ | pass |
| action.GeoReport.unload | action | - | ○ | pass |
| dialog.LayoutFileSelectDialog | dialog | - | ○ | pass |
| dialog.LayoutSelectorDialog | dialog | - | ○ | pass |
| ui.GeoReport._on_dock_visibility_changed | ui_control | - | ○ | pass |
| ui.LayoutFileSelectDialog.on_file_double_clicked | ui_control | - | ○ | pass |
| ui.LayoutFileSelectDialog.on_selection_changed | ui_control | - | ○ | pass |
| ui.LayoutSelectorDialog._on_layouts_changed | ui_control | - | ○ | pass |
| ui.LayoutSelectorDialog.on_item_selected | ui_control | - | ○ | pass |
| ui.LayoutSelectorDialog.on_layout_selected | ui_control | - | ○ | pass |
| ui.LayoutSelectorDialog.on_property_changed | ui_control | - | ○ | pass |
| ui.LayoutSelectorDialog.on_tab_changed | ui_control | - | ○ | pass |
| bridge.addStandardLayout | bridge_method | - | ○ | pass |
| bridge.closePanel | bridge_method | - | ○ | pass |
| bridge.createLayout | bridge_method | - | ○ | pass |
| bridge.duplicateLayout | bridge_method | - | ○ | pass |
| bridge.itemProperties | bridge_method | - | ○ | pass |
| bridge.layoutInfo | bridge_method | - | ○ | pass |
| bridge.listItems | bridge_method | - | ○ | pass |
| bridge.listLayouts | bridge_method | - | ○ | pass |
| bridge.listPropertyFiles | bridge_method | - | ○ | pass |
| bridge.listStandardLayouts | bridge_method | - | ○ | pass |
| bridge.loadLayoutProperties | bridge_method | - | ○ | pass |
| bridge.manageLayouts | bridge_method | - | ○ | pass |
| bridge.openLayoutManager | bridge_method | - | ○ | pass |
| bridge.openPanel | bridge_method | - | ○ | pass |
| bridge.pluginInfo | bridge_method | - | ○ | pass |
| bridge.previewLayout | bridge_method | - | ○ | pass |
| bridge.previewThumbnails | bridge_method | - | ○ | pass |
| bridge.printOptions | bridge_method | - | ○ | pass |
| bridge.refresh | bridge_method | - | ○ | pass |
| bridge.removeLayout | bridge_method | - | ○ | pass |
| bridge.renameLayout | bridge_method | - | ○ | pass |
| bridge.saveLayoutProperties | bridge_method | - | ○ | pass |
| bridge.selectLayout | bridge_method | - | ○ | pass |
| bridge.setItemProperties | bridge_method | - | ○ | pass |
| bridge.showPrintArea | bridge_method | - | ○ | pass |
| bridge.status | bridge_method | - | ○ | pass |
| ai.bridge_route | ai_integration | - | ○ | pass |
| ai.catalog | ai_integration | - | ○ | pass |
| ai.pluginInfo | ai_integration | - | ○ | pass |
| logic_fn.__init__.py:classFactory | logic_fn | - | ○ | removed |
| logic_fn.__init__.py:log_message | logic_fn | - | ○ | pass |
| logic_fn.i18n_json.py:catalog | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:install_translator | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:lang_code | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:lookup | logic_fn | - | ○ | removed |
| logic_fn.i18n_json.py:translate_text | logic_fn | - | ○ | removed |
| logic_fn.plugin.py:log_message | logic_fn | - | ○ | pass |