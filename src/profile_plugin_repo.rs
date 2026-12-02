use quick_xml::events::Event;
use quick_xml::Reader;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{SystemTime, UNIX_EPOCH};
use zip::ZipArchive;

const DEFAULT_PLUGIN_REPOSITORY_URL: &str =
    "https://plugins.qgis.org/plugins/plugins.xml?qgis={qgis}";
const DEFAULT_SYNC_INTERVAL_HOURS: u64 = 24;
static TEMP_PATH_COUNTER: AtomicU64 = AtomicU64::new(0);

#[derive(Debug, Clone)]
pub struct RepoSyncConfig {
    pub allow_experimental: bool,
    pub repository_url: Option<String>,
    pub interval_hours: Option<u64>,
    pub force: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PluginUpdate {
    pub package: String,
    pub installed_version: String,
    pub repository_version: String,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct RepoSyncReport {
    pub skipped_by_interval: bool,
    pub checked_plugins: usize,
    pub updated: Vec<PluginUpdate>,
    pub errors: Vec<String>,
    #[serde(default)]
    pub finished_epoch: u64,
}

#[derive(Debug, Clone, Default)]
struct RepoPlugin {
    name: String,
    version: String,
    package: String,
    download_url: String,
    experimental: bool,
    deprecated: bool,
    qgis_minimum_version: String,
    qgis_maximum_version: String,
}

#[derive(Debug)]
struct PluginsRoot {
    path: PathBuf,
    qgis_major: Option<u32>,
}

#[derive(Serialize, Deserialize, Default)]
struct RepoSyncState {
    #[serde(default)]
    last_check_epoch: HashMap<String, u64>,
    #[serde(default)]
    last_reports: HashMap<String, RepoSyncReport>,
}

struct TempWorkDir {
    path: PathBuf,
}

impl TempWorkDir {
    fn create(parent: &Path) -> Result<Self, String> {
        let unique = TEMP_PATH_COUNTER.fetch_add(1, Ordering::Relaxed);
        let path = parent.join(format!(
            ".plugin_repo_sync_tmp_{}_{}",
            std::process::id(),
            unique
        ));
        if path.exists() {
            fs::remove_dir_all(&path)
                .map_err(|e| format!("一時フォルダ削除失敗 {}: {}", path.display(), e))?;
        }
        fs::create_dir_all(&path)
            .map_err(|e| format!("一時フォルダ作成失敗 {}: {}", path.display(), e))?;
        Ok(Self { path })
    }
}

impl Drop for TempWorkDir {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.path);
    }
}

fn now_epoch_secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

fn state_path() -> Option<PathBuf> {
    let base = env::var("LOCALAPPDATA")
        .ok()
        .filter(|s| !s.trim().is_empty())?;
    Some(
        PathBuf::from(base)
            .join("kasugai_qgis")
            .join("plugin_repo_sync_state.json"),
    )
}

fn load_state() -> RepoSyncState {
    state_path()
        .and_then(|p| fs::read_to_string(p).ok())
        .and_then(|s| serde_json::from_str::<RepoSyncState>(&s).ok())
        .unwrap_or_default()
}

fn save_state(state: &RepoSyncState) {
    let Some(path) = state_path() else { return };
    if let Some(parent) = path.parent() {
        if fs::create_dir_all(parent).is_err() {
            return;
        }
    }
    if let Ok(json) = serde_json::to_string_pretty(state) {
        let _ = fs::write(path, json);
    }
}

pub fn sync_state_for(profiles_root: &Path) -> (Option<u64>, Option<RepoSyncReport>) {
    let state = load_state();
    let key = state_key(profiles_root);
    (
        state.last_check_epoch.get(&key).copied(),
        state.last_reports.get(&key).cloned(),
    )
}

fn state_key(path: &Path) -> String {
    path.to_string_lossy()
        .replace('/', "\\")
        .to_ascii_lowercase()
}

