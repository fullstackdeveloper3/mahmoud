let allCommands = [];
let currentUserToken = localStorage.getItem('token');

// --- INITIALIZATION ---
window.onload = async () => {
    await loadData();
    if (currentUserToken) {
        checkSession();
    }
};

// 1. Fetch Commands
async function loadData() {
    try {
        const response = await fetch('http://localhost:3000/api/commands');
        allCommands = await response.json();
        filterData(); 
    } catch (error) {
        console.error("Error:", error);
    }
}

// --- AUTHENTICATION LOGIC ---

async function register() {
    const user = document.getElementById('username').value;
    const pass = document.getElementById('password').value;
    if(!user || !pass) return alert("Fill all fields");

    const res = await fetch('/api/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: user, password: pass })
    });
    const data = await res.json();
    alert(data.message || data.error);
}

async function login() {
    const user = document.getElementById('username').value;
    const pass = document.getElementById('password').value;

    const res = await fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: user, password: pass })
    });
    const data = await res.json();

    if (data.token) {
        localStorage.setItem('token', data.token);
        currentUserToken = data.token;
        updateUI(data.username, data.score);
    } else {
        alert(data.error);
    }
}

function logout() {
    localStorage.removeItem('token');
    location.reload();
}

async function checkSession() {
    const res = await fetch('/api/user', {
        headers: { 'x-access-token': currentUserToken }
    });
    if (res.ok) {
        const data = await res.json();
        updateUI(data.username, data.score);
    } else {
        logout(); // Token invalid
    }
}

function updateUI(username, score) {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('userInfo').style.display = 'flex';
    document.getElementById('displayUser').innerText = username;
    document.getElementById('displayScore').innerText = score;
}

// --- SCORE LOGIC ---

async function updateScore() {
    if (!currentUserToken) return; // Only update if logged in

    const res = await fetch('/api/score', {
        method: 'POST',
        headers: { 'x-access-token': currentUserToken }
    });
    
    if (res.ok) {
        const data = await res.json();
        document.getElementById('displayScore').innerText = data.newScore;
    }
}

// --- QUIZ & RENDER LOGIC ---

function filterData() {
    const text = document.getElementById('searchInput').value.toLowerCase();
    const lang = document.getElementById('langSelect').value;
    const container = document.getElementById('cardsContainer');
    
    container.innerHTML = "";

    const filtered = allCommands.filter(item => {
        const matchLang = (lang === "all" || item.lang === lang);
        const matchText = item.keywords.some(k => k.includes(text)) || item.desc.toLowerCase().includes(text);
        return matchLang && matchText;
    });

    filtered.forEach(item => {
        const safeSyntax = item.syntax.replace(/</g, "&lt;").replace(/>/g, "&gt;");
        const displayQuizCode = item.quizCode.replace(/</g, "&lt;").replace(/>/g, "&gt;");
        
        const card = document.createElement('div');
        card.className = 'card';
        card.innerHTML = `
            <div class="card-content">
                <span class="badge ${item.lang}">${item.lang}</span>
                <h3>${item.keywords[0].toUpperCase()}</h3>
                <p>${item.desc}</p>
                <div class="code-block">${safeSyntax}</div>
            </div>
            <div class="quiz-section">
                <p><b>Challenge:</b> ${item.question}</p>
                <div class="code-block" style="background:#333; color:#aaa; font-style:italic">${displayQuizCode}</div>
                <input type="text" class="quiz-input" id="ans-${item.id}" placeholder="Type full code...">
                <button class="check-btn" onclick="checkAnswer(${item.id}, '${item.answer.replace(/'/g, "\\'")}')">Check</button>
                <span id="msg-${item.id}" class="msg"></span>
            </div>
        `;
        container.appendChild(card);
    });
}

function checkAnswer(id, correct) {
    let userVal = document.getElementById(`ans-${id}`).value.trim();
    let correctVal = correct.trim();

    const normalize = (str) => str.toLowerCase().replace(/\s+/g, '').replace(/"/g, "'").replace(/;$/, '');

    const msgSpan = document.getElementById(`msg-${id}`);

    if (normalize(userVal) === normalize(correctVal)) {
        msgSpan.innerHTML = "✅ Correct! +10 Points";
        msgSpan.style.color = "green";
        
        // CALL THE SERVER TO UPDATE SCORE
        updateScore();
        
        // Optional: Disable button so they can't farm points
        document.querySelector(`#ans-${id} + button`).disabled = true;
    } else {
        msgSpan.innerHTML = "❌ Try again.";
        msgSpan.style.color = "red";
    }
}