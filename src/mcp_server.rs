//! kasugai_qgis 自身の MCP サーバー（POST /mcp、Streamable HTTP / JSON-RPC 2.0）。
//!
//! 既存 REST API を外部 AI から発見・実行できるようにする薄いブリッジ。
//! 個別ツールに加えて `rest_request` で同一プロセスの公開 REST API を
//! loopback 経由で呼べるため、新しい REST エンドポイント追加時も制御面が追従する。
use axum::extract::State;
use axum::http::StatusCode;
use axum::response::{IntoResponse, Json, Response};
use serde_json::{json, Value};

use crate::AppState;

const MCP_PROTOCOL_VERSION: &str = "2025-06-18";

fn rpc_result(id: Value, result: Value) -> Json<Value> {
    Json(json!({ "jsonrpc": "2.0", "id": id, "result": result }))
}

fn rpc_error(id: Value, code: i64, message: &str) -> Json<Value> {
    Json(json!({
        "jsonrpc": "2.0",
        "id": id,
        "error": { "code": code, "message": message }
    }))
}

fn tool_text(id: Value, text: String, is_error: bool) -> Json<Value> {
    rpc_result(
        id,
        json!({
            "content": [{ "type": "text", "text": text }],
            "isError": is_error
        }),
    )
}

fn tools_definition() -> Value {
    json!([
        {
            "name": "qgis_server_info",
            "description": "kasugai_qgis のバージョン、設定フォルダ、プロジェクトルート、API/MCP エンドポイントを取得します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_get_settings",
            "description": "QGIS ランチャーの現在設定を取得します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_save_settings",
            "description": "QGIS ランチャー設定を保存します。settings には /settings API と同じ JSON オブジェクトを指定します。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "settings": { "type": "object", "description": "保存する設定 JSON" }
                },
                "required": ["settings"]
            }
        },
        {
            "name": "qgis_list_qgis_versions",
            "description": "検出された QGIS/QField 実行環境の一覧を取得します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_list_profiles",
            "description": "利用可能な QGIS プロファイル一覧を取得します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_list_projects",
            "description": "起動対象として検出された QGIS プロジェクト一覧を取得します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_launch_qgis",
            "description": "指定プロファイル・プロジェクト・実行ファイルで QGIS/QField を起動します。MCP 経由では省略時 keep_server=true で起動後も API を維持します。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "profile": { "type": "string", "description": "QGIS プロファイル名" },
                    "project_paths": { "type": "array", "items": { "type": "string" }, "description": "開くプロジェクトパス" },
                    "executable": { "type": "string", "description": "QGIS/QField 実行ファイル識別子またはパス" },
                    "role": { "type": "string", "description": "ユーザーロール（Viewer/Editor/Administrator 等）" },
                    "keep_server": { "type": "boolean", "description": "QGIS 起動後もランチャー API を維持するか。MCP 経由では省略時 true" }
                },
                "required": ["profile", "project_paths", "executable", "role"]
            }
        },
        {
            "name": "qgis_list_processes",
            "description": "このランチャー経由で起動した QGIS プロセス一覧を取得します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_kill_process",
            "description": "このランチャー経由で起動した QGIS プロセスを PID 指定で終了します。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "pid": { "type": "integer", "description": "終了する QGIS プロセス ID" }
                },
                "required": ["pid"]
            }
        },
        {
            "name": "qgis_plugin_repo_sync",
            "description": "配布プロファイル内プラグインを QGIS プラグインリポジトリと同期します。force=true で間隔を無視します。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "force": { "type": "boolean", "description": "確認間隔を無視して同期するか" }
                }
            }
        },
        {
            "name": "qgis_server_stop",
            "description": "kasugai_qgis API サーバーを停止します。",
            "inputSchema": { "type": "object", "properties": {}, "additionalProperties": false }
        },
        {
            "name": "qgis_rest_request",
            "description": "kasugai_qgis の公開 REST API を実行します。path は同一サーバー内の / 始まりのパスのみ指定できます。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "method": { "type": "string", "enum": ["GET", "POST"], "description": "HTTP メソッド（既定 GET）" },
                    "path": { "type": "string", "description": "/settings や /api/processes など、同一サーバー内のパス" },
                    "body": { "description": "POST JSON ボディ" },
                    "query": { "type": "object", "description": "URL クエリ" }
                },
                "required": ["path"]
            }
        }
    ])
}

