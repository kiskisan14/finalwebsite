document.addEventListener("DOMContentLoaded", () => {
  const customerName = document.getElementById("customerName");
  const profileEmail = document.getElementById("profileEmail");
  const profilePhone = document.getElementById("profilePhone");
  const profileAddress = document.getElementById("profileAddress");
  const profileCity = document.getElementById("profileCity");
  const ordersList = document.getElementById("ordersList");
  const logoutBtn = document.getElementById("logoutBtn");

  // Load saved orders from localStorage
  let allOrders = JSON.parse(localStorage.getItem("submittedOrders")) || [];

  if (allOrders.length === 0) {
    ordersList.innerHTML = '<div class="no-orders">You have no past orders yet.</div>';
    return;
  }

  // Get latest order (for displaying profile + name)
  const latest = allOrders[allOrders.length - 1];
  const customer = latest.customer;

  // Fill profile
  customerName.textContent = customer.name;
  profileEmail.textContent = customer.email;
  profilePhone.textContent = customer.phone;
  profileAddress.textContent = customer.address;
  profileCity.textContent = customer.city;

  // Display all orders belonging to this customer
  let customerOrders = allOrders.filter(o => o.customer.email === customer.email);

  customerOrders.forEach((order, index) => {
    const div = document.createElement("div");
    div.classList.add("order-item");

    div.innerHTML = `
      <h3>Order #${index + 1}</h3>
      <p><strong>Items:</strong> ${order.orders.map(i => i.name).join(", ")}</p>
      <p><strong>Total:</strong> ₱${order.total.toFixed(2)}</p>
      <p class="order-status"><strong>Status:</strong> ${order.status}</p>
      <p><small>Placed on: ${order.timestamp}</small></p>
    `;

    ordersList.appendChild(div);
  });

  logoutBtn.addEventListener("click", () => {
    window.location.href = "login.html";
  });
});

function confirmLogout() {
    return confirm("Are you sure you want to log out?");
}