fn is_reparse_point(path: &Path) -> bool {
    use std::os::windows::fs::MetadataExt;
    const FILE_ATTRIBUTE_REPARSE_POINT: u32 = 0x400;
    fs::symlink_metadata(path)
        .map(|m| m.file_attributes() & FILE_ATTRIBUTE_REPARSE_POINT != 0)
        .unwrap_or(false)
}

fn qgis_container_major(name: &str) -> Option<u32> {
    let upper = name.to_ascii_uppercase();
    upper.strip_prefix("QGIS")?.parse::<u32>().ok()
}

fn find_plugins_roots(profiles_root: &Path) -> Vec<PluginsRoot> {
    let mut out = Vec::new();
    let Ok(entries) = fs::read_dir(profiles_root) else {
        return out;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if !entry.file_type().map(|t| t.is_dir()).unwrap_or(false) {
            continue;
        }
        let name = entry.file_name().to_string_lossy().to_string();
        if let Some(major) = qgis_container_major(&name) {
            let profiles_dir = path.join("profiles");
            if let Ok(profiles) = fs::read_dir(&profiles_dir) {
                for profile in profiles.flatten() {
                    if !profile.file_type().map(|t| t.is_dir()).unwrap_or(false) {
                        continue;
                    }
                    let plugins = profile.path().join("python").join("plugins");
                    if plugins.is_dir() {
                        out.push(PluginsRoot {
                            path: plugins,
                            qgis_major: Some(major),
                        });
                    }
                }
            }
        } else {
            let plugins = path.join("python").join("plugins");
            if plugins.is_dir() {
                out.push(PluginsRoot {
                    path: plugins,
                    qgis_major: None,
                });
            }
        }
    }
    out
}

fn read_plugin_version(plugin_dir: &Path) -> Option<String> {
    let content = fs::read_to_string(plugin_dir.join("metadata.txt")).ok()?;
    content
        .lines()
        .map(str::trim)
        .find(|l| {
            l.get(..7)
                .map(|p| p.eq_ignore_ascii_case("version"))
                .unwrap_or(false)
        })
        .and_then(|l| l.split_once('=').map(|(_, v)| v.trim().to_string()))
        .filter(|v| !v.is_empty())
}

fn version_parts(v: &str) -> Option<Vec<u64>> {
    let mut parts = Vec::new();
    for segment in v.trim().split('.') {
        let digits: String = segment
            .trim_start_matches(|c: char| !c.is_ascii_digit())
            .chars()
            .take_while(|c| c.is_ascii_digit())
            .collect();
        if digits.is_empty() {
            return None;
        }
        parts.push(digits.parse::<u64>().ok()?);
    }
    if parts.is_empty() {
        None
    } else {
        Some(parts)
    }
}

fn compare_versions(a: &str, b: &str) -> Option<std::cmp::Ordering> {
    let av = version_parts(a)?;
    let bv = version_parts(b)?;
    for i in 0..av.len().max(bv.len()) {
        let x = av.get(i).copied().unwrap_or(0);
        let y = bv.get(i).copied().unwrap_or(0);
        if x != y {
            return Some(x.cmp(&y));
        }
    }
    Some(std::cmp::Ordering::Equal)
}

fn version_is_newer(candidate: &str, installed: &str) -> bool {
    if candidate == installed {
        return false;
    }
    compare_versions(candidate, installed)
        .map(|o| o == std::cmp::Ordering::Greater)
        .unwrap_or(false)
}

fn package_from_download_url(url: &str) -> Option<String> {
    let parts: Vec<&str> = url.split('/').filter(|p| !p.is_empty()).collect();
    let pos = parts
        .iter()
        .position(|p| p.eq_ignore_ascii_case("plugins"))?;
    parts.get(pos + 1).map(|s| s.to_string())
}

fn bool_text(value: &str) -> bool {
    matches!(
        value.trim().to_ascii_lowercase().as_str(),
        "true" | "1" | "yes"
    )
}

