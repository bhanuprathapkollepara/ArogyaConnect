document.addEventListener("DOMContentLoaded", function () {
    const loginForm = document.getElementById("login-form");
    if (!loginForm) return;

    const loginEmail = loginForm.querySelector('[name="email"]');
    const loginPassword = loginForm.querySelector('[name="password"]');

    function validateLoginEmail() {
        loginEmail.setCustomValidity(
            /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(loginEmail.value.trim())
                ? ""
                : "Enter a valid email address."
        );
    }

    function validateLoginPassword() {
        loginPassword.setCustomValidity(
            loginPassword.value.length > 0 ? "" : "Password is required."
        );
    }

    loginEmail.addEventListener("input", validateLoginEmail);
    loginPassword.addEventListener("input", validateLoginPassword);

    loginForm.addEventListener("submit", function (event) {
        loginEmail.value = loginEmail.value.trim();
        validateLoginEmail();
        validateLoginPassword();

        if (!loginForm.checkValidity()) {
            event.preventDefault();
            loginForm.reportValidity();
        }
    });
});
