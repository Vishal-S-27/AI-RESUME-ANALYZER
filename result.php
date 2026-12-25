<?php
session_start();
require_once "config.php";

// ==========================================
// Check Login
// ==========================================

if (!isset($_SESSION["user_id"])) {
    header("Location: login.html");
    exit();
}

// ==========================================
// Check Resume ID
// ==========================================

if (!isset($_GET["resume_id"])) {
    die("Resume ID not found.");
}

$resume_id = intval($_GET["resume_id"]);

// ==========================================
// Fetch Analysis
// ==========================================

$sql = "SELECT *
        FROM analysis
        WHERE resume_id = ?";

$stmt = $conn->prepare($sql);
$stmt->bind_param("i", $resume_id);
$stmt->execute();

$result = $stmt->get_result();

if ($result->num_rows == 0) {
    die("Analysis not found.");
}

$data = $result->fetch_assoc();

?>

<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Resume Analysis</title>

<link rel="stylesheet"
href="css/style.css">

<script src="js/script.js"></script>

</head>

<body>

<header>

<h1>AI Resume Analyzer</h1>

<p>Resume Analysis Report</p>

</header>

<nav>

<a href="dashboard.php">Dashboard</a>

<a href="upload.html">Upload Resume</a>

<a href="logout.php"
onclick="return confirmLogout();">

Logout

</a>

</nav>

<div class="container">

<!-- Candidate Information -->

<div class="card">

<h2>Candidate Information</h2>

<br>

<p>

<strong>Name:</strong>

<?php echo htmlspecialchars($data["candidate_name"]); ?>

</p>

<br>

<p>

<strong>Email:</strong>

<?php echo htmlspecialchars($data["email"]); ?>

</p>

<br>

<p>

<strong>Phone:</strong>

<?php echo htmlspecialchars($data["phone"]); ?>

</p>

</div>

<!-- Scores -->

<div class="card">

<h2>Resume Scores</h2>

<br>

<p class="score">

Resume Score

<br>

<?php echo $data["resume_score"]; ?>/100

</p>

<br>

<p class="score">

ATS Score

<br>

<?php echo $data["ats_score"]; ?>/100

</p>

</div>

<!-- Skills -->

<div class="card">

<h2>Skills Detected</h2>

<br>

<p>

<?php echo nl2br(htmlspecialchars($data["skills"])); ?>

</p>

</div>

<!-- Education -->

<div class="card">

<h2>Education</h2>

<br>

<p>

<?php echo nl2br(htmlspecialchars($data["education"])); ?>

</p>

</div>

<!-- Experience -->

<div class="card">

<h2>Experience</h2>

<br>

<p>

<?php echo nl2br(htmlspecialchars($data["experience"])); ?>

</p>

</div>

<!-- Suggestions -->

<div class="card">

<h2>AI Suggestions</h2>

<br>

<p>

<?php echo nl2br(htmlspecialchars($data["suggestions"])); ?>

</p>

</div>

<br>

<a href="dashboard.php">

<button>

Back to Dashboard

</button>

</a>

</div>

<footer>

<p>

&copy; 2026 AI Resume Analyzer

</p>

</footer>

</body>

</html>

<?php

$stmt->close();
$conn->close();

?>