fn parse_repo_plugins(xml: &str) -> Result<Vec<RepoPlugin>, String> {
    let mut reader = Reader::from_str(xml);
    reader.trim_text(true);
    let mut buf = Vec::new();
    let mut plugins = Vec::new();
    let mut current: Option<RepoPlugin> = None;
    let mut current_tag: Option<String> = None;

    loop {
        match reader.read_event_into(&mut buf) {
            Ok(Event::Start(ref e)) => {
                let name = String::from_utf8_lossy(e.name().as_ref()).to_string();
                if name == "pyqgis_plugin" {
                    let mut plugin = RepoPlugin::default();
                    for attr in e.attributes().flatten() {
                        let key = String::from_utf8_lossy(attr.key.as_ref()).to_string();
                        let value = attr
                            .unescape_value()
                            .map(|v| v.into_owned())
                            .unwrap_or_default();
                        match key.as_str() {
                            "name" => plugin.name = value,
                            "version" => plugin.version = value,
                            _ => {}
                        }
                    }
                    current = Some(plugin);
                    current_tag = None;
                } else if current.is_some() {
                    current_tag = Some(name);
                }
            }
            Ok(Event::Text(ref e)) => {
                if let (Some(plugin), Some(tag)) = (current.as_mut(), current_tag.as_deref()) {
                    let value = e.unescape().unwrap_or_default().trim().to_string();
                    match tag {
                        "download_url" => {
                            plugin.download_url = value;
                            plugin.package =
                                package_from_download_url(&plugin.download_url).unwrap_or_default();
                        }
                        "experimental" => plugin.experimental = bool_text(&value),
                        "deprecated" => plugin.deprecated = bool_text(&value),
                        "qgis_minimum_version" => plugin.qgis_minimum_version = value,
                        "qgis_maximum_version" => plugin.qgis_maximum_version = value,
                        _ => {}
                    }
                }
            }
            Ok(Event::CData(ref e)) => {
                if let (Some(plugin), Some(tag)) = (current.as_mut(), current_tag.as_deref()) {
                    let value = String::from_utf8_lossy(&e.clone().into_inner())
                        .trim()
                        .to_string();
                    if tag == "download_url" {
                        plugin.download_url = value;
                        plugin.package =
                            package_from_download_url(&plugin.download_url).unwrap_or_default();
                    }
                }
            }
            Ok(Event::End(ref e)) => {
                let name = String::from_utf8_lossy(e.name().as_ref()).to_string();
                if name == "pyqgis_plugin" {
                    if let Some(plugin) = current.take() {
                        if !plugin.package.is_empty()
                            && !plugin.version.is_empty()
                            && !plugin.download_url.is_empty()
                        {
                            plugins.push(plugin);
                        }
                    }
                    current_tag = None;
                } else if current.is_some() {
                    current_tag = None;
                }
            }
            Ok(Event::Eof) => break,
            Err(e) => return Err(format!("plugins.xml パース失敗: {}", e)),
            _ => {}
        }
        buf.clear();
    }
    Ok(plugins)
}

fn numeric_version_after_qgis(path: &str) -> Option<(u32, u32)> {
    let lower = path.to_ascii_lowercase();
    let mut offset = 0usize;
    while let Some(pos) = lower[offset..].find("qgis") {
        let start = offset + pos + 4;
        let rest = &path[start..];
        let mut chars = rest.chars().peekable();
        while matches!(chars.peek(), Some(c) if c.is_whitespace() || *c == '-' || *c == '_') {
            chars.next();
        }
        let mut major = String::new();
        while matches!(chars.peek(), Some(c) if c.is_ascii_digit()) {
            major.push(chars.next().unwrap());
        }
        if !major.is_empty() {
            let mut minor = String::new();
            if matches!(chars.peek(), Some('.')) {
                chars.next();
                while matches!(chars.peek(), Some(c) if c.is_ascii_digit()) {
                    minor.push(chars.next().unwrap());
                }
            }
            if let Ok(major) = major.parse::<u32>() {
                let minor = minor.parse::<u32>().unwrap_or(0);
                return Some((major, minor));
            }
        }
        offset = start;
    }
    None
}

