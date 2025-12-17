const express = require('express');
const cors = require('cors');
const sqlite3 = require('sqlite3').verbose();
const bcrypt = require('bcryptjs');
const { v4: uuidv4 } = require('uuid');

const app = express();
const PORT = 3000;
const db = new sqlite3.Database('./code_master.db');

app.use(cors());
app.use(express.json()); // Allow reading JSON body
app.use(express.static('public'));

// --- ROUTES ---

// 1. Register User
app.post('/api/register', (req, res) => {
    const { username, password } = req.body;
    const hashedPassword = bcrypt.hashSync(password, 8);

    db.run(`INSERT INTO users (username, password, score) VALUES (?, ?, 0)`, 
        [username, hashedPassword], 
        function(err) {
            if (err) return res.status(400).json({ error: "Username already exists." });
            res.json({ message: "User registered successfully!" });
        }
    );
});

// 2. Login User
app.post('/api/login', (req, res) => {
    const { username, password } = req.body;

    db.get(`SELECT * FROM users WHERE username = ?`, [username], (err, user) => {
        if (err || !user) return res.status(404).json({ error: "User not found." });

        const passwordIsValid = bcrypt.compareSync(password, user.password);
        if (!passwordIsValid) return res.status(401).json({ error: "Invalid password." });

        // Generate Session Token
        const token = uuidv4();
        db.run(`UPDATE users SET token = ? WHERE id = ?`, [token, user.id]);

        res.json({ auth: true, token: token, username: user.username, score: user.score });
    });
});

// 3. Get User Score
app.get('/api/user', (req, res) => {
    const token = req.headers['x-access-token'];
    if (!token) return res.status(401).send("No token provided.");

    db.get(`SELECT username, score FROM users WHERE token = ?`, [token], (err, user) => {
        if (!user) return res.status(404).send("User not found.");
        res.json(user);
    });
});

// 4. Update Score (Add 10 points)
app.post('/api/score', (req, res) => {
    const token = req.headers['x-access-token'];
    if (!token) return res.status(401).send("No token provided.");

    db.run(`UPDATE users SET score = score + 10 WHERE token = ?`, [token], function(err) {
        if (err) return res.status(500).send("Error updating score.");
        
        // Return new score
        db.get(`SELECT score FROM users WHERE token = ?`, [token], (err, row) => {
            res.json({ newScore: row.score });
        });
    });
});

// 5. Get Commands (From SQLite now, not JSON file)
app.get('/api/commands', (req, res) => {
    db.all("SELECT * FROM commands", [], (err, rows) => {
        if (err) return res.status(500).json({ error: err.message });
        
        // Parse keywords back to array because SQLite stored them as strings
        const formattedRows = rows.map(r => ({
            ...r,
            keywords: JSON.parse(r.keywords)
        }));
        res.json(formattedRows);
    });
});

app.listen(PORT, () => {
    console.log(`✅ Server running at http://localhost:${PORT}`);
});