document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("search-input");
    const categorySelect = document.getElementById("category-filter");
    const filterButton = document.getElementById("filter-btn");
    const eventCards = document.querySelectorAll(".event-card");

    function executeFiltering() {
        // Normalize search term and selected category values
        const searchTarget = (searchInput.value || "").toLowerCase().trim();
        const selectedCategory = (categorySelect.value || "").toLowerCase().trim();

        eventCards.forEach(card => {
            const title = (card.getAttribute("data-title") || "").toLowerCase().trim();
            const desc = (card.getAttribute("data-desc") || "").toLowerCase().trim();
            const venue = (card.getAttribute("data-venue") || "").toLowerCase().trim();
            const category = (card.getAttribute("data-category") || "").toLowerCase().trim();

            // 1. Text Search Matching Logic
            const matchesSearch = searchTarget === "" || 
                                  title.includes(searchTarget) || 
                                  desc.includes(searchTarget) || 
                                  venue.includes(searchTarget);
            
            // 2. Category Dropdown Matching Logic (Flexible Substring Matching)
            const matchesCategory = selectedCategory === "" || 
                                     category === selectedCategory || 
                                     category.includes(selectedCategory) ||
                                     selectedCategory.includes(category);

            // Toggle Tailwind utility class based on conditional result
            if (matchesSearch && matchesCategory) {
                card.classList.remove("hidden");
            } else {
                card.classList.add("hidden");
            }
        });
    }

    // Bind event hooks for responsive instant UI updates
    if (searchInput) searchInput.addEventListener("input", executeFiltering);
    if (categorySelect) categorySelect.addEventListener("change", executeFiltering);
    if (filterButton) filterButton.addEventListener("click", (e) => {
        e.preventDefault();
        executeFiltering();
    });
});