fn qgis_version_for_root(root_major: Option<u32>, hint: Option<&str>) -> String {
    let hinted = hint.and_then(numeric_version_after_qgis);
    match (root_major, hinted) {
        (Some(root), Some((hint_major, hint_minor))) if root == hint_major => {
            format!("{}.{}", root, hint_minor)
        }
        (Some(root), _) => format!("{}.0", root),
        (None, Some((major, minor))) => format!("{}.{}", major, minor),
        (None, None) => "4.0".to_string(),
    }
}

fn repository_url(template: Option<&str>, qgis_version: &str) -> String {
    let template = template
        .map(str::trim)
        .filter(|s| !s.is_empty())
        .unwrap_or(DEFAULT_PLUGIN_REPOSITORY_URL);
    if template.contains("{qgis}") {
        template.replace("{qgis}", qgis_version)
    } else {
        template.to_string()
    }
}

fn http_client() -> Result<reqwest::blocking::Client, String> {
    reqwest::blocking::Client::builder()
        .timeout(std::time::Duration::from_secs(180))
        .connect_timeout(std::time::Duration::from_secs(15))
        .user_agent(format!(
            "Mozilla/5.0 (compatible; kasugai_qgis/{})",
            env!("CARGO_PKG_VERSION")
        ))
        .build()
        .map_err(|e| format!("HTTP クライアント作成失敗: {}", e))
}

fn fetch_repo_plugins(
    client: &reqwest::blocking::Client,
    url: &str,
) -> Result<Vec<RepoPlugin>, String> {
    let text = client
        .get(url)
        .send()
        .map_err(|e| format!("plugins.xml 取得失敗: {}", e))?
        .error_for_status()
        .map_err(|e| format!("plugins.xml 取得失敗: {}", e))?
        .text()
        .map_err(|e| format!("plugins.xml 読み込み失敗: {}", e))?;
    parse_repo_plugins(&text)
}

fn qgis_compatible(plugin: &RepoPlugin, qgis_version: &str) -> bool {
    if !plugin.qgis_minimum_version.is_empty() {
        if compare_versions(qgis_version, &plugin.qgis_minimum_version)
            .map(|o| o == std::cmp::Ordering::Less)
            .unwrap_or(false)
        {
            return false;
        }
    }
    if !plugin.qgis_maximum_version.is_empty() {
        if compare_versions(qgis_version, &plugin.qgis_maximum_version)
            .map(|o| o == std::cmp::Ordering::Greater)
            .unwrap_or(false)
        {
            return false;
        }
    }
    true
}

fn select_latest_plugins(
    plugins: Vec<RepoPlugin>,
    allow_experimental: bool,
    qgis_version: &str,
) -> HashMap<String, RepoPlugin> {
    let mut selected: HashMap<String, RepoPlugin> = HashMap::new();
    for plugin in plugins {
        if plugin.deprecated
            || (!allow_experimental && plugin.experimental)
            || !qgis_compatible(&plugin, qgis_version)
        {
            continue;
        }
        let key = plugin.package.to_ascii_lowercase();
        let replace = match selected.get(&key) {
            None => true,
            Some(existing) => version_is_newer(&plugin.version, &existing.version),
        };
        if replace {
            selected.insert(key, plugin);
        }
    }
    selected
}

fn download_file(client: &reqwest::blocking::Client, url: &str, dest: &Path) -> Result<(), String> {
    let mut response = client
        .get(url)
        .send()
        .map_err(|e| format!("ダウンロード失敗 {}: {}", url, e))?
        .error_for_status()
        .map_err(|e| format!("ダウンロード失敗 {}: {}", url, e))?;
    let mut file = fs::File::create(dest)
        .map_err(|e| format!("ダウンロード先作成失敗 {}: {}", dest.display(), e))?;
    std::io::copy(&mut response, &mut file)
        .map_err(|e| format!("ZIP 保存失敗 {}: {}", dest.display(), e))?;
    Ok(())
}

