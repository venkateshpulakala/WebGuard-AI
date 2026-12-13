
// Get all navigation links
const navLinks = document.querySelectorAll(".nav-link");

// Get all page sections
const pages = document.querySelectorAll(".page-section");

// Get navbar heading
const navbarTitle = document.querySelector(".breadcrumb");


// Add click event to navigation links
navLinks.forEach(link => {

    link.addEventListener("click", function(event) {

        event.preventDefault();

        // Get selected page
        const pageName = this.dataset.page;

        // Hide all pages
        pages.forEach(page => {
            page.classList.add("hidden");
        });

        // Remove active class from all links
        navLinks.forEach(nav => {
            nav.classList.remove("active");
        });

        // Display selected page
        const selectedPage = document.getElementById(pageName);

        if (selectedPage) {

            selectedPage.classList.remove("hidden");

            // Highlight selected menu
            this.classList.add("active");

            // Update navbar title
            navbarTitle.textContent = "Dashboard / " +
                selectedPage.dataset.title;

            // Automatically refresh vulnerabilities
            if (pageName === "vulnerabilities") {
                loadVulnerabilities();
            }

        }

    });

});
