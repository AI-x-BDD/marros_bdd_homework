// F3: draw daily candles. Red = close above open, green = below (台股慣例).
async function load(market, code) {
  const res = await fetch(`/api/kline?market=${market}&code=${encodeURIComponent(code)}`);
  return (await res.json()).bars.filter(b => b.close !== null);
}

function draw(canvas, bars) {
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (bars.length === 0) return;
  const hi = Math.max(...bars.map(b => b.high)), lo = Math.min(...bars.map(b => b.low));
  const y = v => canvas.height - 20 - (v - lo) / (hi - lo || 1) * (canvas.height - 40);
  const w = canvas.width / bars.length;
  bars.forEach((b, i) => {
    const x = i * w + w / 2;
    ctx.strokeStyle = ctx.fillStyle = b.close >= b.open ? "#d33" : "#2a2";
    ctx.beginPath(); ctx.moveTo(x, y(b.high)); ctx.lineTo(x, y(b.low)); ctx.stroke();
    const top = y(Math.max(b.open, b.close)), bottom = y(Math.min(b.open, b.close));
    ctx.fillRect(x - w * 0.3, top, w * 0.6, Math.max(bottom - top, 1));
  });
}

document.getElementById("pick").addEventListener("submit", async e => {
  e.preventDefault();
  const market = document.getElementById("market").value;
  const code = market === "index" ? "TAIEX" : document.getElementById("code").value;
  draw(document.getElementById("chart"), await load(market, code));
});
