// ============================================================
// Frame & Focus - Admin Dashboard JavaScript
// Handles: live image preview, delete confirmation popup,
//          and toggling inline category edit forms.
// ============================================================

document.addEventListener("DOMContentLoaded", function () {
  // 1. Live preview when selecting a photo to upload
  const imageInput = document.getElementById("imageInput");
  const previewBox = document.getElementById("previewBox");

  if (imageInput && previewBox) {
    imageInput.addEventListener("change", function () {
      const file = imageInput.files[0];
      if (!file) return;

      const reader = new FileReader();
      reader.onload = function (event) {
        previewBox.innerHTML = `<img src="${event.target.result}" alt="Preview" />`;
      };
      reader.readAsDataURL(file);
    });
  }

  // 2. Ask before deleting a photograph, category, or message
  document.querySelectorAll(".confirm-delete").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      const itemLabel = form.dataset.item || "this item";
      const ok = window.confirm("Are you sure you want to delete " + itemLabel + "?");
      if (!ok) {
        event.preventDefault();
      }
    });
  });

  // 3. Toggle inline edit form for categories
  document.querySelectorAll(".toggle-edit-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const targetId = btn.dataset.target;
      const editForm = document.getElementById(targetId);
      if (editForm) {
        editForm.classList.toggle("show");
      }
    });
  });
});
