const form = document.getElementById("fulfillForm")
const giftsContainer = document.getElementById("gifts");

const token = localStorage.getItem('session_token');

async function loadGifts() {
    const response = await fetch('/api/gifts');
    const gifts = await response.json();
    
    giftsContainer.innerHTML = '';
    gifts.forEach(gift => {
        const item = document.createElement("p");
        item.textContent = `Gift for ${gift.name}: ${gift.gift} (id: ${gift.id}, fulfilled: ${gift.fulfilled})`;
        giftsContainer.appendChild(item);
    });
}


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const id = form.elements.id.value;
    const fulfilled = form.elements.fulfilled.checked;

    if (!token) {
        alert('Missing token. Please log in again.');
        return;
    }

    const response = await fetch('/api/fulfill', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ id, fulfilled, token })
    });

    form.reset();
    await loadGifts(); 
});

loadGifts();