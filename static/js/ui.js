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

// свайпер фото: палец на телефоне, стрелки и клавиатура на ПК
document.querySelectorAll(".swiper").forEach((box) => {
  const track = box.querySelector(".slides");
  const total = track.children.length;
  const count = box.querySelector(".count");
  const index = () => Math.round(track.scrollLeft / track.clientWidth);
  const show = () => { count.textContent = total ? `${index() + 1} из ${total}` : "Фото пока нет"; };
  const go = (step) => track.scrollTo({ left: ((index() + step + total) % total) * track.clientWidth, behavior: "smooth" });
  box.querySelector(".prev").onclick = () => go(-1);
  box.querySelector(".next").onclick = () => go(1);
  box.querySelectorAll(".prev, .next").forEach((b) => { b.hidden = total < 2; });
  document.addEventListener("keydown", (e) => {
    if (e.target.matches("input, textarea")) return;
    if (e.key === "ArrowLeft") go(-1);
    if (e.key === "ArrowRight") go(1);
  });
  track.addEventListener("scroll", show, { passive: true });
  show();
});

// быстрый выбор даты: ближайшие 14 дней
const date = document.querySelector('input[type="date"]');
if (date) {
  const row = document.createElement("div");
  row.className = "days";
  for (let i = 0; i < 14; i++) {
    const day = new Date(Date.now() + i * 864e5);
    const value = day.toLocaleDateString("en-CA", { timeZone: "Asia/Bishkek" });
    const b = chip(day.toLocaleDateString("ru-RU", { weekday: "short", day: "numeric", month: "short", timeZone: "Asia/Bishkek" }), () => {
      date.value = value;
      date.form.requestSubmit();
    });
    if (date.value === value) b.classList.add("on");
    row.append(b);
  }
  date.after(row);
}

// иконки по смыслу подписи
const ICONS = [
  [/услуг/i, "M14 6a4 4 0 0 0 5 5l-9 9a2 2 0 0 1-3-3z"],
  [/гараж|машин|автомобил/i, "M5 16v3M19 16v3M3 16v-4l2-6h14l2 6v4zM3 12h18"],
  [/мои записи|визит|истори|записаться|запись/i, "M4 5h16v15H4zM8 3v4M16 3v4M4 10h16"],
  [/диспетчер|выручк|^сом$/i, "M4 20V10M10 20V4M16 20v-7M3 20h18"],
  [/профил|войти|регистрац/i, "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0"],
  [/выйти/i, "M9 4H4v16h5M15 8l4 4-4 4M19 12H9"],
  [/удалить|отменить/i, "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"],
  [/сохранить|подтвердить|загрузить/i, "M5 12l5 5 9-10"],
  [/печать/i, "M7 8V3h10v5M7 17H4V9h16v8h-3M7 14h10v7H7z"],
  [/работ|заказ|изменить/i, "M4 20h4L19 9l-4-4L4 16zM13 7l4 4"],
];
document.querySelectorAll(".menu a, .menu button, main h1, main h2, main button:not(.chip):not(.prev):not(.next), [data-icon]").forEach((el) => {
  const found = ICONS.find(([re]) => re.test(el.dataset.icon || el.textContent.trim()));
  if (!found || el.querySelector("img")) return;
  el.insertAdjacentHTML("afterbegin", `<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${found[1]}"/></svg>`);
});
