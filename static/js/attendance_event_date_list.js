$(document).ready(function() {
    let offset_left = 0;
    const limit_left = 20;
    let loading_left = false;
    let allLoaded_left = false;

    function loadMoreDataLeft() {
        if (loading_left || allLoaded_left) return;
        loading_left = true;

        const event_id = $('#event').val();
        const all_search_left = $('#all_search_left').val() || '';

        console.log(">>>>>>",event_id);

        if (!event_id) return;

        $.ajax({
            url: '/init_attendance_list/',
            method: 'GET',
            data: {
                event: event_id,
                offset: offset_left,
                limit: limit_left,
                // all_search_left: all_search_left,
            },
            dataType: 'json',
            success: function(response) {
                const tbody = $('#tableBodyLeft');
                const dataList = response.attendance_date_list || [];

                console.log("---->>>>>>",event_id);
                console.log(">>>>>>",dataList)

                if (dataList.length === 0) {
                    allLoaded_left = true;
                    if (offset_left === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    const row = `
                        <tr data-attn_date="${item.attn_date}">
                            <td>${offset_left + index + 1}</td> <!-- ✅ Keep numbering continuous -->
                            <td>${item.attn_date}</td>
                            <td>${item.status}</td>
                        </tr>`;

                    tbody.append(row);
                });

                offset_left += dataList.length;
                if (dataList.length < limit_left) allLoaded_left = true;

            },
            complete: function() {
                loading_left = false;
            },
            // error: function(xhr, status, error) {
            //     alert("❌ Server error: " + error);
            // }
        });
    }

    // ✅ Reload function
    function reloadLeftTable() {
        $('#tableBodyLeft').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset_left = 0;
        allLoaded_left = false;
        loadMoreDataLeft();        
    }

    window.reloadLeftTable_attendance_date = reloadLeftTable;  // ✅ make it global

    $(document).on('change click', '#event', function() {
        reloadLeftTable_attendance_date();
    });

    // ✅ Infinite scroll
    $('#tableContainerLeft').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreDataLeft();
        }
    });

    // ✅ Example: load data initially
    reloadLeftTable_attendance_date();

    $(document).on('click', '#searchBtnLeft', function(e) {
        e.preventDefault();
        offset_left = 0;
        allLoaded_left = false;
        reloadLeftTable_attendance_date();        
    });

// Print Report button
$(document).on('click', '#printBtn', function() {
    const eventId = $('#event').val();
    const attDate = $('#att_date').val();

    if (!eventId || !attDate) {
        alert("Please select an event and date first!");
        return;
    }

    // Redirect to report page
    window.location.href = `/attendance/report/?event_id=${eventId}&date=${attDate}`;
});



    // $(document).on('click', '#tableBodyLeft tr', function() {
    //     const attn_date = $(this).data('attn_date');  // get value from data-attn_date
    //     $('#att_date').val(attn_date);                // set to input
    // });
    
});