document.addEventListener("DOMContentLoaded", function () {
    const locationScript = document.getElementById("location-options");
    const locationOptions = locationScript ? JSON.parse(locationScript.textContent) : [];

    const countrySelect = document.querySelector('[name="country"]');
    const stateSelect = document.getElementById("state");
    const districtSelect = document.getElementById("district");
    const pincodeSelect = document.getElementById("pincode");

    function filterSelectOptions() {
        const country = countrySelect.value;
        const state = stateSelect.value;

        const matchingDistricts = locationOptions.filter(
            (item) =>
                (!country || item.district__state__country__name === country) &&
                (!state || item.district__state__name === state)
        );

        const selectedDistrict = districtSelect.value;
        const selectedPincode = pincodeSelect.value;

        [...districtSelect.options].forEach((option) => {
            if (!option.value) return;
            const districtLocation = matchingDistricts.find(
                (item) => item.district__name === option.value
            );
            option.hidden = !districtLocation;
        });

        pincodeSelect.innerHTML = '<option value="">Select PIN Code</option>';
        [
            ...new Set(
                matchingDistricts
                    .filter((item) => !districtSelect.value || item.district__name === districtSelect.value)
                    .map((item) => item.pincode)
            ),
        ]
            .sort()
            .forEach((pincode) => pincodeSelect.add(new Option(pincode, pincode)));

        if ([...pincodeSelect.options].some((option) => option.value === selectedPincode)) {
            pincodeSelect.value = selectedPincode;
        }

        if (
            districtSelect.value &&
            selectedDistrict &&
            !matchingDistricts.some((item) => item.district__name === districtSelect.value)
        ) {
            districtSelect.value = "";
        }
    }

    function filterStatesAndDistricts() {
        const country = countrySelect.value;
        [...stateSelect.options].forEach((option) => {
            if (!option.value) return;
            option.hidden = Boolean(country) && option.dataset.country !== country;
        });

        if (
            stateSelect.value &&
            stateSelect.options[stateSelect.selectedIndex]?.dataset.country !== country
        ) {
            stateSelect.value = "";
            districtSelect.value = "";
            pincodeSelect.value = "";
        }
        filterSelectOptions();
    }

    if (countrySelect && stateSelect && districtSelect && pincodeSelect) {
        countrySelect.addEventListener("change", function () {
            stateSelect.value = "";
            districtSelect.value = "";
            pincodeSelect.value = "";
            filterStatesAndDistricts();
        });

        stateSelect.addEventListener("change", function () {
            districtSelect.value = "";
            pincodeSelect.value = "";

            const state = stateSelect.value;
            [...districtSelect.options].forEach((option) => {
                if (!option.value) return;
                option.hidden = option.dataset.state !== state;
            });
            filterSelectOptions();
        });

        districtSelect.addEventListener("change", filterSelectOptions);

        pincodeSelect.addEventListener("change", function () {
            const location = locationOptions.find((item) => item.pincode === pincodeSelect.value);
            if (!location) return;

            countrySelect.value = location.district__state__country__name;
            stateSelect.value = location.district__state__name;
            [...districtSelect.options].forEach((option) => {
                option.hidden = option.value && option.value !== location.district__name;
            });
            districtSelect.value = location.district__name;
        });

        filterStatesAndDistricts();
    }

    const signupForm = document.getElementById("signup-form");
    if (!signupForm) return;

    const passwordInput = signupForm.querySelector('[name="password"]');
    const confirmPasswordInput = signupForm.querySelector('[name="confirm_password"]');
    const usernameInput = signupForm.querySelector('[name="username"]');
    const emailInput = signupForm.querySelector('[name="email"]');
    const mobileInput = signupForm.querySelector('[name="mobile_number"]');
    const dateOfBirthInput = signupForm.querySelector('[name="date_of_birth"]');

    dateOfBirthInput.max = new Date().toISOString().split("T")[0];

    function validateUsername() {
        const value = usernameInput.value.trim();
        if (value.length < 3 || value.length > 30) {
            usernameInput.setCustomValidity("Username must be between 3 and 30 characters.");
        } else if (!/^[A-Za-z0-9_.-]+$/.test(value)) {
            usernameInput.setCustomValidity(
                "Username can contain only letters, numbers, dots, underscores, and hyphens."
            );
        } else {
            usernameInput.setCustomValidity("");
        }
    }

    function validateEmail() {
        const value = emailInput.value.trim();
        emailInput.setCustomValidity(
            /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) ? "" : "Enter a valid email address."
        );
    }

    function validateMobile() {
        const value = mobileInput.value.replace(/[\s()-]/g, "");
        mobileInput.setCustomValidity(
            /^[0-9]{10,15}$/.test(value)
                ? ""
                : "Enter a valid mobile number with 10 to 15 digits."
        );
    }

    function validatePassword() {
        const password = passwordInput.value;
        passwordInput.setCustomValidity(
            password.length < 8 ? "Password must be at least 8 characters." : ""
        );

        confirmPasswordInput.setCustomValidity(
            confirmPasswordInput.value === password && confirmPasswordInput.value
                ? ""
                : "Passwords do not match."
        );
    }

    function validateDateOfBirth() {
        if (!dateOfBirthInput.value) {
            dateOfBirthInput.setCustomValidity("Date of birth is required.");
        } else if (dateOfBirthInput.value > dateOfBirthInput.max) {
            dateOfBirthInput.setCustomValidity("Date of birth cannot be in the future.");
        } else {
            dateOfBirthInput.setCustomValidity("");
        }
    }

    usernameInput.addEventListener("input", validateUsername);
    emailInput.addEventListener("input", validateEmail);
    mobileInput.addEventListener("input", validateMobile);
    passwordInput.addEventListener("input", validatePassword);
    confirmPasswordInput.addEventListener("input", validatePassword);
    dateOfBirthInput.addEventListener("input", validateDateOfBirth);

    signupForm.addEventListener("submit", function (event) {
        signupForm.querySelectorAll("input, select").forEach((field) => {
            if (field.type !== "password" && field.value && typeof field.value === "string") {
                field.value = field.value.trim();
            }
        });

        validateUsername();
        validateEmail();
        validateMobile();
        validatePassword();
        validateDateOfBirth();

        if (!signupForm.checkValidity()) {
            event.preventDefault();
            signupForm.reportValidity();
        }
    });
});
