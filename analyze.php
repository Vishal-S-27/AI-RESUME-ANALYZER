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
// Get Resume Path
// ==========================================

$sql = "SELECT file_path
        FROM resumes
        WHERE id=?";

$stmt = $conn->prepare($sql);

$stmt->bind_param("i", $resume_id);

$stmt->execute();

$result = $stmt->get_result();

if ($result->num_rows == 0) {
    die("Resume not found.");
}

$row = $result->fetch_assoc();

$filePath = $row["file_path"];

$stmt->close();

// ==========================================
// Execute Python Script
// ==========================================

// Change this path if Python is installed elsewhere.
$python = "C:\Users\acer\AppData\Local\Python\bin\python.exe";

// Execute analyzer.py
$command = $python .
    " python/analyzer.py " .
    escapeshellarg($filePath);

$command = $python . " python/analyzer.py " . escapeshellarg($filePath);



$output = shell_exec($command . " 2>&1");



// ==========================================
// Decode JSON
// ==========================================

$data = json_decode($output, true);

if ($data === null) {
    die("<pre>Python Output:\n" . htmlspecialchars($output) . "</pre>");
}


// ==========================================
// Convert Arrays to Strings
// ==========================================

$skills = isset($data["skills"]) && is_array($data["skills"])
    ? implode(", ", $data["skills"])
    : "";

$education = isset($data["education"]) && is_array($data["education"])
    ? implode(", ", $data["education"])
    : "";

$experience = isset($data["experience"]) && is_array($data["experience"])
    ? implode(", ", $data["experience"])
    : "";

$suggestions = isset($data["suggestions"]) && is_array($data["suggestions"])
    ? implode("\n", $data["suggestions"])
    : "";

// ==========================================
// Save Analysis
// ==========================================

$sql = "INSERT INTO analysis
(
resume_id,
candidate_name,
email,
phone,
education,
experience,
skills,
resume_score,
ats_score,
suggestions
)

VALUES

(
?,
?,
?,
?,
?,
?,
?,
?,
?,
?
)";

$stmt = $conn->prepare($sql);

$stmt->bind_param(

"issssssiss",

$resume_id,

$data["candidate_name"],

$data["email"],

$data["phone"],

$education,

$experience,

$skills,

$data["resume_score"],

$data["ats_score"],

$suggestions

);

if ($stmt->execute()) {

    header("Location: result.php?resume_id=".$resume_id);

    exit();

} else {

    die("Unable to save analysis.");

}

$stmt->close();

$conn->close();

?>