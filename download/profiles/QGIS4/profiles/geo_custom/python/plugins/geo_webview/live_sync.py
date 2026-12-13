# -*- coding: utf-8 -*-
"""QGIS → KASUGAI Canvas Live View の変更監視コントローラ。

明示的な Live View(``/live/kasc`` を読む Canvas)が開かれた間だけ、
レイヤ編集・スタイル変更・レイヤ追加/削除・ツリー可視性変更を
デバウンスして検出し、``/live/live.json`` の rev を進める。
Canvas 側は rev 変化をポーリング(または ``liveSync`` push)で検出し、
``/live/kasc`` を再取得する。

通常の WebView/Export は静的配信専用で、ここからエクスポート先へ
差分再出力したり ``live:`` 行を埋め込んだりすることはない。
旧 ``kasugai_live_sync`` による exported WebView 自動 Live 化は廃止。

逆方向(Canvas → QGIS)は geo_webview 内蔵HTTPサーバの
``POST /live/camera``・``POST /live/selection``・
``POST /live/writeback``(表示/フィルタ/テーマ書き戻し)・
``POST /live/features``(GeoJSON→スクラッチレイヤ投入)が担う。
``suppress()`` は書き戻し適用中の往復更新を抑止するために使う。
"""

import threading
import time
from contextlib import contextmanager

from qgis.PyQt.QtCore import QObject, QTimer, QSettings
from qgis.core import QgsProject, QgsMessageLog, Qgis

DEBOUNCE_MS = 1200
SEL_DEBOUNCE_MS = 400
_PUSH_LOCK = threading.Lock()


def _push_kasugai_async(payload):
    try:
        from . import kasugai_export
        port = int(kasugai_export.get_kasugai_port())
    except Exception:  # nosec B110  # 通知失敗はポーリングへ委ねる
        return

    def worker():
        if not _PUSH_LOCK.acquire(blocking=False):
            return
        try:
            from . import kasugai_export
            if kasugai_export.detect_kasugai(port):
                kasugai_export.kasugai_command(
                    'liveSync', payload, port=port)
        except Exception:  # nosec B110  # 通知失敗はポーリングへ委ねる
            pass
        finally:
            _PUSH_LOCK.release()

    try:
        threading.Thread(target=worker, daemon=True).start()
    except Exception:  # nosec B110  # 通知失敗はポーリングへ委ねる
        pass


def _settings_bool(s, key, default):
    v = s.value(key, default)
    if isinstance(v, bool):
        return v
    return str(v).lower() in ('true', '1', 'yes')


def live_controls():
    """Canvas Live 制御フラグ(QSettings)。

    ``GET /live/state`` の ``live.controls`` として Canvas 側へ配信
    される QGIS 側正の操作状態。follow=Canvas を QGIS キャンバスへ
    追従、selection=QGIS 側選択を Canvas でハイライト表示、
    qgis_follow=QGIS キャンバスを Canvas 視点へ追従(逆方向)。
    follow と qgis_follow は双方向ループを避けるため排他で、
    両方 ON が保存されていた場合は follow(QGIS → Canvas)を優先する。
    """
    try:
        s = QSettings('GeoWebView', 'geo_webview')
        follow = _settings_bool(s, 'kasugai_live_follow', False)
        qgis_follow = _settings_bool(
            s, 'kasugai_live_qgis_follow', True)
        if follow and qgis_follow:
            qgis_follow = False
        return {
            'follow': follow,
            'selection': _settings_bool(s, 'kasugai_live_selection', True),
            'qgis_follow': qgis_follow,
        }
    except Exception:  # nosec B110  # 設計上の許容
        return {'follow': False, 'selection': True, 'qgis_follow': True}


def set_live_controls(follow=None, selection=None, qgis_follow=None):
    """Canvas Live 制御フラグを更新(QSettings)して現在値を返す。

    follow と qgis_follow は反対方向のカメラ追従なので同時には ON に
    しない。一方を ON にした場合は他方を自動的に OFF にし、双方向の
    エコー変換でビューが振動・跳躍するのを防ぐ。
    """
    s = QSettings('GeoWebView', 'geo_webview')
    cur = live_controls()
    new_follow = cur['follow'] if follow is None else bool(follow)
    new_qgis_follow = (
        cur['qgis_follow'] if qgis_follow is None else bool(qgis_follow))
    if new_follow and new_qgis_follow:
        if follow is not None and bool(follow):
            new_qgis_follow = False
        elif qgis_follow is not None and bool(qgis_follow):
            new_follow = False
        else:
            new_qgis_follow = False
    s.setValue('kasugai_live_follow', new_follow)
    if selection is not None:
        s.setValue('kasugai_live_selection', bool(selection))
    s.setValue('kasugai_live_qgis_follow', new_qgis_follow)
    return live_controls()