fn extract_plugin_zip(zip_path: &Path, extract_root: &Path) -> Result<PathBuf, String> {
    let file = fs::File::open(zip_path)
        .map_err(|e| format!("ZIP オープン失敗 {}: {}", zip_path.display(), e))?;
    let mut archive = ZipArchive::new(file)
        .map_err(|e| format!("ZIP 読み込み失敗 {}: {}", zip_path.display(), e))?;
    fs::create_dir_all(extract_root)
        .map_err(|e| format!("展開先作成失敗 {}: {}", extract_root.display(), e))?;

    for i in 0..archive.len() {
        let mut entry = archive
            .by_index(i)
            .map_err(|e| format!("ZIP エントリ読み込み失敗 {}: {}", zip_path.display(), e))?;
        let Some(enclosed) = entry.enclosed_name() else {
            return Err(format!(
                "ZIP に不正なパスが含まれています: {}",
                entry.name()
            ));
        };
        let out = extract_root.join(enclosed);
        if entry.is_dir() {
            fs::create_dir_all(&out)
                .map_err(|e| format!("ZIP 展開失敗 {}: {}", out.display(), e))?;
        } else {
            if let Some(parent) = out.parent() {
                fs::create_dir_all(parent)
                    .map_err(|e| format!("ZIP 展開失敗 {}: {}", parent.display(), e))?;
            }
            let mut out_file = fs::File::create(&out)
                .map_err(|e| format!("ZIP 展開失敗 {}: {}", out.display(), e))?;
            std::io::copy(&mut entry, &mut out_file)
                .map_err(|e| format!("ZIP 展開失敗 {}: {}", out.display(), e))?;
        }
    }

    let entries: Vec<PathBuf> = fs::read_dir(extract_root)
        .map_err(|e| format!("ZIP 展開確認失敗 {}: {}", extract_root.display(), e))?
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.is_dir())
        .collect();
    if entries.len() != 1 {
        return Err("ZIP の最上位プラグインフォルダを特定できません".to_string());
    }
    let plugin_dir = entries[0].clone();
    if !plugin_dir.join("metadata.txt").exists() {
        return Err("ZIP 内に metadata.txt がありません".to_string());
    }
    Ok(plugin_dir)
}

fn replace_plugin_dir(src: &Path, dst: &Path) -> Result<(), String> {
    let Some(parent) = dst.parent() else {
        return Err(format!(
            "プラグイン置換先の親フォルダを特定できません: {}",
            dst.display()
        ));
    };
    let name = dst
        .file_name()
        .map(|s| s.to_string_lossy().to_string())
        .unwrap_or_else(|| "plugin".to_string());
    let unique = TEMP_PATH_COUNTER.fetch_add(1, Ordering::Relaxed);
    let backup = parent.join(format!(
        ".{}.plugin_repo_backup_{}_{}",
        name,
        std::process::id(),
        unique
    ));
    if backup.exists() {
        fs::remove_dir_all(&backup)
            .map_err(|e| format!("旧バックアップ削除失敗 {}: {}", backup.display(), e))?;
    }
    fs::rename(dst, &backup).map_err(|e| {
        format!(
            "プラグイン退避失敗 {} -> {}: {}",
            dst.display(),
            backup.display(),
            e
        )
    })?;
    match fs::rename(src, dst) {
        Ok(()) => {
            fs::remove_dir_all(&backup)
                .map_err(|e| format!("旧プラグイン削除失敗 {}: {}", backup.display(), e))?;
            Ok(())
        }
        Err(e) => {
            let restore = fs::rename(&backup, dst);
            match restore {
                Ok(()) => Err(format!(
                    "プラグイン配置失敗 {} -> {}: {}（旧版へ復旧しました）",
                    src.display(),
                    dst.display(),
                    e
                )),
                Err(re) => Err(format!(
                    "プラグイン配置失敗 {} -> {}: {}。旧版復旧にも失敗: {}",
                    src.display(),
                    dst.display(),
                    e,
                    re
                )),
            }
        }
    }
}

