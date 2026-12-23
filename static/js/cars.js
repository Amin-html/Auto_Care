const CARS = {
  "Audi": ["A4", "A6", "Q5", "Q7"],
  "BMW": ["3 Series", "5 Series", "M5", "X5", "X6"],
  "Chevrolet": ["Cobalt", "Cruze", "Malibu", "Spark"],
  "Daewoo": ["Matiz", "Nexia"],
  "Ford": ["Focus", "Explorer", "Mustang"],
  "Honda": ["Accord", "Civic", "CR-V", "Fit"],
  "Hyundai": ["Accent", "Elantra", "Sonata", "Santa Fe", "Tucson"],
  "Kia": ["K5", "Rio", "Sorento", "Sportage"],
  "Lada": ["Granta", "Niva", "Priora", "Vesta"],
  "Lexus": ["ES", "GX", "LX", "RX"],
  "Mazda": ["3", "6", "CX-5"],
  "Mercedes-Benz": ["C-Class", "E-Class", "S-Class", "G-Class", "GLE"],
  "Nissan": ["Qashqai", "Teana", "X-Trail"],
  "Porsche": ["911", "Cayenne", "Macan", "Panamera"],
  "Subaru": ["Forester", "Legacy", "Outback"],
  "Toyota": ["Camry", "Corolla", "Land Cruiser", "Prado", "RAV4"],
  "Volkswagen": ["Golf", "Jetta", "Passat", "Tiguan"],
};

const make = document.getElementById("id_make");
const model = document.getElementById("id_model");

function makeList(input, id) {
  const list = document.createElement("datalist");
  list.id = id;
  input.setAttribute("list", id);
  input.autocomplete = "off";
  input.after(list);
  return list;
}

function fill(list, values) {
  list.replaceChildren(...values.map((value) => new Option(value)));
}

if (make && model) {
  fill(makeList(make, "makes"), Object.keys(CARS));
  const models = makeList(model, "models");
  const update = () => {
    const typed = make.value.trim().toLowerCase();
    const key = Object.keys(CARS).find((name) => name.toLowerCase() === typed);
    fill(models, CARS[key] || []);
  };
  make.addEventListener("input", update);
  update();
}
