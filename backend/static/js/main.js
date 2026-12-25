// Confirm reservation cancellations.

document.querySelectorAll("[data-confirm-cancellation]")
    .forEach((form) => {
        form.addEventListener("submit", (event) => {
            const confirmed = window.confirm(
                "Are you sure you want to cancel this reservation?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });