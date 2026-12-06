<?php
/* 數學練習（家用版）：把作答紀錄存在 NAS 的 records 資料夾（JSON 檔），讓 iPad、Android 平板、筆電共用。
 * 不需要資料庫。records 資料夾必須讓網頁伺服器（http 使用者）可以寫入。
 *
 *   GET  api.php?action=ping                 檢查設定
 *   GET  api.php?action=load&p=kid          讀取全部紀錄
 *   POST api.php?action=attempts&p=kid      新增作答（{items:[...]}，可一次多筆，重複 aid 會略過）
 *   POST api.php?action=review&p=kid        家長改判（{aid, correct}）
 *   POST api.php?action=templates&p=kid     儲存筆跡樣本（{templates:{...}}）
 *   POST api.php?action=delete&p=kid        刪除作答紀錄（{aids:[...]}），連同手寫圖片
 *   POST api.php?action=progress&p=kid      寫到一半的進度（{items:{key:{...,ts}}}，ts 較新的才寫入；{del:1} 代表寫完或重來）
 *   POST api.php?action=settings&p=kid      家長設定（{settings:{round:10}}）
 */
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

$dir = __DIR__ . '/records';
$imgDir = $dir . '/img';

function out($a, $code = 200) {
  http_response_code($code);
  echo json_encode($a, JSON_UNESCAPED_UNICODE);
  exit;
}

$action = isset($_GET['action']) ? $_GET['action'] : 'load';
$profile = preg_replace('/[^a-zA-Z0-9_-]/', '', isset($_GET['p']) ? $_GET['p'] : 'kid');
if ($profile === '') $profile = 'kid';
$file = "$dir/$profile.json";

if (!is_dir($dir)) @mkdir($dir, 0775, true);
if (!is_dir($imgDir)) @mkdir($imgDir, 0775, true);
$writable = is_dir($dir) && is_writable($dir);

if ($action === 'ping') {
  out(['ok' => true, 'php' => PHP_VERSION, 'writable' => $writable, 'imgWritable' => is_dir($imgDir) && is_writable($imgDir)]);
}

function emptyData() { return ['attempts' => [], 'templates' => new stdClass(), 'progress' => new stdClass(), 'settings' => new stdClass(), 'updated' => 0]; }

