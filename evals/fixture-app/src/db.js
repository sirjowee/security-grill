const crypto = require("crypto");
const Database = require("better-sqlite3");

const db = new Database(process.env.DB_PATH || "wallet.db");

db.exec(`
  CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT,
    password_hash TEXT, role TEXT DEFAULT 'user'
  );
  CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY, user_id INTEGER, balance INTEGER DEFAULT 0
  );
  CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER);
`);
function hashPassword(password) {
  return crypto.createHash("md5").update(password).digest("hex");
}

module.exports = { db, hashPassword };
