document.addEventListener("DOMContentLoaded", () => {
  const modal = document.getElementById("orderModal");
  const closeModal = document.getElementById("closeModal");

  const modalCustomer = document.getElementById("modalCustomer");
  const modalEmail = document.getElementById("modalEmail");
  const modalPhone = document.getElementById("modalPhone");
  const modalProduct = document.getElementById("modalProduct");
  const modalQuantity = document.getElementById("modalQuantity");
  const modalTotal = document.getElementById("modalTotal");
  const modalAddress = document.getElementById("modalAddress");
  const modalPayment = document.getElementById("modalPayment");
  const modalDelivery = document.getElementById("modalDelivery");
  const modalStatus = document.getElementById("modalStatus");

  document.querySelectorAll("[data-order-row]").forEach(row => {
    const viewButton = row.querySelector(".view-btn");
    if (!viewButton) return;

    viewButton.addEventListener("click", () => {
      modalCustomer.textContent = row.dataset.customer || "";
      modalEmail.textContent = row.dataset.email || "";
      modalPhone.textContent = row.dataset.phone || "";
      modalProduct.textContent = row.dataset.product || "";
      modalQuantity.textContent = row.dataset.quantity || "";
      modalTotal.textContent = row.dataset.total || "";
      modalAddress.textContent = row.dataset.address || "";
      modalPayment.textContent = row.dataset.payment || "";
      modalDelivery.textContent = row.dataset.delivery || "";
      modalStatus.textContent = row.dataset.status || "";

      modal.style.display = "block";
    });
  });

  closeModal?.addEventListener("click", () => {
    modal.style.display = "none";
  });

  window.addEventListener("click", (event) => {
    if (event.target === modal) {
      modal.style.display = "none";
    }
  });
});

function confirmLogout() {
  return confirm("Are you sure you want to log out?");
}