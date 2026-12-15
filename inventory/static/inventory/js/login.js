const password = document.getElementById("id_password");
const toggle = document.getElementById("togglePassword");
const eye = document.getElementById("iconEye");
const eyeOff = document.getElementById("iconEyeOff");

toggle.addEventListener("click", function () {
    const isHidden = password.type === "password";

    password.type = isHidden ? "text" : "password";
    eye.hidden = isHidden;
    eyeOff.hidden = !isHidden;
});
