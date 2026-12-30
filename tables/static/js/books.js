import { updatePagination } from "./pagination.js";

document.addEventListener("DOMContentLoaded", function () {
    let currentSort = { column: null, order: "asc" };
    let activeRequest = null;
    const form = document.getElementById('book-search-form');
    const categoryForm = document.getElementById("category-filter-form");
    const paginationContainer = document.getElementById("pagination-container");
    const paginateSelect = document.getElementById("paginateBy");
    const searchTextInput = document.querySelector('input[name="search-field"]');
    const resultContainer = document.getElementById("book-table-body");
    
    if (!form || !resultContainer || !categoryForm) {
        console.error("Missing required form elements!");
        return;
    }

    document.querySelectorAll("th[data-sort]").forEach(header => {
        header.addEventListener("click", function () {
            const column = this.getAttribute("data-sort");
            if (currentSort.column === column) {
                currentSort.order = currentSort.order === "asc" ? "desc" : "asc";
            } else {
                currentSort.column = column;
                currentSort.order = "asc";
            }
            fetchAndRenderBooks(1);
        });
    });

    categoryForm.addEventListener("change", function () {
        fetchAndRenderBooks(1);
    });

    paginateSelect.addEventListener("change", function () {
        fetchAndRenderBooks(1);
    });

    paginationContainer.addEventListener("click", function (event) {
        if (event.target.matches(".page-link")) {
            event.preventDefault();
            const page = parseInt(event.target.dataset.page);
            if (!isNaN(page)) {
                fetchAndRenderBooks(page);
            }
        }
    });

    searchTextInput.addEventListener("input", function () {
        fetchAndRenderBooks(1);
    });

    function fetchAndRenderBooks(page = 1) {
        // Only the newest request may fill the table: a slow older answer would
        // otherwise overwrite it with the wrong page size or search result.
        if (activeRequest) { activeRequest.abort(); }
        const request = new AbortController();
        activeRequest = request;
        showSpinner();
    
        const params = new URLSearchParams();
        params.set("page", page);
        params.set("paginate_by", paginateSelect.value);

        const searchText = searchTextInput.value.trim();
        if (searchText) {
            params.set("search-field", searchText);
        }

        const selectedCategories = getSelectedCategories();
        selectedCategories.forEach(category => params.append("categories", category));

        if (currentSort.column) {
            params.set("sort", currentSort.column);
            params.set("order", currentSort.order);
        }

        fetch(window.location.pathname + "?" + params.toString(), {
            headers: { "X-Requested-With": "XMLHttpRequest" },
            signal: request.signal
        })
        .then(response => response.json())
        .then(data => {
            updateTable(data.books, data.can_edit, data.start_index);
            updatePagination(
                document.getElementById("pagination-container"),
                data.has_next,
                data.current_page,
                data.total_pages
            );
        })
        .catch(error => {
            if (error.name !== "AbortError") { console.error("Error fetching books:", error); }
        })
        .finally(() => {
            if (activeRequest === request) { hideSpinner(); }
        });
    }

    function getSelectedCategories() {
        return Array.from(categoryForm.querySelectorAll("input[name='categories']:checked"))
            .map(input => input.value);
    }

    function showSpinner() {
        document.getElementById("loading-spinner").classList.add("loading");
        document.getElementById("book-table").classList.add("loading");
    }

    function hideSpinner() {
        document.getElementById("loading-spinner").classList.remove("loading");
        document.getElementById("book-table").classList.remove("loading");
    }

    function updateTable(books, can_edit, start_index) {
        resultContainer.innerHTML = books.length
            ? books.map((book, index) => 
                `
                <tr>
                    <td class="kg-num">${start_index + index}</td>
                    <td class="kg-author">${book.authors.join(", ")}</td>
                    <td class="kg-title">${can_edit ? `<a href="${book.detail_url}">${book.title}</a>` : book.title}</td>
                    <td class="kg-meta">${book.publisher}</td>
                    <td class="kg-meta">${book.place}</td>
                    <td class="kg-year">${book.year}</td>
                    <td class="kg-meta">${book.categories.length
                        ? `<div class="kg-tags">${book.categories.map(c => `<span class="kg-tag">${c}</span>`).join("")}</div>`
                        : ""}</td>
                </tr>
            `).join('')
            : `<tr><td colspan="7" class="kg-empty">${resultContainer.dataset.emptyText || ""}</td></tr>`;
    }
    
    fetchAndRenderBooks();
});
