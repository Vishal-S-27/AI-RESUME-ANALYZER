/* ==========================================
   AI Resume Analyzer
   JavaScript Functions
========================================== */

/* Registration Form Validation */
function validateRegisterForm() {

    let fullname = document.getElementById("fullname").value.trim();
    let email = document.getElementById("email").value.trim();
    let password = document.getElementById("password").value;
    let confirmPassword = document.getElementById("confirmPassword").value;

    if(fullname === ""){
        alert("Please enter your full name.");
        return false;
    }

    if(email === ""){
        alert("Please enter your email.");
        return false;
    }

    if(password.length < 6){
        alert("Password must contain at least 6 characters.");
        return false;
    }

    if(password !== confirmPassword){
        alert("Passwords do not match.");
        return false;
    }

    return true;
}

/* Login Validation */
function validateLoginForm(){

    let email = document.getElementById("email").value.trim();
    let password = document.getElementById("password").value;

    if(email === ""){
        alert("Enter your email.");
        return false;
    }

    if(password === ""){
        alert("Enter your password.");
        return false;
    }

    return true;
}

/* Resume Upload Validation */
function validateUploadForm(){

    let resume = document.getElementById("resume").value;

    if(resume === ""){
        alert("Please choose a resume.");
        return false;
    }

    let extension = resume.split('.').pop().toLowerCase();

    if(extension !== "pdf" && extension !== "docx"){
        alert("Only PDF and DOCX files are allowed.");
        return false;
    }

    return true;
}

/* Show / Hide Password */
function togglePassword(inputId){

    let input = document.getElementById(inputId);

    if(input.type === "password"){
        input.type = "text";
    }else{
        input.type = "password";
    }
}

/* Confirm Before Logout */
function confirmLogout(){

    return confirm("Are you sure you want to logout?");
}

/* Display Welcome Message */
function welcomeUser(name){

    alert("Welcome " + name + "!");
}