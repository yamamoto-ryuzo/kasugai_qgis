# -*- coding: utf-8 -*-
"""Embedded out-of-process KASUGAI Canvas viewer for QGIS.

QGIS 4's in-process Qt WebEngine cannot use WebGL because QGIS forces the Qt
Quick software adaptation. This controller therefore starts a separate
Python/QApplication process (canvas_embed_host.py), receives its native Win32
window id, and embeds that foreign window into the QGIS map-canvas area with
native Win32 window reparenting.
"""

import ctypes
import json
import os
import shutil
import sys
import tempfile
import urllib.parse
from ctypes import wintypes

from qgis.PyQt.QtCore import QObject, QProcess, Qt, QTimer
from qgis.PyQt.QtWidgets import QDockWidget, QWidget


_USER32 = None


def _user32():
    global _USER32
    if _USER32 is not None:
        return _USER32
    if os.name != "nt":
        return None
    u = ctypes.WinDLL("user32", use_last_error=True)
    u.IsWindow.argtypes = [wintypes.HWND]
    u.IsWindow.restype = wintypes.BOOL
    u.GetParent.argtypes = [wintypes.HWND]
    u.GetParent.restype = wintypes.HWND
    u.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
    u.SetParent.restype = wintypes.HWND
    u.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    u.GetWindowLongW.restype = ctypes.c_uint32
    u.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_uint32]
    u.SetWindowLongW.restype = ctypes.c_uint32
    u.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.UINT]
    u.SetWindowPos.restype = wintypes.BOOL
    _USER32 = u
    return _USER32


def _collapse_canvas_panel_url(url):
    parts = urllib.parse.urlsplit(url)
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    if not any(key.lower() == "panel" for key, _value in query):
        query.append(("panel", "collapsed"))
    return urllib.parse.urlunsplit((
        parts.scheme, parts.netloc, parts.path,
        urllib.parse.urlencode(query), parts.fragment))


