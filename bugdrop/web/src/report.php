<?php
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $url = $_POST['url'] ?? '';
    if (filter_var($url, FILTER_VALIDATE_URL) && (strpos($url, 'http://localhost') === 0 || strpos($url, 'http://127.0.0.1') === 0)) {
        $bot_url = "http://localhost:3000/visit";
        $options = [
            'http' => [
                'header'  => "Content-type: application/x-www-form-urlencoded\r\n",
                'method'  => 'POST',
                'content' => http_build_query(['url' => $url])
            ]
        ];
        $context  = stream_context_create($options);
        file_get_contents($bot_url, false, $context);
        $message = "Admin is reviewing your URL.";
    } else {
        $message = "Invalid URL, Only localhost allowed";
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Report</title>
</head>
<body style="text-align: center; padding: 50px; font-family: sans-serif;">
    <h2>Report the Vulnerability</h2>
    <?php if (isset($message)) echo "<p><b>" . htmlspecialchars($message) . "</b></p>"; ?>
    <form method="POST">
        <label for="url">URL to report:</label><br><br>
        <input type="text" id="url" name="url" placeholder="http://localhost" style="width: 300px;"><br><br>
        <input type="submit" value="Send to Admin">
    </form>
    <br>
    <a href="/">Back</a>
</body>
</html>
