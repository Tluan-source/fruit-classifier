const dropArea = document.getElementById("drop-area");
const fileInput = document.getElementById("file-input");
const preview = document.getElementById("preview");

/* ===============================
   RESTORE IMAGE AFTER POST
================================ */
window.addEventListener("DOMContentLoaded", () => {
     const savedImage = sessionStorage.getItem("previewImage");
     if (savedImage) {
          preview.src = savedImage;
          preview.style.display = "block";
          dropArea.classList.add("has-image");
     }
});

/* ===============================
   CLICK
================================ */
dropArea.onclick = () => fileInput.click();

/* ===============================
   DRAG & DROP
================================ */
dropArea.ondragover = (e) => {
     e.preventDefault();
     dropArea.classList.add("hover");
};

dropArea.ondragleave = () => dropArea.classList.remove("hover");

dropArea.ondrop = (e) => {
     e.preventDefault();
     dropArea.classList.remove("hover");
     setFile(e.dataTransfer.files[0]);
};

/* ===============================
   PASTE IMAGE
================================ */
document.addEventListener("paste", (e) => {
     for (const item of e.clipboardData.items) {
          if (item.type.includes("image")) {
               setFile(item.getAsFile());
          }
     }
});

/* ===============================
   FILE INPUT
================================ */
fileInput.onchange = () => setFile(fileInput.files[0]);

/* ===============================
   SET FILE + SAVE IMAGE
================================ */
function setFile(file) {
     if (!file) return;

     // gán lại file cho input để Flask nhận
     const dt = new DataTransfer();
     dt.items.add(file);
     fileInput.files = dt.files;

     const reader = new FileReader();
     reader.onload = () => {
          preview.src = reader.result;
          preview.style.display = "block";
          dropArea.classList.add("has-image");

          // 🔒 LƯU ẢNH ĐỂ GIỮ SAU POST
          sessionStorage.setItem("previewImage", reader.result);
     };
     reader.readAsDataURL(file);
}

/* ===============================
   RESET
================================ */
function resetForm() {
     sessionStorage.removeItem("previewImage");
     location.reload(true);
}
