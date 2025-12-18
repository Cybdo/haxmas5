const form = document.getElementById("registerForm")

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = form.elements.username.value;
    const password = form.elements.password.value;
    const confirmPassword = form.elements.confirmPassword.value;
    const adminKey = form.elements.adminKey.value;

    if (password !== confirmPassword) {
        alert("Passwords do not match!");
        return;
    }

    const pwdhashBuffer = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(password));
    const pwdhashArray = Array.from(new Uint8Array(pwdhashBuffer));
    const pwdhash = pwdhashArray.map(b => b.toString(16).padStart(2, '0')).join('');


        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, pwdhash, adminkey: adminKey })
        });

        const result = await response.json();
        if (!response.ok || !result.success) {
            alert(result.message || 'Registeration failed');
            return;
        }

        window.location.href = `/login`;
    
    
    
});


