const operations = new Map([
  ["sin", Math.sin], ["cos", Math.cos], ["tan", Math.tan],
  ["sqrt", Math.sqrt], ["abs", Math.abs], ["ln", Math.log],
  ["exp", Math.exp]
]);

class Formula {
  constructor(source) {
    if (source.length > 200) throw Error("Формула довша за 200 символів.");
    this.tokens = source.toLowerCase().match(/\d*\.\d+|\d+|[a-z]+|[^\s]/g) || [];
    this.pos = 0;
    this.value = this.sum();
    if (this.pos < this.tokens.length) {
      throw Error("Зайвий символ: " + this.tokens[this.pos]);
    }
  }
  
  take(token) {
    if (this.tokens[this.pos] !== token) return false;
    this.pos++;
    return true;
  }

  sum() {
    let left = this.product();
    while (true) {
      const a = left;
      if (this.take("+")) {
        const b = this.product();
        left = x => a(x) + b(x);
      } else if (this.take("-")) {
        const b = this.product();
        left = x => a(x) - b(x);
      } else return left;
    }
  }

  product() {
    let left = this.signed();
    while (true) {
      const a = left;
      if (this.take("*")) {
        const b = this.signed();
        left = x => a(x) * b(x);
      } else if (this.take("/")) {
        const b = this.signed();
        left = x => a(x) / b(x);
      } else return left;
    }
  }

  signed() {
    if (this.take("-")) {
      const inner = this.signed();
      return x => -inner(x);
    }
    if (this.take("+")) return this.signed();
    const base = this.atom();
    if (!this.take("^")) return base;
    const exponent = this.signed();
    return x => base(x) ** exponent(x);
  }

  group() {
    if (!this.take("(")) throw Error("Потрібна відкривальна дужка.");
    const inner = this.sum();
    if (!this.take(")")) throw Error("Бракує закривальної дужки.");
    return inner;
  }

  atom() {
    if (this.tokens[this.pos] === "(") return this.group();
    const token = this.tokens[this.pos++];
    if (token === "x") return x => x;
    if (token === "pi") return () => Math.PI;
    if (token === "e") return () => Math.E;
    if (/^(\d+|\d*\.\d+)$/.test(token)) {
      const number = Number(token);
      return () => number;
    }
    if (operations.has(token)) {
      const fn = operations.get(token);
      const arg = this.group();
      return x => fn(arg(x));
    }
    throw Error(token ? "Неочікуваний символ: " + token : "Незавершена формула.");
  }
}
