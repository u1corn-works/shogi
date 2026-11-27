'use strict';
// 将棋（ブラウザ版）
// 盤面の持ち方は Python 版と同じ: board[筋-1][段-1]、正の数が先手・負の数が後手の駒。
// 駒コード: 10玉 20飛 21龍 30角 31馬 40金 50銀 51成銀 60桂 61成桂 70香 71成香 80歩 81と

const SENTE = 1, GOTE = -1;
const NAMES = {10:'玉',20:'飛',21:'龍',30:'角',31:'馬',40:'金',50:'銀',51:'成銀',60:'桂',61:'成桂',70:'香',71:'成香',80:'歩',81:'と'};
const HAND_KINDS = [20, 30, 40, 50, 60, 70, 80];           // 駒台に並べる順
const KANJI = ['一','二','三','四','五','六','七','八','九'];
const ZEN = ['１','２','３','４','５','６','７','８','９'];

// 先手から見た動き（dr が負 = 前進）。後手は dr を反転して使う
const KING = [[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1]];
const GOLD = [[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[0,1]];
const SILVER = [[-1,-1],[0,-1],[1,-1],[-1,1],[1,1]];
const ORTHO = [[0,-1],[0,1],[-1,0],[1,0]];
const DIAG = [[-1,-1],[1,-1],[-1,1],[1,1]];
const STEPS = {10:KING, 40:GOLD, 51:GOLD, 61:GOLD, 71:GOLD, 81:GOLD, 50:SILVER, 60:[[-1,-2],[1,-2]], 80:[[0,-1]], 21:DIAG, 31:ORTHO};
const SLIDES = {20:ORTHO, 21:ORTHO, 30:DIAG, 31:DIAG, 70:[[0,-1]]};

const inside = (f, r) => f >= 0 && f < 9 && r >= 0 && r < 9;
const owner = p => Math.sign(p);
const kind = p => Math.abs(p);
const canPromote = k => k % 10 === 0 && k !== 10 && k !== 40;
const inZone = (side, r) => side === SENTE ? r <= 2 : r >= 6;
// これ以上進めない段に置く・動かすのは禁止（行き場のない駒）
function deadEnd(k, side, r) {
  const rank = side === SENTE ? r : 8 - r;   // 0 = 相手側の一番奥
  if (k === 80 || k === 70) return rank === 0;
  if (k === 60) return rank <= 1;
  return false;
}

function initialState() {
  const b = Array.from({length: 9}, () => Array(9).fill(0));
  const back = [70, 60, 50, 40, 10, 40, 50, 60, 70];
  for (let f = 0; f < 9; f++) {
    b[f][0] = -back[f]; b[f][2] = -80;
    b[f][8] = back[f];  b[f][6] = 80;
  }
  b[7][1] = -20; b[1][1] = -30;   // 後手: ８二飛 ２二角
  b[1][7] = 20;  b[7][7] = 30;    // 先手: ２八飛 ８八角
  return { board: b, hands: {[SENTE]: {}, [GOTE]: {}}, turn: SENTE, last: null, kifu: [], result: null };
}

const clone = s => ({ board: s.board.map(c => c.slice()), hands: {[SENTE]: {...s.hands[SENTE]}, [GOTE]: {...s.hands[GOTE]}},
                      turn: s.turn, last: s.last, kifu: s.kifu.slice(), result: s.result });

// その駒が動ける先（自玉の安全は考えない）
function pseudoTargets(board, f, r) {
  const p = board[f][r], side = owner(p), k = kind(p), out = [];
  for (const [df, dr] of STEPS[k] || []) {
    const nf = f + df, nr = r + dr * side;
    if (inside(nf, nr) && owner(board[nf][nr]) !== side) out.push([nf, nr]);
  }
  for (const [df, dr] of SLIDES[k] || []) {
    let nf = f + df, nr = r + dr * side;
    while (inside(nf, nr)) {
      if (owner(board[nf][nr]) === side) break;
      out.push([nf, nr]);
      if (board[nf][nr] !== 0) break;
      nf += df; nr += dr * side;
    }
  }
  return out;
}

function findKing(board, side) {
  for (let f = 0; f < 9; f++) for (let r = 0; r < 9; r++) if (board[f][r] === 10 * side) return [f, r];
  return null;
}

function attacked(board, f, r, by) {
  for (let i = 0; i < 9; i++) for (let j = 0; j < 9; j++) {
    if (owner(board[i][j]) !== by) continue;
    if (pseudoTargets(board, i, j).some(([a, b]) => a === f && b === r)) return true;
  }
  return false;
}

function inCheck(board, side) {
  const k = findKing(board, side);
  return !!k && attacked(board, k[0], k[1], -side);
}

// 手を盤面に適用（持ち駒の増減も含む）。move = {from:[f,r]|null, to:[f,r], piece(基本コード), promote, drop}
function apply(state, m) {
  const s = clone(state), side = s.turn, [tf, tr] = m.to;
  let captured = 0;
  if (m.drop) {
    s.hands[side][m.piece]--;
  } else {
    const [ff, fr] = m.from;
    captured = s.board[tf][tr];
    s.board[ff][fr] = 0;
    if (captured) {
      const base = kind(captured) - kind(captured) % 10;   // 成駒は元に戻して駒台へ
      s.hands[side][base] = (s.hands[side][base] || 0) + 1;
    }
  }
  s.board[tf][tr] = (m.promote ? m.piece + 1 : m.piece) * side;
  s.turn = -side;
  s.last = m.to;
  return s;
}

function movesFromSquare(state, f, r) {
  const side = state.turn, p = state.board[f][r], k = kind(p), out = [];
  if (owner(p) !== side) return out;
  for (const to of pseudoTargets(state.board, f, r)) {
    const promotable = canPromote(k) && (inZone(side, r) || inZone(side, to[1]));
    const options = [];
    if (!deadEnd(k, side, to[1])) options.push(false);
    if (promotable) options.push(true);
    for (const promote of options) {
      const m = {from: [f, r], to, piece: k, promote, drop: false};
      if (!inCheck(apply(state, m).board, side)) out.push(m);
    }
  }
  return out;
}

function dropsOfKind(state, k, checkUchifuzume = true) {
  const side = state.turn, out = [];
  if (!state.hands[side][k]) return out;
  for (let f = 0; f < 9; f++) {
    if (k === 80 && state.board[f].some(p => p === 80 * side)) continue;   // 二歩
    for (let r = 0; r < 9; r++) {
      if (state.board[f][r] !== 0 || deadEnd(k, side, r)) continue;
      const m = {from: null, to: [f, r], piece: k, promote: false, drop: true};
      const next = apply(state, m);
      if (inCheck(next.board, side)) continue;
      // 打ち歩詰め: 歩を打って王手し、相手に逃げ道がなければ反則
      if (k === 80 && checkUchifuzume && inCheck(next.board, -side) && !hasAnyMove(next)) continue;
      out.push(m);
    }
  }
  return out;
}

function hasAnyMove(state) {
  for (let f = 0; f < 9; f++) for (let r = 0; r < 9; r++)
    if (owner(state.board[f][r]) === state.turn && movesFromSquare(state, f, r).length) return true;
  for (const k of HAND_KINDS) if (dropsOfKind(state, k, false).length) return true;
  return false;
}

function notation(state, m) {
  const mark = state.turn === SENTE ? '▲' : '△';
  const same = state.last && state.last[0] === m.to[0] && state.last[1] === m.to[1];
  const sq = same ? '同　' : ZEN[m.to[0]] + KANJI[m.to[1]];
  let s = mark + sq + NAMES[m.piece];
  if (m.drop) s += '打';
  else if (canPromote(m.piece) && (inZone(state.turn, m.from[1]) || inZone(state.turn, m.to[1]))) s += m.promote ? '成' : '不成';
  return s;
}

// ---------------- 画面 ----------------
let state = initialState();
let history = [];
let selected = null;     // {type:'board', f, r} | {type:'hand', k}
let targets = [];        // 選択中の駒が指せる手

const $ = id => document.getElementById(id);
const img = code => `image/${code}.png`;

function buildGrid() {
  const g = $('grid');
  for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) {
    const cell = document.createElement('button');
    cell.className = 'cell';
    cell.dataset.f = 8 - c; cell.dataset.r = r;
    cell.setAttribute('aria-label', `${9 - c}${KANJI[r]}`);
    g.appendChild(cell);
  }
  g.addEventListener('click', e => {
    const cell = e.target.closest('.cell'); if (!cell) return;
    onSquare(+cell.dataset.f, +cell.dataset.r);
  });
}

