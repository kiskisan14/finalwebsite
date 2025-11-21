document.addEventListener("DOMContentLoaded", () => {
  const orderSummary = document.getElementById("orderSummary");
  const totalSection = document.getElementById("totalSection");
  const orderForm = document.getElementById("orderForm");
  const productNameInput = document.getElementById("product_name");
  const quantityInput = document.getElementById("quantity");
  const totalPriceInput = document.getElementById("total_price");
  const orderPayloadInput = document.getElementById("order_payload");

  const orderCompleted = document.body.dataset.orderComplete === "true";
  let orders = JSON.parse(localStorage.getItem("orders")) || [];
  let total = 0;

  if (orderCompleted) {
    localStorage.removeItem("orders");
    orders = [];
  }

  function renderOrderSummary() {
    orderSummary.innerHTML = "";
    total = 0;

    if (orders.length === 0) {
      orderSummary.innerHTML = '<div class="no-orders">Your order is empty.</div>';
      totalSection.textContent = "";
      return;
    }

    orders.forEach(order => {
      const itemDiv = document.createElement("div");
      itemDiv.classList.add("order-item");
      itemDiv.innerHTML = `
        <div class="order-left">
          <img src="${order.image}" alt="${order.name}" class="order-img">
          <div>
            <div class="item-name">${order.name}</div>
            <div class="item-details">₱${order.price.toFixed(2)} × ${order.quantity}</div>
          </div>
        </div>
        <div class="order-right">
          <div class="item-details">₱${(order.price * order.quantity).toFixed(2)}</div>
        </div>
      `;
      orderSummary.appendChild(itemDiv);
      total += order.price * order.quantity;
    });

    totalSection.textContent = `Total: ₱${total.toFixed(2)}`;
  }

  renderOrderSummary();

  orderForm.addEventListener("submit", (e) => {
    if (orders.length === 0) {
      e.preventDefault();
      alert("Your order is empty!");
      return;
    }

    const productSummary = orders.map(item => `${item.quantity}× ${item.name}`).join(", ");
    const totalQuantity = orders.reduce((sum, item) => sum + item.quantity, 0);
    const payload = orders.map(item => ({
      name: item.name,
      quantity: item.quantity
    }));

    productNameInput.value = productSummary;
    quantityInput.value = totalQuantity;
    totalPriceInput.value = total.toFixed(2);
    orderPayloadInput.value = JSON.stringify(payload);
  });
});
