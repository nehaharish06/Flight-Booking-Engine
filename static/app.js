const searchInput = document.querySelector("#bookingSearch");
const rows = Array.from(document.querySelectorAll("#bookingTable tbody tr"));

if (searchInput) {
    searchInput.addEventListener("input", () => {
        const value = searchInput.value.trim().toLowerCase();
        rows.forEach((row) => {
            row.style.display = row.textContent.toLowerCase().includes(value) ? "" : "none";
        });
    });
}