function render() {
  const check = !state.result && inCheck(state.board, state.turn);
  for (const cell of $('grid').children) {
    const f = +cell.dataset.f, r = +cell.dataset.r, p = state.board[f][r];
    cell.innerHTML = p ? `<img src="${img(p)}" alt="${p > 0 ? '先手' : '後手'}${NAMES[kind(p)]}" draggable="false">` : '';
    cell.classList.toggle('sel', selected?.type === 'board' && selected.f === f && selected.r === r);
    cell.classList.toggle('target', targets.some(m => m.to[0] === f && m.to[1] === r));
    cell.classList.toggle('last', !!state.last && state.last[0] === f && state.last[1] === r);
    cell.classList.toggle('checked', check && p === 10 * state.turn);
  }
  renderHand(SENTE, $('handS'));
  renderHand(GOTE, $('handG'));
  $('standS').classList.toggle('active', !state.result && state.turn === SENTE);
  $('standG').classList.toggle('active', !state.result && state.turn === GOTE);

  const who = state.turn === SENTE ? '先手 ▲' : '後手 △';
  $('status').textContent = state.result
    ? state.result
    : `${state.kifu.length + 1}手目　${who}の番${check ? '　― 王手！' : ''}`;
  $('status').classList.toggle('alert', check || !!state.result);

  const list = $('kifu');
  list.innerHTML = state.kifu.map((k, i) => `<li><span>${i + 1}</span>${k}</li>`).join('');
  list.scrollTop = list.scrollHeight;
  $('undo').disabled = history.length === 0;
}

