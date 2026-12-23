const burger = document.getElementById("burger");
const menu = document.getElementById("menu");
burger?.addEventListener("click", () => {
  burger.setAttribute("aria-expanded", menu.classList.toggle("open"));
});

const blocks = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("shown");
      observer.unobserve(entry.target);
    });
  });
  blocks.forEach((block) => observer.observe(block));
} else {
  blocks.forEach((block) => block.classList.add("shown"));
}

function chip(text, onClick) {
  const b = document.createElement("button");
  b.type = "button";
  b.className = "chip";
  b.textContent = text;
  b.addEventListener("click", () => onClick(b));
  return b;
}

// мастер: пробег из карточки
document.querySelectorAll("[data-fill]").forEach((b) => {
  b.addEventListener("click", () => { b.form.elements[b.dataset.fill].value = b.dataset.value; });
});

// мастер: услуги с ценами берём со страницы услуг
const picks = document.getElementById("picks");
if (picks) {
  const set = (name, value) => { document.querySelector(`[name="${name}"]`).value = value; };
  const choose = (b) => {
    set("title", b.dataset.name);
    set("unit_price", b.dataset.price);
    set("quantity", 1);
    picks.querySelectorAll(".chip").forEach((x) => x.classList.toggle("on", x === b));
  };
  const booked = picks.firstElementChild;
  booked.addEventListener("click", () => choose(booked));
  fetch(picks.dataset.url).then((r) => r.text()).then((html) => {
    new DOMParser().parseFromString(html, "text/html").querySelectorAll("article[data-price]").forEach((a) => {
      if (a.dataset.name === booked.dataset.name) return;
      const b = chip(`${a.dataset.name} · ${a.dataset.price} сом`, choose);
      Object.assign(b.dataset, { name: a.dataset.name, price: a.dataset.price });
      picks.append(b);
    });
  }).catch(() => {});
}

// гараж: фильтр марка → модель и карточка машины
const makes = document.getElementById("makes");
if (makes) {
  const cards = [...document.querySelectorAll("article[data-make]")];
  const models = document.getElementById("models");
  const unique = (list) => [...new Set(list)].sort();
  let make = "", model = "";
  const draw = () => {
    cards.forEach((c) => {
      c.hidden = Boolean((make && c.dataset.make !== make) || (model && c.dataset.model !== model));
    });
    const row = (box, values, current, pick) => box.replaceChildren(...values.map((v) => {
      const b = chip(v, () => { pick(v === current ? "" : v); draw(); });
      b.classList.toggle("on", v === current);
      return b;
    }));
    row(makes, unique(cards.map((c) => c.dataset.make)), make, (v) => { make = v; model = ""; });
    row(models, make ? unique(cards.filter((c) => c.dataset.make === make).map((c) => c.dataset.model)) : [], model, (v) => { model = v; });
  };
  draw();
}