# レイヤシグナル名 → 変更種別。
# 'data'=地物/フィルタ変更(GeoJSON等の再出力が必要)
# 'style'=スタイル変更(.qml のみ再出力)
# 'struct'=構成変更(.kasc 構造が変わるため全再出力へ切替)
_LAYER_SIGNALS = (
    ('styleChanged', 'style'),
    ('dataChanged', 'data'),
    ('subsetStringChanged', 'data'),
    ('editCommandEnded', 'data'),
    ('featureAdded', 'data'),
    ('featureDeleted', 'data'),
    ('geometryChanged', 'data'),
    ('attributeValueChanged', 'data'),
    ('layerModified', 'data'),
    # 通常編集の確定(commitChanges)は committed* 系が確実に出る
    # (attributeValueChanged 等はバッファ経路で出ない版がある)
    ('editingStopped', 'data'),
    ('committedAttributeValuesChanges', 'data'),
    ('committedFeaturesAdded', 'data'),
    ('committedFeaturesRemoved', 'data'),
    ('committedGeometriesChanges', 'data'),
    ('nameChanged', 'struct'),
    ('rendererChanged', 'style'),
)


class LiveSyncController(QObject):
    """プロジェクト変更シグナルを監視し Live View へ rev 通知を行う。

    全シグナルは GUI スレッドで発火する。ここではエクスポートを行わず、
    /live/live.json の rev/changed だけを更新する。実データは Canvas 側が
    rev 変化を検出して /live/kasc・/live/features・/live/style から
    オンデマンド再取得する。
    """

    def __init__(self, plugin):
        super().__init__()
        self._plugin = plugin  # geo_webview plugin instance
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._flush)
        self._sel_timer = QTimer(self)
        self._sel_timer.setSingleShot(True)
        self._sel_timer.timeout.connect(self._flush_selection)
        self._pending = {}        # layer.id() -> {'data':bool,'style':bool}
        self._structural = False  # add/remove/reorder/可視性/名称変更
        self._attached_layers = set()  # python id(layer)
        self._connected = False
        self._running = False
        self._suppress = 0  # /live/writeback 適用中の変更検出抑止
        self._suppress_until = 0.0  # 書き戻し直後の遅延シグナル抑止窓(epoch)
        # 3D Canvas View 等の live ネイティブセッション中は True。
        # /live/kasc 経路で変更検出(rev 更新)を動かすためのゲート
        self.view_active = False

    def _enabled(self):
        """変更検出の有効判定。明示的な live ビュー稼働中のみ。"""
        return self.view_active

    def set_view_active(self, on):
        """live ネイティブビュー(/live/kasc 利用側)の稼働状態を切替。

        on=True で監視を開始し、以後の変更は /live/live.json の
        rev を進める(Canvas 側が
        rev 変化で /live/kasc を再取得する)。
        """
        self.view_active = bool(on)
        if on:
            self.attach()

    @contextmanager
    def suppress(self):
        """逆書き戻し(Canvas → QGIS)適用中は変更検出を抑止する。

        /live/writeback で可視性・フィルタを反映すると通常のレイヤ
        シグナルが発火するが、これは Canvas 由来の状態なので再出力
        (QGIS → Canvas への往復)は不要。抑止中に発火した変更は
        マークしない(レイヤシグナル接続自体は維持する)。
        setSubsetString 後のプロバイダ再読込等、with ブロックを出た後に
        遅れて発火するシグナルも拾わないよう、解除後も短い時間窓で
        抑止を継続する。
        """
        self._suppress += 1
        try:
            yield
        finally:
            self._suppress = max(0, self._suppress - 1)
            self._suppress_until = time.time() + 2.0

    # ---- 接続管理 ----
    def attach(self):
        """監視を開始する(Live View 稼働時に呼ばれる)。"""
        if self._connected:
            return
        self._connected = True
        project = QgsProject.instance()
        for sig_name, slot in (
                ('layersAdded', self._on_layers_added),
                ('layersRemoved', self._on_structure),
                ('readProject', self._on_project_read),
                ('cleared', self._on_project_read)):
            try:
                getattr(project, sig_name).connect(slot)
            except Exception:  # nosec B110  # 設計上の許容
                pass
        try:
            # レイヤツリー可視性・描画順の変更(layersChanged)を拾う
            self._plugin.iface.mapCanvas().layersChanged.connect(
                self._on_structure)
        except Exception:  # nosec B110  # 設計上の許容
            pass
        try:
            # ツリーの可視性トグルは layersChanged が出ない環境があるため
            # ルートノードの visibilityChanged でも拾う
            project.layerTreeRoot().visibilityChanged.connect(
                self._on_structure)
        except Exception:  # nosec B110  # 設計上の許容
            pass
        self._attach_all_layers()

    def detach(self):
        """監視を停止する。pending は破棄。"""
        self._connected = False
        self._pending.clear()
        self._structural = False
        self._timer.stop()
        self._sel_timer.stop()
        project = QgsProject.instance()
        for sig_name, slot in (
                ('layersAdded', self._on_layers_added),
                ('layersRemoved', self._on_structure),
                ('readProject', self._on_project_read),
                ('cleared', self._on_project_read)):
            try:
                getattr(project, sig_name).disconnect(slot)
            except Exception:  # nosec B110  # 設計上の許容
                pass
        try:
            self._plugin.iface.mapCanvas().layersChanged.disconnect(
                self._on_structure)
        except Exception:  # nosec B110  # 設計上の許容
            pass
        try:
            project.layerTreeRoot().visibilityChanged.disconnect(
                self._on_structure)
        except Exception:  # nosec B110  # 設計上の許容
            pass
        self._detach_all_layers()

    def _attach_all_layers(self):
        for layer in QgsProject.instance().mapLayers().values():
            self._attach_layer(layer)

    def _detach_all_layers(self):
        for layer in QgsProject.instance().mapLayers().values():
            if id(layer) in self._attached_layers:
                self._detach_layer(layer)
        self._attached_layers.clear()

    def _attach_layer(self, layer):
        key = id(layer)
        if key in self._attached_layers:
            return
        connected = False
        for sig_name, kind in _LAYER_SIGNALS:
            sig = getattr(layer, sig_name, None)
            if sig is None:
                continue
            try:
                sig.connect(
                    lambda *a, lyr=layer, k=kind: self._mark(lyr, k))
                connected = True
            except Exception:  # nosec B110  # 設計上の許容
                pass
        # QGIS → Canvas 選択同期: ベクターレイヤの選択変更を監視する
        # (rev 更新とは別系統のため _LAYER_SIGNALS とは分ける)
        sig = getattr(layer, 'selectionChanged', None)
        if sig is not None:
            try:
                sig.connect(self._on_selection_changed)
                connected = True
            except Exception:  # nosec B110  # 設計上の許容
                pass
        if connected:
            self._attached_layers.add(key)

    def _detach_layer(self, layer):
        for sig_name, _kind in _LAYER_SIGNALS:
            sig = getattr(layer, sig_name, None)
            if sig is None:
                continue
            try:
                sig.disconnect()
            except Exception:  # nosec B110  # 設計上の許容
                pass
        sig = getattr(layer, 'selectionChanged', None)
        if sig is not None:
            try:
                sig.disconnect(self._on_selection_changed)
            except Exception:  # nosec B110  # 設計上の許容
                pass
        self._attached_layers.discard(id(layer))

    # ---- シグナルハンドラ ----
    def _mark(self, layer, kind):
        if (not self._connected or not self._enabled()
                or self._suppress
                or time.time() < self._suppress_until):
            return
        if kind == 'struct':
            self._structural = True
        else:
            lid = layer.id() if layer is not None else ''
            if lid:
                ent = self._pending.setdefault(
                    lid, {'data': False, 'style': False})
                ent[kind] = True
            else:
                self._structural = True
        self._timer.start(DEBOUNCE_MS)

    def _on_structure(self, *args):
        if (not self._connected or not self._enabled()
                or self._suppress
                or time.time() < self._suppress_until):
            return
        self._structural = True
        # 追加/削除の直後はレイヤシグナル構成も追従する
        self._attach_all_layers()
        self._timer.start(DEBOUNCE_MS)

    def _on_layers_added(self, layers):
        for layer in layers or []:
            self._attach_layer(layer)
        self._on_structure()

    def _on_project_read(self, *args):
        # プロジェクト切替: 積み残しを捨てて接続を張り直す
        self._pending.clear()
        self._structural = False
        self._attached_layers.clear()
        self._attach_all_layers()

    # ---- Live rev 更新 + 通知 ----
    def _flush(self):
        if self._running or not self._connected or not self._enabled():
            return
        if not self._pending and not self._structural:
            return
        srv = getattr(self._plugin, 'server_manager', None)
        pending = self._pending
        self._pending = {}
        structural = self._structural
        self._structural = False
        changed_titles = []
        for lid, kinds in pending.items():
            lyr = QgsProject.instance().mapLayer(lid)
            changed_titles.append({
                'title': lyr.name() if lyr is not None else str(lid),
                'data': bool(kinds.get('data')),
                'style': bool(kinds.get('style')),
            })
        self._running = True
        try:
            rev = None
            if srv is not None:
                try:
                    rev = srv.live_update(
                        changed_titles, enabled=True, full=structural)
                except Exception:  # nosec B110  # 設計上の許容
                    pass
            # 稼働中の Canvas アプリへ liveSync をプッシュ(即時反映)。
            # 未稼働でも /live/live.json ポーリングで追従するため失敗は無視
            _push_kasugai_async({
                'rev': rev or int(time.time() * 1000),
                'full': bool(structural),
                'changed': [c['title'] for c in changed_titles],
            })
            QgsMessageLog.logMessage(
                'live view updated: {0}'.format(
                    'full' if structural else
                    ', '.join(c['title'] for c in changed_titles) or 'none'),
                'geo_webview', Qgis.MessageLevel.Info)
        except Exception as e:
            QgsMessageLog.logMessage(
                'live view update failed: {0}'.format(e),
                'geo_webview', Qgis.MessageLevel.Warning)
        finally:
            self._running = False

    # ---- QGIS → Canvas 選択同期 ----
    def _on_selection_changed(self, *args):
        """ベクターレイヤの selectionChanged(GUIスレッド)。デバウンスして送信。"""
        if not self._connected or not self._enabled():
            return
        self._sel_timer.start(SEL_DEBOUNCE_MS)

    def _flush_selection(self):
        """選択状態を収集し /live/state 登録 + Canvas プッシュする。"""
        if not self._connected or not self._enabled():
            return
        layers_out = []
        try:
            from qgis.core import QgsVectorLayer
            from . import kasugai_export
            title_of = {}
            for lyr, groups, _v, _tn in kasugai_export._tree_layers():
                title_of[lyr.id()] = kasugai_export._kasc_layer_title(
                    groups, lyr.name(),
                    parent_exclusive=(
                        kasugai_export._tree_node_parent_exclusive(_tn)))
            for lyr in QgsProject.instance().mapLayers().values():
                if not isinstance(lyr, QgsVectorLayer):
                    continue
                ids = list(lyr.selectedFeatureIds())
                if not ids:
                    continue
                layers_out.append({
                    'layer': title_of.get(lyr.id()) or lyr.name(),
                    'ids': ids[:500],
                    'count': len(ids),
                })
        except Exception as e:
            QgsMessageLog.logMessage(
                'live selection collect failed: {0}'.format(e),
                'geo_webview', Qgis.MessageLevel.Warning)
            return
        payload = {'layers': layers_out, 'rev': int(time.time() * 1000)}
        srv = getattr(self._plugin, 'server_manager', None)
        if srv is not None:
            try:
                srv.live_notify_qgis_selection(payload)
            except Exception:  # nosec B110  # 設計上の許容
                pass
        # 稼働中の Canvas アプリへ即時プッシュ(未稼働は /live/state で追従)
        _push_kasugai_async({'selection': payload})

    def flush(self):
        """即時同期を要求する(bridge の手動 flush 用)。"""
        if not self._connected:
            return {'ok': False, 'error': 'live sync not attached'}
        self._flush()
        return {'ok': True}

    def status(self):
        return {
            'enabled': self._enabled(),
            'view_active': self.view_active,
            'attached': self._connected,
            'running': self._running,
            'pending': len(self._pending),
            'structural': self._structural,
            'watched_layers': len(self._attached_layers),
        }