function renderHand(side, el) {
  const h = state.hands[side];
  el.innerHTML = HAND_KINDS.filter(k => h[k]).map(k => {
    const sel = selected?.type === 'hand' && selected.k === k && state.turn === side;
    return `<button class="hp${sel ? ' sel' : ''}" data-side="${side}" data-k="${k}">
      <img src="${img(k * side)}" alt="${NAMES[k]}" draggable="false">${h[k] > 1 ? `<b>${h[k]}</b>` : ''}</button>`;
  }).join('') || '<span class="empty">持ち駒なし</span>';
}

function onHand(e) {
  const b = e.target.closest('.hp'); if (!b || state.result) return;
  const side = +b.dataset.side, k = +b.dataset.k;
  if (side !== state.turn) return;
  if (selected?.type === 'hand' && selected.k === k) { clearSel(); return; }
  selected = {type: 'hand', k};
  targets = dropsOfKind(state, k);
  render();
}

function onSquare(f, r) {
  if (state.result) return;
  const hit = targets.filter(m => m.to[0] === f && m.to[1] === r);
  if (hit.length) { choose(hit); return; }
  if (owner(state.board[f][r]) === state.turn && !(selected?.type === 'board' && selected.f === f && selected.r === r)) {
    selected = {type: 'board', f, r};
    targets = movesFromSquare(state, f, r);
  } else {
    selected = null; targets = [];
  }
  render();
}

function clearSel() { selected = null; targets = []; render(); }

async function choose(options) {
  let m = options[0];
  if (options.length > 1) {   // 成る・成らないを選べる
    const promote = await askPromote(m.piece, state.turn);
    if (promote === null) { clearSel(); return; }
    m = options.find(o => o.promote === promote);
  }
  play(m);
}

function play(m) {
  history.push(state);
  const text = notation(state, m);
  state = apply(state, m);
  state.kifu.push(text);
  selected = null; targets = [];
  if (!hasAnyMove(state)) {
    const winner = state.turn === SENTE ? '後手' : '先手';
    state.result = `まで${state.kifu.length}手で${winner}の勝ち（詰み）`;
  }
  render();
  if (state.result) showResult(state.result);
}

function askPromote(k, side) {
  return new Promise(resolve => {
    const d = $('promote');
    $('promYes').innerHTML = `<img src="${img((k + 1) * side)}" alt="">成る`;
    $('promNo').innerHTML = `<img src="${img(k * side)}" alt="">成らない`;
    const done = v => { d.close(); resolve(v); };
    $('promYes').onclick = () => done(true);
    $('promNo').onclick = () => done(false);
    d.oncancel = () => done(null);
    d.showModal();
  });
}

function showResult(text) {
  $('resultText').textContent = text;
  $('result').showModal();
}

$('handS').addEventListener('click', onHand);
$('handG').addEventListener('click', onHand);
$('undo').addEventListener('click', () => {
  if (!history.length) return;
  state = history.pop(); selected = null; targets = []; render();
});
$('resign').addEventListener('click', () => {
  if (state.result) return;
  const loser = state.turn === SENTE ? '先手' : '後手', winner = state.turn === SENTE ? '後手' : '先手';
  if (!confirm(`${loser}が投了しますか？`)) return;
  history.push(state);
  state = clone(state);
  state.kifu.push(`${state.turn === SENTE ? '▲' : '△'}投了`);
  state.result = `まで${state.kifu.length - 1}手で${winner}の勝ち（投了）`;
  render(); showResult(state.result);
});
$('reset').addEventListener('click', () => {
  if (state.kifu.length && !state.result && !confirm('対局を最初からやり直しますか？')) return;
  state = initialState(); history = []; selected = null; targets = []; render();
});
$('again').addEventListener('click', () => {
  $('result').close(); state = initialState(); history = []; selected = null; targets = []; render();
});
$('closeResult').addEventListener('click', () => $('result').close());
document.addEventListener('keydown', e => { if (e.key === 'Escape' && selected) clearSel(); });

buildGrid();
render();
