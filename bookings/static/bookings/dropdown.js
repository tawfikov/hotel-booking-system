const searchInput = document.getElementById('searchBar');
const searchDropdown = document.getElementById('searchDropdown');

searchInput.addEventListener('input', function() {
    const q = searchInput.value.trim();
    if (q.length === 0) {
        searchDropdown.style.display = 'none';
        searchDropdown.innerHTML = '';
        return;
    }

    fetch(`/search_hotels?q=${encodeURIComponent(q)}`, {
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })

    .then(response => response.json())
    .then(data => {
        searchDropdown.innerHTML = '';
        if (!data || data.length === 0) {
            searchDropdown.style.display = 'none';
            return;
        }

        data.hotels.forEach(hotel => {
            const item = document.createElement('a');
            item.classList.add('dropdown-item', 'item');
            item.href = `/hotel_rooms/${hotel.id}`;
            item.textContent = hotel.name;
            searchDropdown.appendChild(item);
        });
        searchDropdown.style.display = 'block';
    });
});

document.addEventListener('click', function(event) {
    if(!searchInput.contains(event.target) && !searchDropdown.contains(event.target)) {
        searchDropdown.style.display = 'none';
    }
});
            