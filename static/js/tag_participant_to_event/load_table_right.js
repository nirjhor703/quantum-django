 
$(document).ready(function() {
    let offset_right = 0;
    const limit_right = 20;
    let loading_right = false;
    let allLoaded_right = false;

    function loadMoreDataRight() {
        if (loading_right || allLoaded_right) return;
        loading_right = true;

        const event_id = $('#event').val();
        const all_search_right = $('#all_search_right').val() || '';

        console.log('all_search_right')

        $.ajax({
            url: '/tag-participant-to-event-show-right/',
            method: 'GET',
            data: {
                event: event_id,
                offset: offset_right,
                limit: limit_right,
                all_search_right: all_search_right,
            },
            dataType: 'json',
            success: function(response) {
                const tbody = $('#tableBodyRight');

                // Expect response.data or response.data_right
                const dataList = response.data || response.data_all || [];

                if (dataList.length === 0) {
                    allLoaded_right = true;
                    if (offset_right === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    const row = `
                        <tr data-regno="${item.reg_no}">
                            <td>${item.sl}</td>
                            <td>${item.u_name}</td>
                            <td>${item.reg_no}</td>
                            <td>${item.phone}</td>
                            <td>${item.gender}</td>
                            <td>${item.branch || ''}</td>
                            <td>
                                <img src="/media/${item.sl}.jpeg"
                                    alt="Photo"
                                    style="max-width:40px; max-height:40px;"
                                    class="img-thumbnail"
                                    onerror="this.onerror=null;this.src='/media/none.jpg';">
                            </td>
                            <td>
                                <button type="button" class="btn btn-sm btn-success addToEventBtnRight" data-regno="${item.reg_no}">Add</button>
                            </td>
                        </tr>`;
                    tbody.append(row);
                });

                offset_right += dataList.length;
                if (dataList.length < limit_right) allLoaded_right = true;
            },
            complete: function() {
                loading_right = false;
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    }

    // ✅ Reload function
    function reloadRightTable() {
        $('#tableBodyRight').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset_right = 0;
        allLoaded_right = false;
        loadMoreDataRight();
    }

    window.reloadRightTable = reloadRightTable; // ✅ make it global

    // // ✅ Attach reload button
    // $('#reloadBtnRight').on('click', reloadRightTable);

    // ✅ Infinite scroll
    $('#tableContainerRight').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreDataRight();
        }
    });

    // ✅ Example: load data initially
    reloadRightTable();

    $(document).on('change', '#event', function() {
        reloadRightTable();
    });

    $(document).on('click', '#searchBtnRight', function(e) {
        e.preventDefault();
        offset_right = 0;
        allLoaded_right = false;
        reloadRightTable();
    });

    // ✅ Example: handle remove button click (reload after delete)
    // $(document).on('click', '.removeBtnRight', function() {
    //     const reg_no = $(this).data('regno');
    //     const event_id = $('#event').val();

    //     if (confirm('Remove this participant?')) {
    //         $.post('/tag-participant-remove/', { event: event_id, reg_no: reg_no })
    //         .done(() => reloadRightTable());
    //     }
    // });

    // ----------------------------
    // Add participant button
    // ----------------------------
    $(document).on('click', '.addToEventBtnRight', function(e) {
        e.preventDefault(); // stop form submission
        const tr = $(this).closest('tr');
        const reg_no = tr.data('regno');
        const event_id = $('#event').val();

        if (!reg_no) return alert("❌ No participant selected");

        if (confirm("Confirm to ADD this participant?")) {
            $.ajax({
                url: '/tag-participant-to-event/',
                type: 'POST',
                headers: { 'X-CSRFToken': csrftoken },  // ✅ critical
                data: { event: event_id, reg_no: reg_no },
                dataType: 'json',
                success: function(response) {
                    console.log("Server returned:", response); // 👈 add this
                    if (response.status === 'success') {
                        reloadRightTable();
                        reloadLeftTable();
                        alert(response.message || "✅ Save successful!");
                    } else {
                        alert(response.message || "Error occurred");
                    }
                },
                error: function(xhr, status, error) {
                    console.log(xhr.responseText); // Debug: see server error
                    alert("❌ Server error: " + error);
                }
            });
        }
    });

    
});
