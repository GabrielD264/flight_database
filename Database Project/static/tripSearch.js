document.addEventListener('DOMContentLoaded', function () {
    var oneWay = document.getElementById('one-way');
    var roundTrip = document.getElementById('round-trip');
    var returnDate = document.getElementById('returnDate');

    if (oneWay && roundTrip && returnDate) {
        oneWay.addEventListener('change', function () {
            returnDate.style.display = 'none';
        });
        roundTrip.addEventListener('change', function () {
            returnDate.style.display = 'block';
        });
    }
});
