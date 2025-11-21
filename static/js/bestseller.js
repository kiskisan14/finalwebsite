  function filterProducts(category) {
    const products = document.querySelectorAll('.product-card');

    products.forEach(product => {
      if (category === 'all') {
        product.style.display = 'block';
      } else if (product.classList.contains(category)) {
        product.style.display = 'block';
      } else {
        product.style.display = 'none';
      }
    });

    // Highlight active button
    const buttons = document.querySelectorAll('.category-buttons .btn');
    buttons.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
  }