fn validate_local_path(path: &str) -> Result<(), String> {
    if !path.starts_with('/') || path.starts_with("//") || path.contains("://") {
        return Err("path は同一サーバー内の / 始まりのパスを指定してください".into());
    }
    Ok(())
}

async fn rest_request(state: &AppState, args: &Value) -> Result<String, String> {
    let method = args
        .get("method")
        .and_then(Value::as_str)
        .unwrap_or("GET")
        .to_ascii_uppercase();
    if method != "GET" && method != "POST" {
        return Err("method には GET または POST を指定してください".into());
    }
    let path = args
        .get("path")
        .and_then(Value::as_str)
        .ok_or("path は必須です")?;
    validate_local_path(path)?;

    let url = format!("http://127.0.0.1:{}{}", state.port, path);
    let client = reqwest::Client::builder()
        .timeout(std::time::Duration::from_secs(120))
        .build()
        .map_err(|e| e.to_string())?;
    let mut request = client.request(
        if method == "POST" {
            reqwest::Method::POST
        } else {
            reqwest::Method::GET
        },
        url,
    );
    if let Some(query) = args.get("query").and_then(Value::as_object) {
        let pairs: Vec<(String, String)> = query
            .iter()
            .map(|(k, v)| {
                let value = match v {
                    Value::String(s) => s.clone(),
                    other => other.to_string(),
                };
                (k.clone(), value)
            })
            .collect();
        request = request.query(&pairs);
    }
    if let Some(body) = args.get("body") {
        if method != "POST" {
            return Err("body を指定するときは method=POST にしてください".into());
        }
        request = request.json(body);
    } else if method == "POST" {
        request = request.json(&json!({}));
    }

    let response = request.send().await.map_err(|e| e.to_string())?;
    let status = response.status().as_u16();
    let text = response.text().await.map_err(|e| e.to_string())?;
    let body = serde_json::from_str::<Value>(&text).unwrap_or(Value::String(text));
    serde_json::to_string_pretty(&json!({ "status": status, "body": body }))
        .map_err(|e| e.to_string())
}

async fn call_tool(state: &AppState, name: &str, args: &Value) -> Result<String, String> {
    // ツール名は tools/list で `qgis_<操作>` 規約として公開する。
    // 破壊的変更を避けるため、旧名（接頭辞なし）での呼び出しも受理する
    let name = name.strip_prefix("qgis_").unwrap_or(name);
    match name {
        "server_info" => serde_json::to_string_pretty(&json!({
            "name": "kasugai_qgis",
            "version": env!("CARGO_PKG_VERSION"),
            "apiBase": format!("http://127.0.0.1:{}", state.port),
            "mcp": format!("http://127.0.0.1:{}/mcp", state.port),
            "settings_dir": state.settings_dir,
            "project_root_dir": state.project_root_dir,
            "notes": [
                "REST の POST /launch は省略時自動停止するが、MCP qgis_launch_qgis は省略時 keep_server=true で継続制御できる",
                "起動後の QGIS 内部制御は geo_driver / QGIS Live Harness 側の MCP/REST を使う",
                "ツール名は qgis_<操作> 規約。旧名（接頭辞なし）も引き続き呼び出せます"
            ]
        }))
        .map_err(|e| e.to_string()),
        "get_settings" => rest_request(state, &json!({ "method": "GET", "path": "/settings" })).await,
        "save_settings" => {
            let settings = args.get("settings").cloned().ok_or("settings は必須です")?;
            rest_request(state, &json!({ "method": "POST", "path": "/settings", "body": settings })).await
        }
        "list_qgis_versions" => rest_request(state, &json!({ "method": "GET", "path": "/qgis" })).await,
        "list_profiles" => rest_request(state, &json!({ "method": "GET", "path": "/profiles" })).await,
        "list_projects" => rest_request(state, &json!({ "method": "GET", "path": "/projects" })).await,
        "launch_qgis" => {
            for key in ["profile", "project_paths", "executable", "role"] {
                if args.get(key).is_none() {
                    return Err(format!("{} は必須です", key));
                }
            }
            let mut body = args.clone();
            if body.get("keep_server").is_none() {
                body["keep_server"] = json!(true);
            }
            rest_request(state, &json!({ "method": "POST", "path": "/launch", "body": body })).await
        }
        "list_processes" => rest_request(state, &json!({ "method": "GET", "path": "/api/processes" })).await,
        "kill_process" => {
            let pid = args.get("pid").and_then(Value::as_u64).ok_or("pid は必須です")?;
            rest_request(state, &json!({ "method": "POST", "path": format!("/api/processes/{}/kill", pid) })).await
        }
        "plugin_repo_sync" => {
            if args.get("force").and_then(Value::as_bool).unwrap_or(false) {
                rest_request(state, &json!({ "method": "POST", "path": "/api/plugin-repo-sync" })).await
            } else {
                rest_request(state, &json!({ "method": "GET", "path": "/api/plugin-repo-sync" })).await
            }
        }
        "server_stop" => rest_request(state, &json!({ "method": "POST", "path": "/api/v1/server/stop" })).await,
        "rest_request" => rest_request(state, args).await,
        _ => Err(format!("未知のツールです: {}", name)),
    }
}

