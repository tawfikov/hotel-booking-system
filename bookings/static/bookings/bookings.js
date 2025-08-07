document.addEventListener('DOMContentLoaded', function () {
    const checkIn = document.querySelector('input[name="checkin"]');
    const checkOut = document.querySelector('input[name="checkout"]');

    const today = new Date().toISOString().split('T')[0];

    checkIn.min = today;

    // Whenever the check-in date is changed,
    // update the min of check-out to be the same or later
    checkIn.addEventListener('change', function () {
        const selected = new Date(checkIn.value);
        if (checkIn.value) {
            const minCheckOut = new Date(selected);
            minCheckOut.setDate(minCheckOut.getDate() + 1);
            checkOut.min = minCheckOut.toISOString().split('T')[0];

            if (checkOut.value && new Date(checkOut.value) < minCheckOut) {
                checkOut.value = '';
            }
        } else {
            checkOut.min = today;
        }
    });
});
