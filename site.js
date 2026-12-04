document.addEventListener('DOMContentLoaded', function () {
  var t = document.querySelector('.nav-toggle');
  var links = document.querySelector('nav.links');
  if (t && links) t.addEventListener('click', function () { links.classList.toggle('open'); });
  var y = document.querySelector('.year');
  if (y) y.textContent = new Date().getFullYear();
});