pub async fn handle(State(state): State<AppState>, Json(body): Json<Value>) -> Response {
    let method = body.get("method").and_then(Value::as_str).unwrap_or("");
    let id = body.get("id").cloned();

    // 通知（id なし）は 202 Accepted で受理する
    let Some(id) = id else {
        return StatusCode::ACCEPTED.into_response();
    };

    match method {
        "initialize" => rpc_result(
            id,
            json!({
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": { "tools": {} },
                "serverInfo": {
                    "name": "kasugai_qgis",
                    "version": env!("CARGO_PKG_VERSION")
                }
            }),
        )
        .into_response(),
        "ping" => rpc_result(id, json!({})).into_response(),
        "tools/list" => rpc_result(id, json!({ "tools": tools_definition() })).into_response(),
        "tools/call" => {
            let params = body.get("params").cloned().unwrap_or(json!({}));
            let name = params.get("name").and_then(Value::as_str).unwrap_or("");
            let default_args = json!({});
            let args = params.get("arguments").unwrap_or(&default_args);
            match call_tool(&state, name, args).await {
                Ok(text) => tool_text(id, text, false).into_response(),
                Err(err) => tool_text(id, err, true).into_response(),
            }
        }
        _ => rpc_error(id, -32601, &format!("Method not found: {}", method)).into_response(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{Arc, Mutex};

    fn test_state() -> AppState {
        AppState {
            settings_dir: "test-settings".into(),
            project_root_dir: "test-projects".into(),
            progress: Arc::new(Mutex::new(Vec::new())),
            update_check_enabled: false,
            port: 18500,
        }
    }

    #[tokio::test]
    async fn initialize_returns_server_info() {
        let response = handle(
            State(test_state()),
            Json(json!({ "jsonrpc": "2.0", "id": 1, "method": "initialize" })),
        )
        .await;
        assert_eq!(response.status(), StatusCode::OK);
    }

    #[test]
    fn tools_include_rest_bridge_and_launcher_operations() {
        let tools = tools_definition();
        let names: Vec<&str> = tools
            .as_array()
            .unwrap()
            .iter()
            .filter_map(|tool| tool.get("name").and_then(Value::as_str))
            .collect();
        for expected in [
            "qgis_server_info",
            "qgis_get_settings",
            "qgis_save_settings",
            "qgis_list_qgis_versions",
            "qgis_list_profiles",
            "qgis_list_projects",
            "qgis_launch_qgis",
            "qgis_list_processes",
            "qgis_kill_process",
            "qgis_plugin_repo_sync",
            "qgis_server_stop",
            "qgis_rest_request",
        ] {
            assert!(names.contains(&expected), "missing tool: {}", expected);
        }
        // 全ツールが app_<操作> 規約（snake_case + qgis_ 接頭）に従う
        for n in &names {
            assert!(n.starts_with("qgis_"), "non-conforming tool name: {}", n);
        }
    }

    #[test]
    fn local_path_validation_rejects_external_urls() {
        assert!(validate_local_path("/settings").is_ok());
        assert!(validate_local_path("https://example.com/settings").is_err());
        assert!(validate_local_path("//example.com/settings").is_err());
    }
}
