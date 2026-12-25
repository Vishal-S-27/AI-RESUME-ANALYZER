<?php
session_start();
require_once "config.php";

// =====================================
// Check Login
// =====================================

if (!isset($_SESSION["user_id"])) {
    header("Location: login.html");
    exit();
}

// =====================================
// Check Request
// =====================================

if ($_SERVER["REQUEST_METHOD"] != "POST") {
    header("Location: upload.html");
    exit();
}

// =====================================
// Check File
// =====================================

if (!isset($_FILES["resume"])) {
    die("No file uploaded.");
}

$file = $_FILES["resume"];

// =====================================
// Upload Error
// =====================================

if ($file["error"] != 0) {
    die("Upload failed.");
}

// =====================================
// File Size (5 MB)
// =====================================

$maxSize = 5 * 1024 * 1024;

if ($file["size"] > $maxSize) {
    die("File size exceeds 5 MB.");
}

// =====================================
// Allowed Extensions
// =====================================

$extension = strtolower(
    pathinfo($file["name"], PATHINFO_EXTENSION)
);

$allowed = array("pdf", "docx");

if (!in_array($extension, $allowed)) {
    die("Only PDF and DOCX files are allowed.");
}

// =====================================
// Create Unique File Name
// =====================================

$newFileName = time() . "_" . basename($file["name"]);

$uploadPath = "uploads/" . $newFileName;

// =====================================
// Move File
// =====================================

if (!move_uploaded_file($file["tmp_name"], $uploadPath)) {
    die("Unable to save file.");
}

// =====================================
// Save to Database
// =====================================

$user_id = $_SESSION["user_id"];

$sql = "INSERT INTO resumes
(user_id, file_name, file_path)
VALUES (?, ?, ?)";

$stmt = $conn->prepare($sql);

$stmt->bind_param(
    "iss",
    $user_id,
    $newFileName,
    $uploadPath
);

if ($stmt->execute()) {

    $resume_id = $stmt->insert_id;

    header(
        "Location: analyze.php?resume_id=" . $resume_id
    );

    exit();

} else {

    die("Database error.");

}

$stmt->close();
$conn->close();

?>