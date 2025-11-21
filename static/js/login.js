let currentReview = 0;
const reviews = document.querySelectorAll(".review");

setInterval(() => {
  reviews[currentReview].classList.remove("active");
  currentReview = (currentReview + 1) % reviews.length;
  reviews[currentReview].classList.add("active");
}, 4000);
