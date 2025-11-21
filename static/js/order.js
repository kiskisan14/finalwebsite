document.addEventListener("DOMContentLoaded", () => {
  const orderContainer = document.getElementById("orderContainer");

  function renderOrders() {
    let orders = JSON.parse(localStorage.getItem("orders")) || [];
    orderContainer.innerHTML = "";

    if (orders.length === 0) {
      orderContainer.innerHTML = '<div class="no-orders">Your order is empty.</div>';
      return;
    }

    orders.forEach((order, index) => {
      const orderDiv = document.createElement("div");
      orderDiv.classList.add("order-item");

      orderDiv.innerHTML = `
        <div class="order-left">
          <img src="${order.image}" alt="${order.name}" class="order-img">
          <div>
            <div class="item-name">${order.name}</div>
            <div class="item-details">₱${order.price.toFixed(2)} ×
            <input type="number" class="quantity-input" min="1" max="10" value="${order.quantity}" data-index="${index}"></div>
          </div>
        </div>
        <div class="order-right">
          <div class="item-details">₱${(order.price * order.quantity).toFixed(2)}</div>
          <button class="cancel-btn" data-index="${index}">Delete</button>
        </div>
      `;

      orderContainer.appendChild(orderDiv);
    });

    // Add event listeners for quantity changes
    const quantityInputs = document.querySelectorAll(".quantity-input");
    quantityInputs.forEach(input => {
      input.addEventListener("change", (e) => {
        const idx = e.target.dataset.index;
        const newQty = parseInt(e.target.value);
        if (newQty < 1) return;
        orders[idx].quantity = newQty;
        localStorage.setItem("orders", JSON.stringify(orders));
        renderOrders(); // re-render to update total
      });
    });

    // Add event listeners for delete buttons
    const deleteButtons = document.querySelectorAll(".cancel-btn");
    deleteButtons.forEach(btn => {
      btn.addEventListener("click", (e) => {
        const idx = e.target.dataset.index;
        orders.splice(idx, 1);
        localStorage.setItem("orders", JSON.stringify(orders));
        renderOrders();
      });
    });
  }

  renderOrders();
});