fn update_one_plugin(
    client: &reqwest::blocking::Client,
    work: &TempWorkDir,
    target: &Path,
    repo: &RepoPlugin,
) -> Result<(), String> {
    let zip_path = work.path.join("plugin.zip");
    let extract_root = work.path.join("extract");
    if extract_root.exists() {
        fs::remove_dir_all(&extract_root)
            .map_err(|e| format!("展開先削除失敗 {}: {}", extract_root.display(), e))?;
    }
    download_file(client, &repo.download_url, &zip_path)?;
    let extracted = extract_plugin_zip(&zip_path, &extract_root)?;
    let extracted_name = extracted
        .file_name()
        .map(|s| s.to_string_lossy().to_string())
        .unwrap_or_default();
    if !extracted_name.eq_ignore_ascii_case(&repo.package) {
        return Err(format!(
            "ZIP 内フォルダ {} がパッケージ名 {} と一致しません",
            extracted_name, repo.package
        ));
    }
    let extracted_version = read_plugin_version(&extracted).unwrap_or_default();
    if compare_versions(&extracted_version, &repo.version) != Some(std::cmp::Ordering::Equal) {
        return Err(format!(
            "ZIP 内バージョン {} がリポジトリ情報 {} と一致しません",
            extracted_version, repo.version
        ));
    }
    replace_plugin_dir(&extracted, target)
}

pub fn sync_distribution_profiles_now(
    profiles_root: &Path,
    qgis_version_hint: Option<&str>,
    config: &RepoSyncConfig,
) -> Result<RepoSyncReport, String> {
    let roots = find_plugins_roots(profiles_root);
    let mut report = RepoSyncReport::default();
    if roots.is_empty() {
        return Ok(report);
    }

    let client = http_client()?;
    let mut repos: HashMap<String, HashMap<String, RepoPlugin>> = HashMap::new();
    for root in &roots {
        let qgis_version = qgis_version_for_root(root.qgis_major, qgis_version_hint);
        if !repos.contains_key(&qgis_version) {
            let url = repository_url(config.repository_url.as_deref(), &qgis_version);
            let plugins = fetch_repo_plugins(&client, &url)?;
            repos.insert(
                qgis_version.clone(),
                select_latest_plugins(plugins, config.allow_experimental, &qgis_version),
            );
        }
    }

    let mut work: Option<TempWorkDir> = None;
    for root in roots {
        let qgis_version = qgis_version_for_root(root.qgis_major, qgis_version_hint);
        let Some(repo_plugins) = repos.get(&qgis_version) else {
            continue;
        };
        let Ok(entries) = fs::read_dir(&root.path) else {
            continue;
        };
        for entry in entries.flatten() {
            let target = entry.path();
            if !entry.file_type().map(|t| t.is_dir()).unwrap_or(false) || is_reparse_point(&target)
            {
                continue;
            }
            if !target.join("metadata.txt").exists() {
                continue;
            }
            report.checked_plugins += 1;
            let package = entry.file_name().to_string_lossy().to_string();
            let Some(repo) = repo_plugins.get(&package.to_ascii_lowercase()) else {
                continue;
            };
            let Some(installed_version) = read_plugin_version(&target) else {
                continue;
            };
            if !version_is_newer(&repo.version, &installed_version) {
                continue;
            }
            if work.is_none() {
                work = Some(TempWorkDir::create(profiles_root)?);
            }
            let work_ref = work.as_ref().expect("work dir must exist");
            match update_one_plugin(&client, work_ref, &target, repo) {
                Ok(()) => report.updated.push(PluginUpdate {
                    package: package.clone(),
                    installed_version,
                    repository_version: repo.version.clone(),
                }),
                Err(e) => report.errors.push(format!("{}: {}", package, e)),
            }
        }
    }
    Ok(report)
}

