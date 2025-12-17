import datetime
from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml

def add_shading(paragraph, color="F2F2F2"):
    """Helper to add background color to code blocks."""
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(r'<w:shd {} w:fill="{}"/>'.format(nsdecls('w'), color))
    pPr.append(shd)

def create_report():
    doc = Document()

    # --- LAYOUT SETUP ---
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)

    # --- STYLE HELPERS ---
    def add_heading(text, level):
        h = doc.add_heading(text, level=level)
        run = h.runs[0]
        run.font.name = 'Arial'
        if level == 1:
            run.font.size = Pt(22)
            run.font.color.rgb = RGBColor(0, 51, 102) # Navy
            run.font.bold = True
            h.paragraph_format.space_before = Pt(24)
            h.paragraph_format.space_after = Pt(12)
        elif level == 2:
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(180, 80, 0) # Burnt Orange
            run.font.bold = True
            h.paragraph_format.space_before = Pt(18)
        elif level == 3:
            run.font.size = Pt(13)
            run.font.color.rgb = RGBColor(80, 80, 80) # Dark Grey
            run.font.bold = True

    def add_para(text, bold=False):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        run.bold = bold
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_after = Pt(8)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    def add_code(code_text):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.left_indent = Cm(0.5)
        
        run = p.add_run(code_text)
        run.font.name = 'Courier New'
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0, 0, 0)
        
        add_shading(p, "F0F0F0")

    # ==========================================
    # PAGE 1: TITLE & EXECUTIVE SUMMARY
    # ==========================================
    for _ in range(3): doc.add_paragraph()
    
    title = doc.add_paragraph("Code Master Platform")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].font.name = 'Arial'
    title.runs[0].font.size = Pt(28)
    title.runs[0].font.bold = True
    title.runs[0].font.color.rgb = RGBColor(0, 51, 102)

    sub = doc.add_paragraph("Comprehensive Technical Architecture Report v2.0")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].font.size = Pt(14)
    sub.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    for _ in range(2): doc.add_paragraph()

    # Meta Table
    table = doc.add_table(rows=4, cols=2)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    data = [
        ("Date:", datetime.datetime.now().strftime('%B %d, %Y')),
        ("Version:", "2.0 (Stable)"),
        ("Stack:", "Node.js, Express, SQLite3"),
        ("Module:", "Auth, Database, Logic"),
    ]
    for i, (k, v) in enumerate(data):
        table.cell(i, 0).text = k
        table.cell(i, 1).text = v

    for _ in range(2): doc.add_paragraph()

    add_heading("1. Executive Summary", 1)
    add_para("The 'Code Master' application represents a modern, full-stack approach to educational technology. Designed to facilitate the learning of programming syntax, it supports five major languages: HTML, CSS, JavaScript, Python, and C++.")
    add_para("This version (v2.0) marks a significant architectural shift from a static, file-based prototype to a dynamic, database-driven application. The integration of SQLite3 provides persistent storage for user accounts and educational content, enabling advanced features like gamification and progress tracking.")
    add_para("The system implements industry-standard security practices, including bcrypt hashing for credential storage and token-based session management (UUID), ensuring that user data remains secure while providing a seamless, stateful user experience.")

    doc.add_page_break()

    # ==========================================
    # PAGE 2: ARCHITECTURE & STACK
    # ==========================================
    add_heading("2. System Architecture", 1)
    add_para("The application follows a decoupled Client-Server architecture, adhering to MVC (Model-View-Controller) principles. This ensures modularity, making the codebase easier to maintain and scale.")

    add_heading("2.1 Technology Stack Justification", 2)
    
    add_heading("Backend: Node.js & Express", 3)
    add_para("Node.js was selected for its non-blocking, event-driven I/O model. In an educational app where multiple students might submit answers simultaneously, Node.js handles high concurrency efficiently without the overhead of multi-threading. Express.js sits on top, providing a minimalist framework for routing and middleware management.")

    add_heading("Database: SQLite3", 3)
    add_para("Unlike client-server database engines (MySQL, PostgreSQL), SQLite is serverless and self-contained. The entire database resides in a single file (`code_master.db`) on the disk. This reduces deployment complexity and configuration overhead, making it the ideal choice for this phase of the project while maintaining full SQL relational capabilities.")

    add_heading("Frontend: Vanilla JavaScript (ES6+)", 3)
    add_para("By avoiding heavy frameworks like React or Angular, we ensure the application remains lightweight. We utilize native browser APIs (Fetch, DOM Manipulation) to handle state and rendering. This results in faster load times and lower memory usage for the client.")

    add_heading("2.2 Data Flow Diagram (Conceptual)", 2)
    add_para("1. Client Request: The user interacts with the UI (e.g., clicks 'Login').")
    add_para("2. Network Layer: `script.js` constructs a JSON payload and sends an async `fetch` request to the Node.js server.")
    add_para("3. Controller Layer: `server.js` receives the request, parses the JSON body via `express.json()`, and routes it to the specific handler (`/api/login`).")
    add_para("4. Model Layer: The server queries the SQLite database using prepared statements to fetch or update data securely.")
    add_para("5. Response: The server returns a JSON response (status 200 or error 400+), which the frontend processes to update the DOM.")

    doc.add_page_break()

    # ==========================================
    # PAGE 3: DATABASE DESIGN
    # ==========================================
    add_heading("3. Database Engineering", 1)
    add_para("The persistence layer is built on SQLite3. We migrated from a flat JSON file (`database.json`) to a relational structure to ensure data integrity and support complex queries.")

    add_heading("3.1 Schema Design", 2)
    add_para("The database consists of two primary normalized tables: `users` and `commands`.")

    add_heading("Table 1: Users (Authentication & Score)", 3)
    add_para("This table manages user identity and gamification state. Note the use of `TEXT UNIQUE` for usernames to prevent duplicates at the database level.")
    add_code("""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,  -- Stores hashed string (Bcrypt)
    token TEXT,              -- UUID for active session
    score INTEGER DEFAULT 0  -- Gamification metric
);""")

    add_heading("Table 2: Commands (Educational Content)", 3)
    add_para("This table serves as the knowledge base. We store keywords as stringified JSON to allow for simple storage within SQLite's limited type system.")
    add_code("""CREATE TABLE IF NOT EXISTS commands (
    id INTEGER PRIMARY KEY,
    lang TEXT,
    keywords TEXT, -- e.g., '["print", "log"]'
    syntax TEXT,
    desc TEXT,
    question TEXT,
    quizCode TEXT,
    answer TEXT
);""")

    add_heading("3.2 Data Seeding Strategy", 2)
    add_para("To initialize the application, we created a specialized script (`init_db.js`). This script performs an ETL (Extract, Transform, Load) process:")
    add_para("1. Extract: Reads the legacy `database.json` file.")
    add_para("2. Transform: Converts array fields (like keywords) into JSON strings suitable for SQL storage.")
    add_para("3. Load: Uses an `INSERT OR REPLACE` transaction to populate the `commands` table. This ensures that every time the server restarts, the educational content is fresh and synchronized.")

    doc.add_page_break()

    # ==========================================
    # PAGE 4: BACKEND API IMPLEMENTATION
    # ==========================================
    add_heading("4. Backend API Implementation", 1)
    add_para("The API is designed following RESTful conventions. It uses standard HTTP methods (GET, POST) and JSON payloads.")

    add_heading("4.1 Authentication Endpoints", 2)
    
    add_heading("POST /api/register", 3)
    add_para("Accepts `username` and `password`. It checks for existence, hashes the password using `bcrypt.hashSync` (8 salt rounds), and inserts the new record. Returns HTTP 200 on success or 400 if the username exists.")
    
    add_heading("POST /api/login", 3)
    add_para("This is a critical security junction. The server performs the following steps:")
    add_para("1. Retrieval: Fetches the user record by username.")
    add_para("2. Verification: Uses `bcrypt.compareSync` to validate the provided password against the stored hash. This prevents timing attacks.")
    add_para("3. Token Generation: If valid, generates a version-4 UUID. This token is saved to the database (updating the old token) and sent to the client. This implements 'Single Session' logic.")

    add_heading("4.2 Gamification Endpoints", 2)
    add_heading("POST /api/score", 3)
    add_para("This is a protected route. It requires the `x-access-token` header.")
    add_code("""app.post('/api/score', (req, res) => {
    const token = req.headers['x-access-token'];
    if (!token) return res.status(401).send("No token");

    // Atomic Update: Prevents race conditions
    db.run("UPDATE users SET score = score + 10 WHERE token = ?", 
    [token], function(err) { ... });
});""")
    add_para("By validating the token before updating, we ensure that users cannot spoof requests to artificially inflate their scores.")

    add_heading("4.3 Content Delivery", 2)
    add_heading("GET /api/commands", 3)
    add_para("Fetches all available questions. Before sending to the client, the server parses the `keywords` column from JSON strings back into native Arrays, ensuring the frontend receives clean, usable data.")

    doc.add_page_break()

    # ==========================================
    # PAGE 5: SECURITY AUDIT
    # ==========================================
    add_heading("5. Security Implementation Audit", 1)
    add_para("Security is paramount in modern web applications. The Code Master v2.0 implements several layers of defense against common web vulnerabilities.")

    add_heading("5.1 SQL Injection Prevention", 2)
    add_para("SQL Injection occurs when user input is concatenated directly into a query string. We strictly mitigate this by using **Parameterized Queries**.")
    add_code("""// VULNERABLE CODE (Avoided):
db.run("INSERT INTO users (name) VALUES ('" + name + "')");

// SECURE IMPLEMENTATION (Used):
db.run("INSERT INTO users (name) VALUES (?)", [name]);""")
    add_para("The SQLite driver treats the `?` placeholder as data, not executable code, rendering injection attacks impossible.")

    add_heading("5.2 Credential Protection (Hashing)", 2)
    add_para("We use **Bcrypt** for password storage. Bcrypt is an adaptive hashing function based on the Blowfish cipher.")
    add_para("• Salting: A random salt is added to every password before hashing. This protects against Rainbow Table attacks (pre-computed hash databases).")
    add_para("• Work Factor: We use 8 rounds of hashing, making it computationally expensive for attackers to brute-force passwords.")

    add_heading("5.3 Session Hijacking Mitigation", 2)
    add_para("Instead of using cookies which can be vulnerable to CSRF (Cross-Site Request Forgery), we use a custom header (`x-access-token`) with a server-generated UUID. Since the token is stored in `localStorage` and explicitly attached to requests by our JavaScript code, it is immune to standard CSRF attacks.")

    doc.add_page_break()

    # ==========================================
    # PAGE 6: FRONTEND ENGINEERING
    # ==========================================
    add_heading("6. Frontend Engineering Logic", 1)
    add_para("The frontend is built to be a Single Page Application (SPA) experience without the complexity of a framework.")

    add_heading("6.1 State Management", 2)
    add_para("The application maintains a global state object `allCommands` to avoid unnecessary network round-trips for filtering.")
    add_para("User session state is managed via `localStorage`. On page load (`window.onload`), the script checks for an existing token. If found, it calls `checkSession()` to verify validity with the backend. This allows users to refresh the page without being logged out.")

    add_heading("6.2 The Normalization Algorithm", 2)
    add_para("A core challenge in coding quizzes is validating syntax. A strict string comparison fails if the user adds an extra space. We implemented a robust normalization engine in `checkAnswer()`.")
    add_code("""const normalize = (str) => {
    return str.toLowerCase()
              .replace(/\\s+/g, '')   // Remove all whitespace
              .replace(/"/g, "'")    // Normalize quotes to single
              .replace(/;$/, '');    // Remove trailing semicolons
};""")
    
    # FIXED: Escaped inner double quotes
    add_para("This regex-based pipeline transforms inputs. For example, `print( \"Hello\" );` becomes `print('hello')`. This dramatically improves user experience by focusing on logic rather than strict formatting.")

    add_heading("6.3 DOM Injection & Sanitization", 2)
    add_para("To prevent XSS (Cross-Site Scripting), we sanitize all HTML content before injecting it into the DOM. The `.replace(/</g, '&lt;')` method ensures that code snippets are rendered as text, not executed as browser scripts.")

    doc.add_page_break()

    # ==========================================
    # PAGE 7: GAMIFICATION & UX
    # ==========================================
    add_heading("7. Gamification & User Experience", 1)
    add_para("Engagement is driven by immediate feedback loops and persistent scoring.")

    add_heading("7.1 The Feedback Loop", 2)
    add_para("1. Input: User types code into the input field.")
    add_para("2. Validation: Client-side logic runs the normalization algorithm.")
    add_para("3. Visual Cue: If correct, the text turns green (`#28a745`) and displays a success message.")
    add_para("4. Server Sync: Simultaneously, a request is fired to `/api/score`. The updated score is returned and the UI badge is updated instantly.")

    add_heading("7.2 Responsive Design", 2)
    add_para("The CSS utilizes Flexbox (`display: flex`) for the card grid. This allows the application to be fully responsive.")
    add_para("• Desktop: Cards align in rows of 3 or 4.")
    add_para("• Mobile: Cards stack vertically for easy scrolling.")
    add_para("Color theory is applied using a dark-theme header (`#282c34`) to reduce eye strain for developers, contrasted with bright badges for languages (Yellow for JS, Blue for Python).")

    add_heading("7.3 Accessibility", 2)
    add_para("Semantic HTML tags (`<header>`, `<main>`, `<button>`) are used throughout. This ensures compatibility with screen readers. Input fields have clear placeholder text providing instructions ('Type full code...'), aiding users in understanding the required format.")

    doc.add_page_break()

    # ==========================================
    # PAGE 8: CONCLUSION & ROADMAP
    # ==========================================
    add_heading("8. Conclusion & Future Roadmap", 1)
    add_para("The Code Master v2.0 successfully meets the requirements of a dynamic, secure, and interactive educational platform. The transition to SQLite and Node.js has provided a solid foundation for scalability.")

    add_heading("8.1 Scalability Considerations", 2)
    add_para("While SQLite is excellent for this stage, high-scale production usage might require migration to PostgreSQL to handle thousands of concurrent writes. The current codebase uses standard SQL, making this migration straightforward.")

    add_heading("8.2 Future Feature Roadmap", 2)
    add_para("For the next development sprint (v3.0), we propose the following features:")
    
    add_heading("1. Global Leaderboards", 3)
    add_para("Create a public endpoint `/api/leaderboard` that returns the top 10 users ordered by score. A new frontend view will display this competitive ranking.")

    add_heading("2. Code Execution Sandbox", 3)
    add_para("Currently, we verify syntax via string matching. The next step is to integrate a compiler API (like Judge0). This would allow users to write actual algorithms, compile them, and see the output, turning the app from a dictionary into an IDE.")

    add_heading("3. Admin Dashboard", 3)
    add_para("Implement an RBAC (Role-Based Access Control) system. 'Admin' users would have access to a dashboard where they can add, edit, or delete questions via a GUI, updating the SQLite database without needing direct SQL access.")

    # Footer
    for _ in range(3): doc.add_paragraph()
    footer = doc.add_paragraph("--- End of Technical Report ---")
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Pt(10)
    footer.runs[0].font.color.rgb = RGBColor(150, 150, 150)

    # Save
    filename = "Code_Master_Full_Report.docx"
    doc.save(filename)
    print(f"✅ Detailed Report Generated Successfully: {filename}")

if __name__ == "__main__":
    create_report()