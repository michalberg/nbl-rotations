<?php // místní náhled: web z docs + skript hostingu
if (parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH) === '/nbl-zive.php') { require $_SERVER['ZIVE'] ?? getenv('ZIVE'); return true; }
return false;
