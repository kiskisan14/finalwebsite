document.addEventListener("DOMContentLoaded", () => {
  const OUT_OF_STOCK_MESSAGE = "This product is out of stock. Please check back later.";
  const inventoryMap = {};
  const productCards = Array.from(document.querySelectorAll(".product-card"));

  injectStockOverlay(productCards);
  hydrateInventoryState(productCards);
  attachButtonHandlers();

  function injectStockOverlay(cards) {
    cards.forEach(card => {
      if (!card.querySelector(".stock-overlay")) {
        const badge = document.createElement("div");
        badge.className = "stock-overlay";
        badge.textContent = "Out of Stock";
        card.appendChild(badge);
      }
    });
  }

  async function hydrateInventoryState(cards) {
    try {
      const response = await fetch("/api/products/status");
      if (!response.ok) throw new Error("Failed to load inventory data.");
      const data = await response.json();
      data.forEach(product => {
        inventoryMap[normalize(product.name)] = product;
      });
      applyInventory(cards);
    } catch (error) {
      console.warn("Inventory status unavailable:", error);
    }
  }

  function applyInventory(cards) {
    cards.forEach(card => {
      const productName = normalize(card.querySelector("h3").textContent);
      const product = inventoryMap[productName];
      const isOutOfStock = product ? (!product.is_active || product.stock <= 0) : false;

      if (isOutOfStock) {
        markOutOfStock(card, product ? product.stock : 0);
      } else {
        clearOutOfStock(card);
      }
    });
  }

  function markOutOfStock(card, stock) {
    card.classList.add("out-of-stock");
    if (typeof stock !== "undefined") {
      card.dataset.stock = stock;
    }

    const qtyInput = card.querySelector(".quantity input");
    if (qtyInput) {
      qtyInput.disabled = true;
      qtyInput.value = 0;
    }

    card.querySelectorAll(".btn-action").forEach(btn => {
      btn.classList.add("disabled");
    });
  }

  function clearOutOfStock(card) {
    card.classList.remove("out-of-stock");
    delete card.dataset.stock;

    const qtyInput = card.querySelector(".quantity input");
    if (qtyInput) {
      qtyInput.disabled = false;
      if (!qtyInput.value || qtyInput.value === "0") {
        qtyInput.value = 1;
      }
    }

    card.querySelectorAll(".btn-action").forEach(btn => {
      btn.classList.remove("disabled");
    });
  }

  function normalize(value) {
    return (value || "").trim().toLowerCase();
  }

  function attachButtonHandlers() {
    document.querySelectorAll(".btn-action[href='order.html']").forEach(button => {
      button.addEventListener("click", handleAddToOrder);
    });

    document.querySelectorAll(".btn-action[href='checkout.html']").forEach(button => {
      button.addEventListener("click", handleBuyNow);
    });
  }

  function handleBuyNow(event) {
    event.preventDefault();
    const button = event.currentTarget;
    const card = button.closest(".product-card");
    if (!card) return;

    if (card.classList.contains("out-of-stock")) {
      alert(OUT_OF_STOCK_MESSAGE);
      return;
    }

    const product = extractProductDetails(card);
    if (!product) return;

    localStorage.setItem("orders", JSON.stringify([product]));

    const destination = button.getAttribute("href") || "checkout.html";
    window.location.href = destination;
  }

  function handleAddToOrder(event) {
    event.preventDefault();
    const card = event.currentTarget.closest(".product-card");
    if (!card) return;

    if (card.classList.contains("out-of-stock")) {
      alert(OUT_OF_STOCK_MESSAGE);
      return;
    }

    const product = extractProductDetails(card);
    if (!product) return;

    let orders = JSON.parse(localStorage.getItem("orders")) || [];
    const existingIndex = orders.findIndex(item => item.name === product.name);

    if (existingIndex !== -1) {
      orders[existingIndex].quantity += product.quantity;
    } else {
      orders.push(product);
    }

    localStorage.setItem("orders", JSON.stringify(orders));
    alert(`${product.quantity} x ${product.name} added to your order!`);
  }

  function extractProductDetails(card) {
    const name = card.querySelector("h3").textContent.trim();
    const priceText = card.querySelector(".price").textContent;
    const price = parseFloat(priceText.replace(/[^0-9.-]+/g, ""));
    const quantityInput = card.querySelector("input[type='number']");
    const quantity = parseInt(quantityInput.value, 10);
    const image = card.querySelector("img").getAttribute("src");

    if (isNaN(quantity) || quantity < 1) {
      alert("Please enter a valid quantity.");
      return null;
    }

    return { name, price, quantity, image };
  }
});
