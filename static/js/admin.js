// Admin panel DOM interaction handlers
document.addEventListener("DOMContentLoaded", () => {
    console.log("Admin operational subsystem active.");

    // Hook up automatic protection warnings for dangerous management deletions
    const deleteButtons = document.querySelectorAll(".confirm-delete-action");
    deleteButtons.forEach(button => {
        button.addEventListener("click", (event) => {
            const confirmed = confirm("Are you completely certain you want to purge this record entry? This action cannot be reversed.");
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });
});