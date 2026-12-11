class Plot {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
  }

  axis(min, max, pixels, vertical, cross) {
    const ctx = this.ctx;
    const rough = (max - min) / (pixels / 80);
    const unit = 10 ** Math.floor(Math.log10(rough));
    const factor = [1, 2, 5, 10].find(n => n * unit >= rough);
    const step = factor * unit;
    for (let i = Math.ceil(min / step); i <= Math.floor(max / step); i++) {
      const value = i * step;
      const offset = (value - min) * pixels / (max - min);
      const p = vertical ? pixels - offset : offset;
      ctx.strokeStyle = i === 0 ? "#555555" : "#e0e0e0";
      ctx.beginPath();
      if (vertical) {
        ctx.moveTo(0, p);
        ctx.lineTo(this.canvas.width, p);
      } else {
        ctx.moveTo(p, 0);
        ctx.lineTo(p, this.canvas.height);
      }
      ctx.stroke();
      if (p < 15 || p > pixels - 25 || (vertical && i === 0)) continue;
      const label = String(Number(value.toPrecision(8)));
      if (vertical) ctx.fillText(label, cross + 5, p - 4);
      else ctx.fillText(label, p + 3, cross + 17);
    }
  }

  draw(formula, bounds) {
    const [xmin, xmax, ymin, ymax] = bounds;
    const {width, height} = this.canvas;
    const ctx = this.ctx;
    ctx.clearRect(0, 0, width, height);
    const row = y => (ymax - y) * height / (ymax - ymin);
    const xAxis = Math.max(0, Math.min(height - 20, row(0)));
    const yAxis = Math.max(0, Math.min(width - 70, -xmin * width / (xmax - xmin)));
    ctx.font = "15px Arial";
    ctx.fillStyle = "#465966";
    ctx.lineWidth = 1;
    this.axis(xmin, xmax, width, false, xAxis);
    this.axis(ymin, ymax, height, true, yAxis);
    ctx.fillText("x", width - 14, xAxis + 16);
    ctx.fillText("y", yAxis + 5, 16);

    const valueAt = p => formula.value(xmin + p * (xmax - xmin) / width);
    let last = valueAt(0);
    let segments = 0;
    ctx.strokeStyle = "#1750aa";
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let p = 1; p <= width; p++) {
      const y = valueAt(p);
      const middle = valueAt(p - 0.5);
      const error = Math.abs(row(middle) - (row(last) + row(y)) / 2);
      if (Number.isFinite(error) && error < 3 &&
          Math.max(last, y) >= ymin && Math.min(last, y) <= ymax) {
        ctx.moveTo(p - 1, row(last));
        ctx.lineTo(p, row(y));
        segments++;
      }
      last = y;
    }
    ctx.stroke();
    return segments;
  }
}
