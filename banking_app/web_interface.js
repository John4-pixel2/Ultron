
// Vulnerable web interface

function displayUserData(userData) {
    // XSS vulnerability
    document.getElementById('welcome').innerHTML = userData.name;
    document.getElementById('balance').innerHTML = userData.balance;
    document.getElementById('notes').innerHTML = userData.notes;
}

function authenticateUser() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    // Authentication bypass vulnerability
    if (username === "admin" && password === "admin") {
        window.location.href = "/admin";
        return true;
    }
    
    // Send credentials (could be intercepted)
    fetch('/login', {
        method: 'POST',
        body: JSON.stringify({username, password})
    });
}
