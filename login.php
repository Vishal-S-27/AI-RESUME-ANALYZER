<?php
session_start();
require_once "config.php";

// ======================================
// Check Request Method
// ======================================

if ($_SERVER["REQUEST_METHOD"] != "POST") {
    header("Location: login.html");
    exit();
}

// ======================================
// Get Form Data
// ======================================

$email = trim($_POST["email"]);
$password = $_POST["password"];

// ======================================
// Validate Input
// ======================================

if (empty($email) || empty($password)) {
    die("Email and Password are required.");
}

// ======================================
// Find User
// ======================================

$sql = "SELECT id, fullname, password
        FROM users
        WHERE email = ?";

$stmt = $conn->prepare($sql);

$stmt->bind_param("s", $email);

$stmt->execute();

$result = $stmt->get_result();

// ======================================
// Check User Exists
// ======================================

if ($result->num_rows == 1) {

    $user = $result->fetch_assoc();

    // Verify Password

    if (password_verify($password, $user["password"])) {

        // Create Session

        $_SESSION["user_id"] = $user["id"];
        $_SESSION["fullname"] = $user["fullname"];
        $_SESSION["email"] = $email;

        header("Location: dashboard.php");
        exit();

    } else {

        echo "<script>
                alert('Incorrect password.');
                window.location='login.html';
              </script>";

    }

} else {

    echo "<script>
            alert('User does not exist.');
            window.location='login.html';
          </script>";

}

$stmt->close();
$conn->close();

?>