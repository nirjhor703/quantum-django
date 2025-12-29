function triggerAttendanceCount() {
    const selectedDate = $('#att_date').val();
    const event_id = $('#event').val();


    // console.log("Event ID:", event_id);
    // console.log("Selected Date:", selectedDate);
    if (event_id && selectedDate) {
        const item_count = {
            event_id: event_id,
            date: selectedDate
        };
    
        console.log("🔁 Fetching attendance count for Event:", event_id, "Date:", selectedDate);
        AttendanceCount(item_count);
    } else {
        console.warn("Event ID or Date missing!");
    }
}