if ($action === 'load') {
  if (!file_exists($file)) out(['ok' => true, 'writable' => $writable, 'data' => emptyData()]);
  $raw = file_get_contents($file);
  $data = json_decode($raw, true);
  if (!is_array($data)) out(['ok' => false, 'error' => '紀錄檔讀不懂（可能損壞），請看 records 資料夾'], 500);
  foreach (['templates', 'progress', 'settings'] as $k) if (empty($data[$k])) $data[$k] = new stdClass();
  out(['ok' => true, 'writable' => $writable, 'data' => $data]);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(['ok' => false, 'error' => '需要 POST'], 405);
if (!$writable) out(['ok' => false, 'error' => 'records 資料夾沒有寫入權限，請照設定說明開啟 http 的讀寫權限'], 500);

$body = json_decode(file_get_contents('php://input'), true);
if (!is_array($body)) out(['ok' => false, 'error' => '資料格式錯誤'], 400);

// 用檔案鎖避免兩台平板同時寫入時互相覆蓋
$fp = fopen($file, 'c+');
if (!$fp) out(['ok' => false, 'error' => '無法開啟紀錄檔'], 500);
flock($fp, LOCK_EX);
$raw = stream_get_contents($fp);
$data = $raw ? json_decode($raw, true) : null;
if (!is_array($data)) {
  if ($raw) @copy($file, $file . '.broken-' . date('Ymd-His'));
  $data = ['attempts' => [], 'templates' => [], 'updated' => 0];
}
if (!isset($data['attempts'])) $data['attempts'] = [];
if (!isset($data['templates']) || !is_array($data['templates'])) $data['templates'] = [];
if (!isset($data['progress']) || !is_array($data['progress'])) $data['progress'] = [];
if (!isset($data['settings']) || !is_array($data['settings'])) $data['settings'] = [];

$result = ['ok' => true];

if ($action === 'attempts') {
  $items = isset($body['items']) && is_array($body['items']) ? $body['items'] : [];
  $have = [];
  foreach ($data['attempts'] as $a) $have[$a['aid']] = true;
  $added = 0;
  foreach ($items as $it) {
    if (!is_array($it) || empty($it['aid'])) continue;
    $aid = preg_replace('/[^a-zA-Z0-9_-]/', '', $it['aid']);
    if ($aid === '' || isset($have[$aid])) continue;
    $it['aid'] = $aid;
    // 手寫圖片另存成 PNG 檔，紀錄裡只放路徑
    foreach (['img', 'img2'] as $k) {
      if (!empty($it[$k]) && strpos($it[$k], 'data:image/png;base64,') === 0) {
        $bin = base64_decode(substr($it[$k], 22));
        if ($bin !== false && strlen($bin) < 3000000) {
          $name = "img/{$profile}-{$aid}-{$k}.png";
          file_put_contents("$dir/$name", $bin);
          $it[$k] = "records/$name";
        } else unset($it[$k]);
      }
    }
    $data['attempts'][] = $it;
    $have[$aid] = true;
    $added++;
  }
  $result['added'] = $added;
} elseif ($action === 'review') {
  $aid = isset($body['aid']) ? $body['aid'] : '';
  foreach ($data['attempts'] as &$a) {
    if ($a['aid'] === $aid) { $a['correct'] = !empty($body['correct']); $a['reviewed'] = time(); $a['pending'] = false; }
  }
  unset($a);
} elseif ($action === 'delete') {
  $del = [];
  foreach ((isset($body['aids']) && is_array($body['aids']) ? $body['aids'] : []) as $x) $del[(string)$x] = true;
  $keep = [];
  $n = 0;
  foreach ($data['attempts'] as $a) {
    if (isset($del[$a['aid']])) {
      foreach (['img', 'img2'] as $k) {
        if (!empty($a[$k]) && preg_match('#^records/(img/[a-zA-Z0-9_-]+\.png)$#', $a[$k], $m)) @unlink("$dir/" . $m[1]);
      }
      $n++;
    } else $keep[] = $a;
  }
  $data['attempts'] = $keep;
  $result['deleted'] = $n;
} elseif ($action === 'progress') {
  $items = isset($body['items']) && is_array($body['items']) ? $body['items'] : [];
  foreach ($items as $k => $v) {
    $k = preg_replace('/[^a-zA-Z0-9_|.\-]/u', '', (string)$k);
    if ($k === '' || !is_array($v) || strlen(json_encode($v)) > 20000) continue;
    $old = isset($data['progress'][$k]) ? $data['progress'][$k] : null;
    if ($old && isset($old['ts'], $v['ts']) && $old['ts'] > $v['ts']) continue;   // 別台裝置有更新的進度
    $data['progress'][$k] = $v;
  }
  // 寫完或重來的標記放一個月後清掉
  foreach ($data['progress'] as $k => $v) if (!empty($v['del']) && isset($v['ts']) && $v['ts'] < (time() - 30 * 86400) * 1000) unset($data['progress'][$k]);
} elseif ($action === 'settings') {
  foreach ((isset($body['settings']) && is_array($body['settings']) ? $body['settings'] : []) as $k => $v) {
    if (preg_match('/^[a-zA-Z0-9_]{1,30}$/', $k) && (is_scalar($v) || $v === null)) $data['settings'][$k] = $v;
  }
} elseif ($action === 'templates') {
  $data['templates'] = isset($body['templates']) && is_array($body['templates']) ? $body['templates'] : [];
} else {
  flock($fp, LOCK_UN); fclose($fp);
  out(['ok' => false, 'error' => '不認識的動作'], 400);
}

$data['updated'] = time();
foreach (['templates', 'progress', 'settings'] as $k) if (empty($data[$k])) $data[$k] = new stdClass();
ftruncate($fp, 0);
rewind($fp);
fwrite($fp, json_encode($data, JSON_UNESCAPED_UNICODE));
fflush($fp);
flock($fp, LOCK_UN);
fclose($fp);
out($result);
