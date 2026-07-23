/* exported validateForm */

// Frontend validation (mirrors backend allow-list check).
// Not a security control on its own -- backend is authoritative --
// just gives the user immediate feedback.
function validateForm() {
  var input = document.getElementById('q');
  var term = input.value;
  var pattern = /^[A-Za-z0-9 ]{1,50}$/;
  if (!pattern.test(term)) {
    alert('Invalid search term. Use only letters, digits and spaces (1-50 characters).');
    return false;
  }
  return true;
}
