const express = require('express');
const cors = require('cors');
const { spawnSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const app = express();
app.use(cors());
app.use(express.json());

const MATCHES = [
  { id: 1, home: "Ivory Coast", away: "Norway", date: "2026-07-01", time: "00:00 WIB", stage: "Round of 32", status: "finished", home_score: 1, away_score: 2 },
  { id: 2, home: "France", away: "Sweden", date: "2026-07-01", time: "04:00 WIB", stage: "Round of 32", status: "finished", home_score: 3, away_score: 0 },
  { id: 3, home: "Mexico", away: "Ecuador", date: "2026-07-01", time: "08:00 WIB", stage: "Round of 32", status: "finished", home_score: 2, away_score: 0 },
  { id: 4, home: "England", away: "DR Congo", date: "2026-07-02", time: "00:00 WIB", stage: "Round of 32", status: "finished", home_score: 2, away_score: 1 },
  { id: 5, home: "Belgium", away: "Senegal", date: "2026-07-02", time: "04:00 WIB", stage: "Round of 32", status: "finished", home_score: 3, away_score: 2 },
  { id: 6, home: "USA", away: "Bosnia", date: "2026-07-02", time: "08:00 WIB", stage: "Round of 32", status: "finished", home_score: 2, away_score: 0 },
  { id: 7, home: "Spain", away: "Austria", date: "2026-07-03", time: "00:00 WIB", stage: "Round of 32", status: "scheduled" },
  { id: 8, home: "Portugal", away: "Croatia", date: "2026-07-03", time: "04:00 WIB", stage: "Round of 32", status: "live", home_score: 0, away_score: 0, minute: 38 },
  { id: 9, home: "Switzerland", away: "Algeria", date: "2026-07-03", time: "08:00 WIB", stage: "Round of 32", status: "scheduled" },
  { id: 10, home: "Australia", away: "Egypt", date: "2026-07-03", time: "12:00 WIB", stage: "Round of 32", status: "scheduled" },
  { id: 11, home: "Argentina", away: "Cape Verde", date: "2026-07-04", time: "00:00 WIB", stage: "Round of 32", status: "scheduled" },
  { id: 12, home: "Colombia", away: "Ghana", date: "2026-07-04", time: "04:00 WIB", stage: "Round of 32", status: "scheduled" },
];

app.get('/api/matches', (req, res) => {
  res.json({ matches: MATCHES });
});

app.get('/api/matches/:id', (req, res) => {
  const match = MATCHES.find(m => m.id === parseInt(req.params.id));
  if (!match) return res.status(404).json({ error: 'Match not found' });
  res.json({ match });
});

app.get('/api/predict/:home/:away', (req, res) => {
  const home = req.params.home;
  const away = req.params.away;

  console.log(`[predict] Starting prediction: ${home} vs ${away}`);

  const py = spawnSync('python3', [
    path.join(__dirname, 'predict.py'), home, away
  ], { timeout: 180000 });

  console.log(`[predict] Done. status=${py.status} err=${py.error?.message}`);

  if (py.error) {
    return res.status(500).json({ error: py.error.message });
  }

  if (py.stderr && py.stderr.toString().trim()) {
    console.log(`[predict] stderr: ${py.stderr.toString().slice(0, 500)}`);
  }

  const output = py.stdout.toString();

  if (!output.trim()) {
    return res.status(500).json({ error: 'Empty response from engine' });
  }

  try {
    const data = JSON.parse(output);
    if (data.error) return res.status(400).json(data);
    res.json(data);
  } catch (e) {
    res.status(500).json({
      error: 'Parse error',
      raw: output.slice(0, 1000),
      stderr: py.stderr.toString().slice(0, 500)
    });
  }
});

app.get('/api/teams', (req, res) => {
  const teams = [...new Set(MATCHES.flatMap(m => [m.home, m.away]))].sort();
  res.json({ teams });
});

app.use(express.static(path.join(__dirname, '../frontend')));

app.use((req, res) => {
  if (!req.path.startsWith('/api')) {
    res.sendFile(path.join(__dirname, '../frontend/index.html'));
  }
});

const PORT = process.env.PORT || 4096;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`Mafia API running on http://0.0.0.0:${PORT}`);
});
