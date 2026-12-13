# RESULTS — 修正課題の引き継ぎ

最終更新: 2026-12-13T12:37:51+09:00 / 更新者: kasugai_qgis 2.9.8 リリースセッション

## 未完了の課題
- なし

## 完了した課題
- [x] geo_webview 4.42.1 を同梱した kasugai_qgis 2.9.8 full update をリリースする
  - `python run.py --sync-plugins`: geo_webview 4.42.0 → 4.42.1、他8プラグイン差分なし
  - 同梱ファイル確認: `download/profiles/QGIS4/profiles/geo_custom/python/plugins/geo_webview/metadata.txt` が `version = 4.42.1`
  - `python run.py --bump 2.9.8 --full-update`: cargo release build、installer/update ZIP 作成、update.json hash 再計算、バージョン整合性 OK
  - commit `1061c92 release: 2.9.8`
  - `python run.py --tag`: tag `v2.9.8` push、GitHub Pages `update.json` version=2.9.8 / `full=true` 確認 OK
  - 生成物: `public/kasugai_qgis-setup.exe` sha256=`3780E4700C2062F8A993F53DC9FE45A7BBE9BA4C7F93E5980D28AECFA45584FE`、`public/kasugai_qgis-update.exe` sha256=`7C7942FC8303166A557516C8C9D376DE239EB42766826381C0A4FCF1D853F422`、`public/kasugai_qgis.zip` sha256=`6AC49CCF1FDC4D95053752F302419FFE6EF2135109CBCB7EC2F795AC808F5E2C`
- [x] geo_webview 4.42.0 を同梱した kasugai_qgis 2.9.7 full update をリリースする
  - `python run.py --sync-plugins`: geo_webview 4.40.1 → 4.42.0、他8プラグイン差分なし
  - 同梱ファイル確認: `download/profiles/QGIS4/profiles/geo_custom/python/plugins/geo_webview/metadata.txt` が `version = 4.42.0`、`_find_registered_dem_terrain_by_url` / `_tree_node_parent_exclusive` を含む
  - `python run.py --bump 2.9.7 --full-update`: cargo release build、installer/update ZIP 作成、update.json hash 再計算、バージョン整合性 OK
  - commit `2f2e7fb release: 2.9.7 — 同梱 geo_webview 4.42.0 更新 (full update)`
  - `python run.py --tag`: tag `v2.9.7` push、GitHub Pages `update.json` version=2.9.7 確認 OK。`full=true`
  - 生成物: `public/kasugai_qgis-setup.exe` sha256=`768135BC74686F886AACB7257AE6BD9DA05A6A1A4589E5E5EF80E7C592589362`、`public/kasugai_qgis-update.exe` sha256=`728DA5E61287C3254AAAE042F8C28351D83CB329FDC6011E349B3BCC177C8EB7`

## 外部待ち/補足

- plugins.qgis.org 側の geo_webview 4.42.0 は security validation を通り downloadable を確認済みだが、`Approved` はスタッフレビュー待ち。kasugai_qgis 同梱は Harness 正本ソースの配布であり、この外部承認を待たない
- `.devin/` は実行管理用の未追跡ディレクトリで、コミット対象外
