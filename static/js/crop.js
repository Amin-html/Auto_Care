const input = document.getElementById("id_photo");
const preview = document.getElementById("preview");
const rotate = document.getElementById("rotate");
const form = input.form;
let cropper;

input.addEventListener("change", () => {
  const file = input.files[0];
  if (!file) return;
  cropper?.destroy();
  preview.src = URL.createObjectURL(file);
  preview.hidden = rotate.hidden = false;
  cropper = new Cropper(preview, { aspectRatio: Number(input.dataset.ratio || 4 / 3), viewMode: 1 });
});

rotate.addEventListener("click", () => cropper.rotate(90));

form.addEventListener("submit", (e) => {
  if (!cropper) return;
  e.preventDefault();
  const ratio = Number(input.dataset.ratio || 4 / 3);
  const width = Number(input.dataset.width || 1200);
  cropper.getCroppedCanvas({ width, height: width / ratio, fillColor: "#000" }).toBlob((blob) => {
    const data = new DataTransfer();
    data.items.add(new File([blob], "car.jpg", { type: "image/jpeg" }));
    input.files = data.files;
    form.submit();
  }, "image/jpeg", 0.9);
});
