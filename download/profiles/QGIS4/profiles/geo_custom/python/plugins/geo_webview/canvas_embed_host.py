# -*- coding: utf-8 -*-
"""Out-of-process Qt WebEngine host for KASUGAI Canvas.

This script intentionally runs outside the QGIS process.  QGIS 4 forces the
Qt Quick software adaptation in-process, which disables Chromium GPU/WebGL;
a separate Python/QApplication process has a normal scene graph and can use
hardware WebGL.  The parent QGIS plugin embeds this process's top-level
window through QWindow.fromWinId().
"""

import argparse
import ctypes
import json
import os
import sys
import time
import traceback
import urllib.parse


def _sanitize_chromium_flags():
    """Remove inherited flags that are invalid for this child process."""
    os.environ.pop("QTWEBENGINE_REMOTE_DEBUGGING", None)
    key = "QTWEBENGINE_CHROMIUM_FLAGS"
    raw = os.environ.get(key, "")
    blocked = {
        "--disable-gpu",
        "--disable-gpu-compositing",
        "--use-gl=disabled",
    }
    flags = [x for x in raw.split() if x not in blocked]
    if flags:
        os.environ[key] = " ".join(flags)
    else:
        os.environ.pop(key, None)


_PROFILE_MUTEX_HANDLE = None


