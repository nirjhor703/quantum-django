 
$(document).ready(function() {
    let offset = 0;
    const limit = 20;
    let loading = false;
    let allLoaded = false;

    function loadMoreData() {
        if (loading || allLoaded) return;
        loading = true;

        const event_id = $('#event').val();

        console.log(event_id)

        $.ajax({
            url: '/events-schedule-list/',
            method: 'GET',
            data: {
                event: event_id,
                offset: offset,
                limit: limit,
            },
            dataType: 'json',
            success: function(response) {
                const tbody = $('#tableBody');

                // Expect response.data or response.data
                const dataList = response.data || response.events_schedule_list || [];

                if (dataList.length === 0) {
                    allLoaded = true;
                    if (offset === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    const disabled = item.status == 1 ? 'disabled' : '';
                    const row = `
                        <tr data-eventid="${item.event_id}">
                            <td>${item.event_id}</td>
                            <td>${item.date}</td>
                            <td>${item.status}</td>                     
                            <td>
                                <button type="button" class="btn btn-sm btn-warning removeBtn" data-eventid="${item.event_id}" ${disabled}>❌</button>
                            </td>
                        </tr>`;
                    tbody.append(row);
                });

                offset += dataList.length;
                if (dataList.length < limit) allLoaded = true;

                const tot_count = response.count; 
                $('#tot_row').text(tot_count);
            },
            complete: function() {
                loading = false;
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    }

    // ✅ Reload function
    function reloadTable() {
        $('#tableBody').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset = 0;
        allLoaded = false;
        loadMoreData();
    }

    window.reloadTable = reloadTable; // ✅ make it global

    // // ✅ Attach reload button
    // $('#reloadBtn').on('click', reloadTable);

    // ✅ Infinite scroll
    $('#tableContainer').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreData();
        }
    });

    // ✅ Example: load data initially
    reloadTable();

    $(document).on('change click', '#event', function() {
        reloadTable();
    });

    $(document).on('click', '#searchBtn', function(e) {
        e.preventDefault();
        offset = 0;
        allLoaded = false;
        reloadTable();
    });

    // ✅ Example: handle remove button click (reload after delete)
    $(document).on('click', '.removeBtn', function() {
        // const event_id = $('#event').val();
        // const schedule_date = document.getElementById('schedule_date').value;

        // Find the clicked row
        const row = $(this).closest('tr');

        // Pick values from specific columns (0 = first column, 1 = second, etc.)
        const event_id = row.find('td:eq(0)').text().trim();   // Event ID column
        const schedule_date = row.find('td:eq(1)').text().trim(); // Schedule Date column

        console.log("Event ID:", event_id);
        console.log("Schedule Date:", schedule_date);

        if (confirm('Remove this schedule?')) {
            $.ajax({
                url: '/events-schedule-remove/',
                method: 'POST',
                data: {
                    'event': event_id,
                    'date': schedule_date,
                },
                dataType: 'json',
                success: function(data) {
                    if (data.status === 'success') {
                        alert("✅ Save successful!");
                    } 
                    else if (data.status === 'exists') {
                        alert("⚠️ Attendance already EXISTS");
                    } 
                    else {
                        alert("❌ Error: " + data.message);
                    }
                }            
            });
        }
    });
$('#rowsPerPage').change(function(){
    let rows = $(this).val();
    window.location.href = '?rows=' + rows; // reload page with new rows per page
});

});
