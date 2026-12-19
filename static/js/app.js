// Small frontend enhancement: ask for confirmation before removing a cart item.
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".remove-button").forEach((button) => {
    button.addEventListener("click", (event) => {
      if (!window.confirm("Remove this product from your cart?")) {
        event.preventDefault();
      }
    });
  });
});
