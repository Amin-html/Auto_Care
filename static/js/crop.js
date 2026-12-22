const input = document.getElementById("id_photo");
const preview = document.getElementById("preview");
const rotate = document.getElementById("rotate");
const form = document.getElementById("car-form");
let cropper;

input.addEventListener("change", () => {
  const file = input.files[0];
  if (!file) return;
  cropper?.destroy();
  preview.src = URL.createObjectURL(file);
  preview.hidden = rotate.hidden = false;
  cropper = new Cropper(preview, { aspectRatio: 4 / 3, viewMode: 1 });
});

rotate.addEventListener("click", () => cropper.rotate(90));

form.addEventListener("submit", (e) => {
  if (!cropper) return;
  e.preventDefault();
  cropper.getCroppedCanvas({ width: 1200, height: 900, fillColor: "#000" }).toBlob((blob) => {
    const data = new DataTransfer();
    data.items.add(new File([blob], "car.jpg", { type: "image/jpeg" }));
    input.files = data.files;
    form.submit();
  }, "image/jpeg", 0.9);
});