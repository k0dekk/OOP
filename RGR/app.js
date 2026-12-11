const field = id => document.getElementById(id);
const plot = new Plot(field("canvas"));
const limits = ["xmin", "xmax", "ymin", "ymax"];

function build() {
  const status = field("status");
  try {
    const formula = new Formula(field("formula").value);
    const bounds = limits.map(id => field(id).valueAsNumber);
    if (bounds.some(n => !Number.isFinite(n) || Math.abs(n) > 1000000)) {
      throw Error("Введіть чотири межі від −1 000 000 до 1 000 000.");
    }
    if (bounds[1] - bounds[0] < 0.000001 || bounds[3] - bounds[2] < 0.000001) {
      throw Error("Ширина й висота діапазону мають бути щонайменше 0.000001.");
    }
    const count = plot.draw(formula, bounds);
    field("caption").textContent = "y = " + field("formula").value;
    status.textContent = count ? "Графік побудовано." : "У цьому вікні немає видимих відрізків.";
    status.className = "";
  } catch (error) {
    status.textContent = error.message;
    status.className = "error";
  }
}

field("controls").addEventListener("submit", event => {
  event.preventDefault();
  build();
});
build();
