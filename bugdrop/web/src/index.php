<?php
header("Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline';");

$name = $_GET['name'] ?? '';
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Web Ratings</title>
    <style>
        body { font-family: sans-serif; padding: 20px; text-align: center; }
        .rating-box { border: 1px solid #ccc; padding: 15px; margin: 10px auto; width: 300px; border-radius: 8px;}
        .report { margin-top: 30px;}
    </style>
</head>
<body>
    <h1>Enter your name: </h1>
    
    <form method="GET" action="/">
        <input type="text" name="name" placeholder="Enter your name..." style="width: 300px; padding: 5px;">
        <input type="submit" value="name" style="padding: 5px 15px;">
    </form>
    <br>
    
    <?php if ($name): ?>
        <h3>Hello, <?php echo $name; ?>!</h3>
    <?php endif; ?>


    <div class="report">
        <a href="/report.php">Report the vulnerability you found to the Admin</a>
    </div>
</body>
</html>
