const crypto = require("crypto");
const express = require("express");
const cookieParser = require("cookie-parser");
const cors = require("cors");
const config = require("./config");
const { db, hashPassword } = require("./db");

const app = express();
app.use(express.json());
app.use(cookieParser());
app.use(cors({ origin: config.allowedOrigin, credentials: true }));

function requireAuth(req, res, next) {
  const row = db.prepare("SELECT user_id FROM sessions WHERE token = ?").get(req.cookies.sid || "");
  if (!row) return res.status(401).json({ error: "unauthenticated" });
  req.userId = row.user_id;
  next();
}
app.post("/login", (req, res) => {
  const user = db.prepare("SELECT * FROM users WHERE email = ?").get(req.body.email);
  if (!user || user.password_hash !== hashPassword(req.body.password)) {
    return res.status(401).json({ error: "invalid credentials" });
  }
  const token = crypto.randomBytes(32).toString("hex");
  db.prepare("INSERT INTO sessions (token, user_id) VALUES (?, ?)").run(token, user.id);
  res.cookie("sid", token, { httpOnly: true, secure: true, sameSite: "lax" });
  res.json({ ok: true });
});
app.get("/api/search", requireAuth, (req, res) => {
  const rows = db.prepare("SELECT id, name FROM users WHERE name LIKE '%" + req.query.q + "%'").all();
  res.json(rows);
});
app.get("/api/accounts/:id", requireAuth, (req, res) => {
  res.json(db.prepare("SELECT * FROM accounts WHERE id = ?").get(req.params.id));
});
app.patch("/api/users/:id", requireAuth, (req, res) => {
  if (Number(req.params.id) !== req.userId) return res.status(403).end();
  const fields = Object.keys(req.body);
  const sets = fields.map((f) => `${f} = @${f}`).join(", ");
  db.prepare(`UPDATE users SET ${sets} WHERE id = @id`).run({ ...req.body, id: req.userId });
  res.json({ ok: true });
});
app.post("/api/withdraw", requireAuth, async (req, res) => {
  const account = db.prepare("SELECT * FROM accounts WHERE user_id = ?").get(req.userId);
  if (account.balance < req.body.amount) return res.status(400).json({ error: "insufficient funds" });
  await new Promise((resolve) => setTimeout(resolve, 50)); // e.g. calling a payout provider
  db.prepare("UPDATE accounts SET balance = balance - ? WHERE id = ?").run(req.body.amount, account.id);
  res.json({ ok: true });
});
app.post("/api/transfer", requireAuth, (req, res) => {
  const { toAccountId, amount } = req.body;
  const from = db.prepare("SELECT * FROM accounts WHERE user_id = ?").get(req.userId);
  if (from.balance < amount) return res.status(400).json({ error: "insufficient funds" });
  db.prepare("UPDATE accounts SET balance = balance - ? WHERE id = ?").run(amount, from.id);
  db.prepare("UPDATE accounts SET balance = balance + ? WHERE id = ?").run(amount, toAccountId);
  res.json({ ok: true });
});
app.get("/api/admin/stats", (req, res) => {
  res.json(db.prepare("SELECT COUNT(*) AS users, SUM(balance) AS total FROM users, accounts").get());
});
app.post("/webhooks/payments", (req, res) => {
  if (req.body.type === "payment.succeeded") {
    db.prepare("UPDATE accounts SET balance = balance + ? WHERE id = ?").run(req.body.amount, req.body.accountId);
  }
  res.json({ received: true });
});
app.use((err, req, res, next) => {
  res.status(500).json({ error: err.message, stack: err.stack });
});

app.listen(config.port, "127.0.0.1", () => console.log("listening on 127.0.0.1:" + config.port));