class EmbeddedCanvasController(QObject):
    """Lifecycle owner of the external Canvas process and embedded window."""

    def __init__(self, plugin):
        super().__init__(plugin.iface.mainWindow())
        self.plugin = plugin
        self.iface = plugin.iface
        self.process = None
        self.report_path = ""
        self.work_dir = ""
        self.host_widget = None
        self.child_hwnd = None
        self._candidate_hwnd = None
        self._candidate_count = 0
        self._embed_attempts = 0
        self._last_overlay_geometry = None
        self._last_child_size = None
        self.overlay = None
        self.dock = None
        self._render_flag_before = None
        self.mode = "overlay"
        self.engine = "cesium"
        self.url = ""
        self.win_id = None
        self.webgl = None
        self.webgl_renderer = ""
        self.panel_collapsed = None
        self.child_state = ""
        self.last_error = ""
        self.state = "closed"
        self._closing = False

        self.poll_timer = QTimer(self)
        self.poll_timer.setInterval(120)
        self.poll_timer.timeout.connect(self._poll_report)

        self.geometry_timer = QTimer(self)
        self.geometry_timer.setInterval(80)
        self.geometry_timer.timeout.connect(self._sync_frame)

    # ---------- public API ----------

    def open(self, engine="cesium", mode="overlay"):
        """Start/replace the embedded Canvas view."""
        requested_engine = engine or "cesium"
        requested_mode = "dock" if str(mode).lower() == "dock" else "overlay"
        desired_url = None
        if (self.state in ("starting", "active") and self.process is not None
                and self.process.state() != QProcess.ProcessState.NotRunning
                and self.engine == requested_engine
                and self.mode == requested_mode):
            try:
                desired_url = self.plugin._live_url(requested_engine)
                if desired_url:
                    desired_url = _collapse_canvas_panel_url(desired_url)
            except Exception:  # nosec B110  # URL再判定失敗時は再起動へ退く
                desired_url = None
            if desired_url and desired_url == self.url:
                return True
        self.close()
        self._closing = False
        self.engine = requested_engine
        self.mode = requested_mode
        self.last_error = ""

        if os.name != "nt":
            self.last_error = "embedded Canvas view is currently Windows-only"
            self.state = "error"
            return False

        try:
            self.plugin.server_manager.start_http_server()
        except Exception:  # nosec B110  # 設計上の許容
            pass
        if desired_url is None:
            desired_url = self.plugin._live_url(self.engine)
        if not desired_url:
            self.last_error = "HTTP server is not running"
            self.state = "error"
            return False
        self.url = _collapse_canvas_panel_url(desired_url)

        ctl = getattr(self.plugin, "_live_sync", None)
        if ctl is not None:
            try:
                ctl.set_view_active(True)
            except Exception:  # nosec B110  # 設計上の許容
                pass

        if self.mode == "overlay":
            self._suspend_2d_rendering()

        python_exe = self._find_pythonw()
        if not python_exe:
            self.last_error = "QGIS Python runtime (pythonw.exe) was not found"
            self.state = "error"
            self._restore_qgis_view_state()
            return False

        script = os.path.join(self.plugin.plugin_dir, "canvas_embed_host.py")
        if not os.path.isfile(script):
            self.last_error = "canvas_embed_host.py was not found"
            self.state = "error"
            self._restore_qgis_view_state()
            return False

        self.work_dir = tempfile.mkdtemp(prefix="geo_webview_canvas_")
        self.report_path = os.path.join(self.work_dir, "report.json")

        self.process = QProcess(self)
        self.process.setProcessChannelMode(
            QProcess.ProcessChannelMode.MergedChannels)
        self.process.errorOccurred.connect(self._process_error)
        self.process.finished.connect(self._process_finished)
        self.state = "starting"
        self.process.start(python_exe, [
            script,
            "--url", self.url,
            "--report-file", self.report_path,
            "--parent-pid", str(os.getpid()),
            "--title", "KASUGAI Canvas Live",
        ])
        if not self.process.waitForStarted(5000):
            self.last_error = "failed to start Canvas host process"
            self.state = "error"
            self._restore_qgis_view_state()
            self._cleanup_process_files()
            return False
        self.poll_timer.setInterval(120)
        self.poll_timer.start()
        return True

    def close(self):
        """Close the embedded view and terminate the helper process."""
        self._closing = True
        self.poll_timer.stop()
        self.geometry_timer.stop()

        process = self.process
        if process is not None:
            try:
                process.errorOccurred.disconnect(self._process_error)
            except Exception:  # nosec B110  # 設計上の許容
                pass
            try:
                process.finished.disconnect(self._process_finished)
            except Exception:  # nosec B110  # 設計上の許容
                pass

        if process is not None and process.state() != QProcess.ProcessState.NotRunning:
            process.kill()
            process.waitForFinished(300)

        self._release_widgets()
        self._restore_qgis_view_state()
        if process is not None:
            try:
                process.deleteLater()
            except Exception:  # nosec B110  # 設計上の許容
                pass
        self.process = None
        self.win_id = None
        self.webgl = None
        self.webgl_renderer = ""
        self.panel_collapsed = None
        self.child_state = ""
        self._candidate_hwnd = None
        self._candidate_count = 0
        self._embed_attempts = 0
        self._last_overlay_geometry = None
        self._last_child_size = None
        self.state = "closed"
        self._closing = False
        self._cleanup_process_files()

    def status(self):
        return {
            "state": self.state,
            "mode": self.mode,
            "engine": self.engine,
            "url": self.url,
            "pid": int(self.process.processId()) if self.process else None,
            "winId": self.win_id,
            "webgl": self.webgl,
            "webglRenderer": self.webgl_renderer or None,
            "panelCollapsed": self.panel_collapsed,
            "childState": self.child_state,
            "panelsHidden": 0,
            "mapCanvasRenderingPaused": self._render_flag_before is not None,
            "error": self.last_error or None,
        }

    # ---------- embedding ----------

    def _poll_report(self):
        if not self.report_path or not os.path.isfile(self.report_path):
            return
        try:
            with open(self.report_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return
        self.child_state = str(data.get("state") or "")
        if data.get("error"):
            self.last_error = str(data.get("error"))
        if "webgl" in data:
            self.webgl = bool(data.get("webgl"))
        if "webglRenderer" in data:
            self.webgl_renderer = str(data.get("webglRenderer") or "")
        if "panelCollapsed" in data:
            self.panel_collapsed = bool(data.get("panelCollapsed"))
        win_id = data.get("winId")
        if win_id:
            try:
                win_id = int(win_id)
            except Exception:
                win_id = 0
            if win_id and self._is_valid_hwnd(win_id):
                should_embed = False
                if self.child_hwnd and win_id != self.child_hwnd:
                    should_embed = True
                elif not self.child_hwnd:
                    if win_id == self._candidate_hwnd:
                        self._candidate_count += 1
                    else:
                        self._candidate_hwnd = win_id
                        self._candidate_count = 1
                    should_embed = self._candidate_count >= 2
                if should_embed:
                    try:
                        self._embed_window(win_id)
                        self._embed_attempts = 0
                    except Exception as e:
                        self._embed_attempts += 1
                        self.last_error = "embed failed: {0}".format(e)
                        if self._embed_attempts >= 5:
                            self.state = "error"
                            self.close()
                            return
        if self.child_state == "error":
            err = self.last_error
            self.close()
            self.last_error = err
            self.state = "error"
        elif self.child_hwnd:
            self.state = "active"
            if (self.webgl is not None and self.panel_collapsed is not None
                    and self.poll_timer.interval() < 500):
                self.poll_timer.setInterval(500)

    @staticmethod
    def _is_valid_hwnd(hwnd):
        try:
            user32 = _user32()
            return bool(user32 and user32.IsWindow(int(hwnd)))
        except Exception:
            return False

    def _embed_window(self, win_id):
        """Reparent the helper process HWND into a native Qt host widget."""
        if self.host_widget is None:
            if self.mode == "dock":
                self.host_widget = QWidget()
                self.host_widget.setObjectName("geoWebviewCanvasMainHost")
                self.host_widget.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
                self.host_widget.setMinimumSize(360, 240)
                self.dock = QDockWidget(
                    self.plugin.tr("Open Canvas Main View"),
                    self.iface.mainWindow())
                self.dock.setObjectName("geoWebviewCanvasMainDock")
                self.dock.setWidget(self.host_widget)
                self.iface.addDockWidget(
                    Qt.DockWidgetArea.RightDockWidgetArea, self.dock)
                self.dock.show()
            else:
                canvas = self.iface.mapCanvas()
                parent = canvas.parentWidget() or self.iface.mainWindow().centralWidget()
                self.overlay = QWidget(parent)
                self.overlay.setObjectName("geoWebviewCanvasMainOverlay")
                self.overlay.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
                self.overlay.setMinimumSize(50, 50)
                self.overlay.show()
                self.overlay.raise_()
                self.host_widget = self.overlay
                self._sync_overlay_geometry()

        # winId() forces creation of a native HWND for the host widget.
        host_hwnd = int(self.host_widget.winId())
        self._win32_reparent(int(win_id), host_hwnd)
        self.win_id = win_id
        self.child_hwnd = int(win_id)
        self.last_error = ""
        self._last_child_size = None
        self.geometry_timer.start()
        self._sync_frame()
        self.state = "active"

    @staticmethod
    def _win32_reparent(child_hwnd, host_hwnd):
        """Win32 SetParent with child-window style normalization."""
        user32 = _user32()
        if user32 is None:
            raise RuntimeError("Win32 user32 is unavailable")
        gwl_style = -16
        ws_visible = 0x10000000
        ws_child = 0x40000000
        ws_popup = 0x80000000
        ws_caption = 0x00C00000
        ws_thickframe = 0x00040000
        ws_sysmenu = 0x00080000
        ws_minimizebox = 0x00020000
        ws_maximizebox = 0x00010000
        ws_clipchildren = 0x02000000
        ws_clipsiblings = 0x04000000
        swp_nomove = 0x0002
        swp_nosize = 0x0001
        swp_nozorder = 0x0004
        swp_noactivate = 0x0010
        swp_framechanged = 0x0020

        ctypes.set_last_error(0)
        if not user32.SetParent(child_hwnd, host_hwnd):
            err = ctypes.get_last_error()
            raise RuntimeError("Win32 SetParent failed (error {0})".format(err))

        style = int(user32.GetWindowLongW(child_hwnd, gwl_style))
        style &= ~(ws_popup | ws_caption | ws_thickframe | ws_sysmenu |
                   ws_minimizebox | ws_maximizebox)
        style |= (ws_child | ws_visible | ws_clipchildren | ws_clipsiblings)
        ctypes.set_last_error(0)
        user32.SetWindowLongW(child_hwnd, gwl_style, style)
        user32.SetWindowPos(
            child_hwnd, 0, 0, 0, 0, 0,
            swp_nomove | swp_nosize | swp_nozorder |
            swp_noactivate | swp_framechanged)
        if int(user32.GetParent(child_hwnd) or 0) != int(host_hwnd):
            raise RuntimeError("Win32 SetParent did not attach the Canvas window")

    def _sync_frame(self):
        self._sync_overlay_geometry()
        self._sync_child_window()

    def _sync_child_window(self):
        if not self.child_hwnd or self.host_widget is None:
            return
        try:
            user32 = _user32()
            if user32 is None:
                return
            dpr = float(self.host_widget.devicePixelRatioF() or 1.0)
            width = max(1, int(round(self.host_widget.width() * dpr)))
            height = max(1, int(round(self.host_widget.height() * dpr)))
            swp_nozorder = 0x0004
            swp_noactivate = 0x0010
            swp_showwindow = 0x0040
            size_key = (width, height)
            if size_key == self._last_child_size:
                return
            user32.SetWindowPos(
                self.child_hwnd, 0, 0, 0, width, height,
                swp_nozorder | swp_noactivate | swp_showwindow)
            self._last_child_size = size_key
        except Exception:  # nosec B110  # 設計上の許容
            pass

    def _sync_overlay_geometry(self):
        if self.overlay is None or self.mode != "overlay":
            return
        try:
            canvas = self.iface.mapCanvas()
            parent = self.overlay.parentWidget()
            if canvas is None or parent is None:
                return
            geom = canvas.geometry()
            if geom.isValid() and geom.width() > 0 and geom.height() > 0:
                key = (geom.x(), geom.y(), geom.width(), geom.height())
                if key == self._last_overlay_geometry:
                    return
                self.overlay.setGeometry(geom)
                self.overlay.raise_()
                self._last_overlay_geometry = key
        except RuntimeError:
            pass
        except Exception:  # nosec B110  # 設計上の許容
            pass

    def _suspend_2d_rendering(self):
        try:
            canvas = self.iface.mapCanvas()
            if canvas is None:
                return
            if self._render_flag_before is None:
                try:
                    self._render_flag_before = bool(canvas.renderFlag())
                except Exception:
                    self._render_flag_before = True
            try:
                canvas.stopRendering()
            except Exception:  # nosec B110  # 設計上の許容
                pass
            canvas.setRenderFlag(False)
        except Exception:  # nosec B110  # 設計上の許容
            pass

    def _restore_2d_rendering(self):
        if self._render_flag_before is None:
            return
        try:
            canvas = self.iface.mapCanvas()
            if canvas is not None:
                canvas.setRenderFlag(bool(self._render_flag_before))
                if self._render_flag_before:
                    canvas.refresh()
        except RuntimeError:
            pass
        except Exception:  # nosec B110  # 設計上の許容
            pass
        self._render_flag_before = None

    def _restore_qgis_view_state(self):
        self._restore_2d_rendering()

    def _release_widgets(self):
        try:
            self.geometry_timer.stop()
        except Exception:  # nosec B110  # 設計上の許容
            pass
        if self.dock is not None:
            try:
                self.iface.removeDockWidget(self.dock)
            except Exception:  # nosec B110  # 設計上の許容
                pass
            try:
                self.dock.deleteLater()
            except Exception:  # nosec B110  # 設計上の許容
                pass
            self.dock = None
        for w in (self.overlay, self.host_widget):
            if w is not None:
                try:
                    w.hide()
                    w.deleteLater()
                except Exception:  # nosec B110  # 設計上の許容
                    pass
        self.overlay = None
        self.host_widget = None
        self.child_hwnd = None

    def _process_error(self, error):
        if self._closing:
            return
        self.last_error = "Canvas host process error: {0}".format(error)
        self.state = "error"

    def _process_finished(self, exit_code, exit_status):
        if not self._closing:
            self.child_state = "exited"
            if self.state != "error":
                self.last_error = "Canvas host process exited ({0})".format(exit_code)
                self.state = "error"
        self._release_widgets()
        self._restore_qgis_view_state()

    def _cleanup_process_files(self):
        if not self.work_dir:
            return
        try:
            shutil.rmtree(self.work_dir, ignore_errors=True)
        except Exception:  # nosec B110  # 設計上の許容
            pass
        self.work_dir = ""
        self.report_path = ""

    @staticmethod
    def _find_pythonw():
        candidates = []

        def add(path):
            if not path:
                return
            try:
                path = os.path.abspath(path)
            except Exception:
                return
            if os.path.isfile(path) and path not in candidates:
                candidates.append(path)

        # OSGeo4W: <root>/apps/Python312/pythonw.exe. In the QGIS process
        # OSGEO4W_ROOT/QGIS_PREFIX_PATH normally point at the install tree.
        for root in (os.environ.get("OSGEO4W_ROOT"),
                     os.environ.get("QGIS_PREFIX_PATH")):
            if root:
                root = os.path.normpath(root)
                for base in (root, os.path.dirname(root)):
                    add(os.path.join(base, "apps", "Python312", "pythonw.exe"))
                    add(os.path.join(base, "apps", "Python313", "pythonw.exe"))

        for exe in (getattr(sys, "_base_executable", ""),
                    getattr(sys, "base_executable", ""),
                    sys.executable):
            if exe and os.path.basename(exe).lower().startswith("python"):
                add(exe)
            if exe:
                exe_dir = os.path.dirname(os.path.abspath(exe))
                install_root = os.path.dirname(exe_dir)
                add(os.path.join(install_root, "apps", "Python312", "pythonw.exe"))
                add(os.path.join(install_root, "apps", "Python313", "pythonw.exe"))
                add(os.path.join(exe_dir, "pythonw.exe"))

        for name in ("pythonw.exe", "pythonw"):
            found = shutil.which(name)
            if found:
                add(found)
        return candidates[0] if candidates else ""
