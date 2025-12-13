document.addEventListener('DOMContentLoaded', function() {
  var slider = document.getElementById('slider-range');
  if (!slider) return;
  var min = parseInt(slider.dataset.min);
  var max = parseInt(slider.dataset.max);
  var startMin = parseInt(slider.dataset.startmin);
  var startMax = parseInt(slider.dataset.startmax);
  function formatCLP(n) {
    return n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }
  noUiSlider.create(slider, {
    start: [startMin, startMax],
    connect: true,
    range: {
      'min': min,
      'max': max
    },
    tooltips: [false, false],
    format: {
      to: function (value) { return '$' + formatCLP(Math.round(value)); },
      from: function (value) { return Number(value.replace(/[^\d]/g, '')); }
    }
  });
  var inputMin = document.getElementById('inputMin');
  var inputMax = document.getElementById('inputMax');
  var minLabel = document.getElementById('minLabel');
  var maxLabel = document.getElementById('maxLabel');
  var form = document.getElementById('priceFilterForm');
  slider.noUiSlider.on('update', function(values, handle) {
    var minVal = Math.round(slider.noUiSlider.get()[0].toString().replace(/[^\d]/g, ''));
    var maxVal = Math.round(slider.noUiSlider.get()[1].toString().replace(/[^\d]/g, ''));
    inputMin.value = minVal;
    inputMax.value = maxVal;
    minLabel.textContent = '$' + formatCLP(minVal);
    maxLabel.textContent = '$' + formatCLP(maxVal);
  });
  slider.noUiSlider.on('change', function() {
    form.submit();
  });
});
