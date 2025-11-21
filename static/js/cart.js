function updateCartIcon() {
  const cart = JSON.parse(localStorage.getItem("orders")) || [];
  const icon = document.querySelector(".cart-icon i");
  icon.setAttribute("data-count", cart.length);
}
updateCartIcon();
