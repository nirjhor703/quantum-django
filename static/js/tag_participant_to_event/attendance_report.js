$('#printBtn').click(function () {
    const eventId = $('#event').val();
    const date = $('#att_date').val();

    if (!eventId || !date) {
        alert('Please select an event and date before viewing the report.');
        return;
    }

    window.location.href = `/attendance/report/?event_id=${eventId}&date=${date}`;
});
