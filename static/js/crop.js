// Кадрирование любого загружаемого фото, по очереди для нескольких файлов
function editImage(file, ratio, width) {
  return new Promise((resolve) => {
    const dialog = document.createElement("dialog");
    dialog.innerHTML = `<div style="height:60vh"><img alt="" style="max-width:100%"></div>
      <div class="chips"><button type="button" class="chip" data-a="in">Ближе</button>
      <button type="button" class="chip" data-a="out">Дальше</button>
      <button type="button" class="chip" data-a="turn">Повернуть</button>
      <button type="button" class="chip" data-a="skip">Убрать</button>
      <button type="button" class="chip on" data-a="ok">Готово</button></div>`;
    document.body.append(dialog);
    dialog.showModal();
    const img = dialog.querySelector("img");
    img.src = URL.createObjectURL(file);
    const cropper = new Cropper(img, { aspectRatio: ratio, viewMode: 1, autoCropArea: 1 });
    const done = (result) => { cropper.destroy(); dialog.remove(); resolve(result); };
    dialog.addEventListener("cancel", () => done(null));
    dialog.addEventListener("click", (e) => {
      const action = e.target.dataset.a;
      if (action === "in") cropper.zoom(0.1);
      if (action === "out") cropper.zoom(-0.1);
      if (action === "turn") cropper.rotate(90);
      if (action === "skip") done(null);
      if (action === "ok") {
        cropper.getCroppedCanvas({ width, height: width / ratio, fillColor: "#000" })
          ?.toBlob((blob) => done(new File([blob], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" })), "image/jpeg", 0.9);
      }
    });
  });
}

document.querySelectorAll('input[type=file][accept^="image"]').forEach((input) => {
  input.addEventListener("change", async () => {
    if (!window.Cropper) return;
    const result = new DataTransfer();
    for (const file of [...input.files]) {
      const edited = await editImage(file, Number(input.dataset.ratio || 4 / 3), Number(input.dataset.width || 1200));
      if (edited) result.items.add(edited);
    }
    input.files = result.files;
  });
});
