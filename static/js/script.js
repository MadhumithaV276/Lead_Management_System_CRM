

document.addEventListener("DOMContentLoaded", function () {

    console.log("SmartLead JavaScript loaded!");
    console.log("Menu button:", document.getElementById("menuToggle"));
    console.log("Dropdown:", document.getElementById("dropdownMenu"));

    // Keep the remaining code here

    // 1. Navigation menu
    const menuToggle = document.getElementById("menuToggle");
    const dropdownMenu = document.getElementById("dropdownMenu");

    if (menuToggle && dropdownMenu) {

        menuToggle.addEventListener("click", function () {
            dropdownMenu.classList.toggle("show");

            menuToggle.setAttribute(
                "aria-expanded",
                dropdownMenu.classList.contains("show")
            );
        });

        document.addEventListener("click", function (event) {
            if (
                !menuToggle.contains(event.target) &&
                !dropdownMenu.contains(event.target)
            ) {
                dropdownMenu.classList.remove("show");
                menuToggle.setAttribute("aria-expanded", "false");
            }
        });
    }


    // 2. Delete confirmation
    document.querySelectorAll(".danger-link").forEach(function (link) {

        link.addEventListener("click", function (event) {

            const confirmed = window.confirm(
                "Open the delete confirmation page?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // 3. Prevent double form submission
    document.querySelectorAll(".form-panel form").forEach(function (form) {

        form.addEventListener("submit", function () {

            const button = form.querySelector('button[type="submit"]');

            if (button && form.checkValidity()) {
                button.disabled = true;
                button.textContent = "Saving...";
            }

        });

    });


    // 4. Dark mode
    const themeToggle = document.getElementById("themeToggle");

    if (themeToggle) {

        const savedTheme = localStorage.getItem("smartlead-theme");

        if (savedTheme === "dark") {
            document.body.classList.add("dark-mode");
        }

        function updateButton() {

            themeToggle.textContent =
                document.body.classList.contains("dark-mode")
                    ? "☀️ Light Mode"
                    : "🌙 Dark Mode";

        }

        updateButton();

        themeToggle.addEventListener("click", function () {

            document.body.classList.toggle("dark-mode");

            const isDark =
                document.body.classList.contains("dark-mode");

            localStorage.setItem(
                "smartlead-theme",
                isDark ? "dark" : "light"
            );

            updateButton();

        });

    }

});

document.addEventListener("DOMContentLoaded", function () {

    document.querySelectorAll(".performance-fill").forEach(function (bar) {

        let rate = parseFloat(bar.dataset.rate) || 0;

        rate = Math.max(0, Math.min(rate, 100));

        bar.style.width = rate + "%";

    });

});