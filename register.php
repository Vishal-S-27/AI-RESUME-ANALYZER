<?php
session_start();
require_once "config.php";

// ======================================
// Check Request Method
// ======================================

if ($_SERVER["REQUEST_METHOD"] != "POST") {
    header("Location: register.html");
    exit();
}

// ======================================
// Get Form Data
// ======================================

$fullname = trim($_POST["fullname"]);
$email = trim($_POST["email"]);
$password = $_POST["password"];
$confirmPassword = $_POST["confirmPassword"];

// ======================================
// Server-side Validation
// ======================================

if (
    empty($fullname) ||
    empty($email) ||
    empty($password) ||
    empty($confirmPassword)
) {
    die("All fields are required.");
}

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    die("Invalid email format.");
}

if (strlen($password) < 6) {
    die("Password must be at least 6 characters.");
}

if ($password != $confirmPassword) {
    die("Passwords do not match.");
}

// ======================================
// Check Existing Email
// ======================================

$sql = "SELECT id FROM users WHERE email = ?";

$stmt = $conn->prepare($sql);

$stmt->bind_param("s", $email);

$stmt->execute();

$result = $stmt->get_result();

if ($result->num_rows > 0) {

    die("Email already exists.");

}

$stmt->close();

// ======================================
// Hash Password
// ======================================

$hashedPassword = password_hash($password, PASSWORD_DEFAULT);

// ======================================
// Insert User
// ======================================

$sql = "INSERT INTO users(fullname,email,password)
        VALUES(?,?,?)";

$stmt = $conn->prepare($sql);

$stmt->bind_param(
    "sss",
    $fullname,
    $email,
    $hashedPassword
);

if ($stmt->execute()) {

    echo "<script>

    alert('Registration Successful');

    window.location='login.html';

    </script>";

} else {

    echo "Registration Failed.";

}

$stmt->close();

$conn->close();

?>