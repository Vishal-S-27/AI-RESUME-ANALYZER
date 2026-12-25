<?php
session_start();
require_once "config.php";

// ==============================
// Check Login
// ==============================

if (!isset($_SESSION["user_id"])) {
    header("Location: login.html");
    exit();
}

$user_id = $_SESSION["user_id"];
$fullname = $_SESSION["fullname"];

// ==============================
// Get Resume History
// ==============================

$sql = "SELECT
            resumes.file_name,
            analysis.resume_score,
            analysis.ats_score,
            analysis.analyzed_at
        FROM resumes
        INNER JOIN analysis
        ON resumes.id = analysis.resume_id
        WHERE resumes.user_id = ?
        ORDER BY analysis.analyzed_at DESC";

$stmt = $conn->prepare($sql);
$stmt->bind_param("i", $user_id);
$stmt->execute();

$result = $stmt->get_result();
?>

<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Dashboard</title>

<link rel="stylesheet"
href="css/style.css">

</head>

<body>

<header>

<h1>AI Resume Analyzer</h1>

<p>User Dashboard</p>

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

<div class="card">

<h2>

Welcome,
<?php echo htmlspecialchars($fullname); ?>

</h2>

<br>

<p>

You can upload your resume and view
all previous analyses here.

</p>

<br>

<a href="upload.html">

<button>

Upload New Resume

</button>

</a>

</div>

<div class="card">

<h2>

Previous Resume Analysis

</h2>

<?php

if($result->num_rows>0){

?>

<table>

<tr>

<th>Resume</th>

<th>Resume Score</th>

<th>ATS Score</th>

<th>Date</th>

</tr>

<?php

while($row=$result->fetch_assoc()){

?>

<tr>

<td>

<?php echo htmlspecialchars($row["file_name"]); ?>

</td>

<td>

<?php echo $row["resume_score"]; ?>

</td>

<td>

<?php echo $row["ats_score"]; ?>

</td>

<td>

<?php echo $row["analyzed_at"]; ?>

</td>

</tr>

<?php

}

?>

</table>

<?php

}else{

echo "<br>No resumes analyzed yet.";

}

?>

</div>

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