def _profile_storage_name():
    base = "geo_webview_embed"
    if os.name != "nt":
        return base
    global _PROFILE_MUTEX_HANDLE
    try:
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.argtypes = [
            wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
        kernel32.CreateMutexW.restype = wintypes.HANDLE
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        for index in range(4):
            name = base if index == 0 else "{0}_{1}".format(base, index + 1)
            handle = kernel32.CreateMutexW(
                None, True, "Local\\" + name)
            err = ctypes.get_last_error()
            if handle and err != 183:
                _PROFILE_MUTEX_HANDLE = handle
                return name
            if handle:
                kernel32.CloseHandle(handle)
    except Exception:  # nosec B110  # 設計上の許容
        pass
    return "{0}_{1}".format(base, os.getpid())


def _write_json(path, payload):
    tmp = ""
    try:
        payload = dict(payload)
        payload["time"] = time.time()
        tmp = "{0}.{1}.{2}.tmp".format(path, os.getpid(), time.time_ns())
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        last_error = None
        for attempt in range(8):
            try:
                os.replace(tmp, path)
                tmp = ""
                return
            except OSError as e:
                last_error = e
                time.sleep(0.01 * (attempt + 1))
        if last_error:
            raise last_error
    except Exception:  # nosec B110  # 設計上の許容
        pass
    finally:
        if tmp:
            try:
                os.remove(tmp)
            except OSError:  # nosec B110  # 設計上の許容
                pass


def _wants_collapsed_panel(url):
    try:
        query = urllib.parse.parse_qsl(
            urllib.parse.urlsplit(url).query, keep_blank_values=True)
        return any(key.lower() == "panel" and
                   value.lower() in ("collapsed", "minimized", "minimised")
                   for key, value in query)
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--report-file", required=True)
    parser.add_argument("--parent-pid", default="")
    parser.add_argument("--title", default="KASUGAI Canvas Live")
    args = parser.parse_args()

    # Qt WebEngine reads these variables during QApplication/WebEngine
    # initialization, so sanitize before importing Qt modules.
    _sanitize_chromium_flags()

    try:
        from PyQt6.QtCore import QEvent, QObject, Qt, QTimer, QUrl
        from PyQt6.QtWebEngineCore import (
            QWebEnginePage, QWebEngineProfile, QWebEngineSettings)
        from PyQt6.QtWebEngineWidgets import QWebEngineView
        from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget
    except Exception as e:
        _write_json(args.report_file, {
            "ok": False, "state": "error", "pid": os.getpid(),
            "error": "Qt WebEngine import failed: {0}".format(e),
        })
        return 2

    class ActivationFilter(QObject):
        def eventFilter(self, obj, event):
            if event.type() == QEvent.Type.MouseButtonPress:
                try:
                    win = obj.window()
                    if win and win.windowHandle():
                        win.windowHandle().requestActivate()
                except Exception:  # nosec B110  # 設計上の許容
                    pass
            return False

    class CanvasWindow(QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowTitle(args.title)
            self.setWindowFlags(
                Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            self.view = QWebEngineView(self)
            layout.addWidget(self.view)
            self._activation_filter = ActivationFilter(self)
            self.view.installEventFilter(self._activation_filter)
            focus_proxy = self.view.focusProxy()
            if focus_proxy is not None:
                focus_proxy.installEventFilter(self._activation_filter)

        def closeEvent(self, event):
            _write_json(args.report_file, {
                "ok": True, "state": "closed", "pid": os.getpid(),
                "winId": int(self.winId()),
            })
            super().closeEvent(event)

    app = QApplication(sys.argv)
    win = CanvasWindow()
    state = {
        "ok": True,
        "state": "starting",
        "pid": os.getpid(),
        "url": args.url,
    }
    publish_winid = {"enabled": False}

    parent_handle = {"value": None}
    kernel32 = None
    if args.parent_pid and os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.OpenProcess.argtypes = [
                ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
            kernel32.OpenProcess.restype = ctypes.c_void_p
            kernel32.WaitForSingleObject.argtypes = [
                ctypes.c_void_p, ctypes.c_uint32]
            kernel32.WaitForSingleObject.restype = ctypes.c_uint32
            kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
            kernel32.CloseHandle.restype = ctypes.c_int
            synchronize = 0x00100000
            handle = kernel32.OpenProcess(
                synchronize, False, int(args.parent_pid))
            if handle:
                parent_handle["value"] = handle
        except Exception:  # nosec B110  # 監視失敗時は従来動作へ退く
            parent_handle["value"] = None

    def parent_alive():
        handle = parent_handle["value"]
        if not handle or kernel32 is None:
            return True
        wait_timeout = 258
        try:
            return kernel32.WaitForSingleObject(handle, 0) == wait_timeout
        except Exception:
            return True

    def close_parent_handle():
        handle = parent_handle["value"]
        parent_handle["value"] = None
        if handle and kernel32 is not None:
            try:
                kernel32.CloseHandle(handle)
            except Exception:  # nosec B110  # 設計上の許容
                pass

    def report(**extra):
        state.update(extra)
        if publish_winid["enabled"]:
            try:
                state["winId"] = int(win.winId())
            except Exception:  # nosec B110  # 設計上の許容
                pass
        else:
            state.pop("winId", None)
        _write_json(args.report_file, state)

    def probe_webgl():
        script = (
            "(function(){var c=document.createElement('canvas');"
            "var gl=c.getContext('webgl2')||c.getContext('webgl');"
            "if(!gl)return '';"
            "var d=gl.getExtension('WEBGL_debug_renderer_info');"
            "return d?gl.getParameter(d.UNMASKED_RENDERER_WEBGL):"
            "gl.getParameter(gl.RENDERER);})()")

        def done(result):
            report(webgl=bool(result), webglRenderer=str(result or ""),
                   state=state.get("state", "loaded"))

        try:
            win.view.page().runJavaScript(script, done)
        except TypeError:
            try:
                win.view.page().runJavaScript(script, 0, done)
            except Exception:  # nosec B110  # 設計上の許容
                pass
        except Exception:  # nosec B110  # 設計上の許容
            pass

    def collapse_canvas_panel():
        if not _wants_collapsed_panel(args.url):
            return
        script = (
            "(function(){var p=document.querySelector('.control-panel')||"
            "document.querySelector('#panel');if(!p)return false;"
            "p.classList.add('collapsed');"
            "var t=p.querySelector('#layer-panel-toggle,#panel-toggle');"
            "if(t){t.textContent='+';t.setAttribute('aria-label','Expand');"
            "t.title='Expand';}"
            "var nav=document.querySelector('.navigation-toolbar');"
            "if(nav){nav.classList.remove('collapsed');"
            "nav.classList.add('compass-only');}"
            "return true;})()")

        def done(result):
            report(panelCollapsed=bool(result))

        try:
            win.view.page().runJavaScript(script, done)
        except TypeError:
            try:
                win.view.page().runJavaScript(script, 0, done)
            except Exception:  # nosec B110  # 設計上の許容
                pass
        except Exception:  # nosec B110  # 設計上の許容
            pass

    def install_persistent_profile():
        """disk cache 付き profile を差し替える(初期化後・load 前)。

        Qt WebEngine の defaultProfile は off-the-record で MemoryHttpCache
        のため、プロセスを落とすたびに CDN のエンジン本体/モジュール群を
        全件落とし直していた。QGIS/PyQt6 では WebEngine 初期化前に named
        profile を作ると落ちることがあるため、show() で初期化された後、
        まだ URL を load していないここで差し替える。プロファイル作成に
        失敗した場合は従来の off-the-record profile のまま使う。
        """
        try:
            profile = QWebEngineProfile(
                _profile_storage_name(), win)
            if profile is None:
                return None
            page = QWebEnginePage(profile, win.view)
            win.view.setPage(page)
            win.web_profile = profile
            win.web_page = page
            return profile
        except Exception:  # nosec B110  # cache 有効化失敗は起動失敗にしない
            return None

    def configure_web_settings():
        settings = win.view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)

    def load_finished(ok):
        report(state="loaded" if ok else "load-error", loadOk=bool(ok))
        if ok:
            QTimer.singleShot(0, collapse_canvas_panel)
            QTimer.singleShot(0, probe_webgl)

    win.view.loadFinished.connect(load_finished)

    def poll_parent():
        try:
            if publish_winid["enabled"]:
                current_id = int(win.winId())
                if current_id and current_id != state.get("winId"):
                    report(winId=current_id)
        except Exception:  # nosec B110  # 設計上の許容
            pass
        if not parent_alive():
            report(state="parent-exited")
            app.quit()

    timer = QTimer(win)
    timer.setInterval(1000)
    timer.timeout.connect(poll_parent)
    if parent_handle["value"] is not None:
        timer.start()

    win.resize(960, 640)
    win.move(-32000, -32000)
    win.show()
    profile = install_persistent_profile()
    configure_web_settings()
    if profile is not None:
        try:
            report(webProfile=profile.storageName(),
                   webProfileOffRecord=bool(profile.isOffTheRecord()),
                   webCacheType=str(profile.httpCacheType()),
                   webCachePath=profile.cachePath())
        except Exception:  # nosec B110  # 設計上の許容
            pass
    publish_winid["enabled"] = True
    report(state="shown")
    win.view.load(QUrl(args.url))
    rc = app.exec()
    close_parent_handle()
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        err = traceback.format_exc()
        try:
            for a in sys.argv:
                if a.endswith(".json") and os.path.isdir(os.path.dirname(a)):
                    _write_json(a, {"ok": False, "state": "error", "error": err})
        except Exception:  # nosec B110  # 設計上の許容
            pass
        sys.exit(1)
