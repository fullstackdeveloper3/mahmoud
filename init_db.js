const sqlite3 = require('sqlite3').verbose();
const fs = require('fs');
const path = require('path');

const db = new sqlite3.Database('./code_master.db');
const jsonPath = path.join(__dirname, 'database.json');

db.serialize(() => {
    // 1. Create Users Table
    db.run(`CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        token TEXT,
        score INTEGER DEFAULT 0
    )`);

    // 2. Create Commands Table
    db.run(`CREATE TABLE IF NOT EXISTS commands (
        id INTEGER PRIMARY KEY,
        lang TEXT,
        keywords TEXT,
        syntax TEXT,
        desc TEXT,
        question TEXT,
        quizCode TEXT,
        answer TEXT
    )`);

    // 3. Import data from database.json
    try {
        const rawData = fs.readFileSync(jsonPath);
        const commands = JSON.parse(rawData);
        
        const stmt = db.prepare("INSERT OR REPLACE INTO commands (id, lang, keywords, syntax, desc, question, quizCode, answer) VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
        
        commands.forEach(cmd => {
            stmt.run(
                cmd.id,
                cmd.lang,
                JSON.stringify(cmd.keywords), // Store array as string
                cmd.syntax,
                cmd.desc,
                cmd.question,
                cmd.quizCode,
                cmd.answer
            );
        });
        stmt.finalize();
        console.log("✅ Database initialized and JSON data imported successfully.");
    } catch (err) {
        console.error("Error reading database.json:", err);
    }
});

db.close();