pub fn sync_distribution_profiles(
    profiles_root: &Path,
    qgis_version_hint: Option<&str>,
    config: &RepoSyncConfig,
) -> Result<RepoSyncReport, String> {
    let interval_hours = config.interval_hours.unwrap_or(DEFAULT_SYNC_INTERVAL_HOURS);
    if !config.force && interval_hours > 0 {
        let state = load_state();
        let key = state_key(profiles_root);
        if let Some(last) = state.last_check_epoch.get(&key) {
            let elapsed = now_epoch_secs().saturating_sub(*last);
            if elapsed < interval_hours.saturating_mul(3600) {
                return Ok(RepoSyncReport {
                    skipped_by_interval: true,
                    ..RepoSyncReport::default()
                });
            }
        }
    }

    let mut report = match sync_distribution_profiles_now(profiles_root, qgis_version_hint, config)
    {
        Ok(report) => report,
        Err(e) => {
            let finished = now_epoch_secs();
            let failed = RepoSyncReport {
                errors: vec![e.clone()],
                finished_epoch: finished,
                ..RepoSyncReport::default()
            };
            let key = state_key(profiles_root);
            let mut state = load_state();
            state.last_reports.insert(key, failed);
            save_state(&state);
            return Err(e);
        }
    };
    let finished = now_epoch_secs();
    report.finished_epoch = finished;
    let key = state_key(profiles_root);
    let mut state = load_state();
    state.last_reports.insert(key.clone(), report.clone());
    if report.errors.is_empty() {
        state.last_check_epoch.insert(key, finished);
    }
    save_state(&state);
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn version_compare_handles_v_prefix() {
        assert!(version_is_newer("v4.24.1", "v4.23.3"));
        assert!(!version_is_newer("1.0", "1.0.0"));
        assert!(version_is_newer("2026.6.12", "2026.6.2"));
    }

    #[test]
    fn package_is_extracted_from_download_url() {
        assert_eq!(
            package_from_download_url(
                "https://plugins.qgis.org/plugins/qfieldsync/version/v4.24.1/download/"
            ),
            Some("qfieldsync".to_string())
        );
    }

    #[test]
    fn parses_repo_xml() {
        let xml = r#"<?xml version="1.0"?><plugins>
            <pyqgis_plugin name="Test Plugin" version="1.2.3">
              <download_url>https://plugins.qgis.org/plugins/test_plugin/version/1.2.3/download/</download_url>
              <experimental>False</experimental>
              <deprecated>False</deprecated>
            </pyqgis_plugin>
        </plugins>"#;
        let plugins = parse_repo_plugins(xml).unwrap();
        assert_eq!(plugins.len(), 1);
        assert_eq!(plugins[0].package, "test_plugin");
        assert_eq!(plugins[0].version, "1.2.3");
    }

    #[test]
    fn stable_version_is_preferred_over_experimental() {
        let stable = RepoPlugin {
            package: "test".to_string(),
            version: "1.0".to_string(),
            experimental: false,
            ..RepoPlugin::default()
        };
        let experimental = RepoPlugin {
            package: "test".to_string(),
            version: "2.0".to_string(),
            experimental: true,
            ..RepoPlugin::default()
        };
        let selected = select_latest_plugins(vec![stable, experimental], false, "4.0");
        assert_eq!(selected["test"].version, "1.0");
    }

    #[test]
    fn incompatible_qgis_version_is_filtered() {
        let plugin = RepoPlugin {
            package: "test".to_string(),
            version: "1.0".to_string(),
            qgis_minimum_version: "4.2.0".to_string(),
            qgis_maximum_version: "4.99.0".to_string(),
            ..RepoPlugin::default()
        };
        assert!(!qgis_compatible(&plugin, "4.0"));
        assert!(qgis_compatible(&plugin, "4.2"));
    }

    #[test]
    fn qgis_version_is_major_minor() {
        assert_eq!(
            numeric_version_after_qgis(r"C:\PROGRA~1\QGIS 4.0.1\bin\qgis.bat"),
            Some((4, 0))
        );
        assert_eq!(
            qgis_version_for_root(Some(4), Some(r"C:\PROGRA~1\QGIS 4.0.1\bin\qgis.bat")),
            "4.0"
        );
    }
}
