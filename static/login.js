const form = document.getElementById("loginForm")

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = form.elements.username.value;
    const password = form.elements.password.value;
    const pwdhashBuffer = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(password));
    const pwdhashArray = Array.from(new Uint8Array(pwdhashBuffer));
    const pwdhash = pwdhashArray.map(b => b.toString(16).padStart(2, '0')).join('');

 
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, pwdhash })
        });

        const result = await response.json();
        if (!response.ok || !result.success) {
            alert(result.message || 'Login failed');
            return;
        }

        localStorage.setItem('session_token', result.session_token);
        window.location.href = `/fulfill?token=${result.session_token}`;
    
});


