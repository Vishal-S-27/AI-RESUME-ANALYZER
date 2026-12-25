<?php

session_start();

// Remove all session variables
$_SESSION = array();

// Destroy session
session_destroy();

// Redirect to Home Page
header("Location: index.html");
exit();

?>