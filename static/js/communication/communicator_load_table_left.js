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

        console.log("SEARCH LEFT VALUE:", all_search_left);

        $.ajax({
            url: '/communicator-load-table-left/',
            method: 'GET',
            data: {
                event: event_id,
                offset: offset_left,
                limit: limit_left,
                all_search_left: all_search_left,
            },
            dataType: 'json',
            success: function(response) {
                const tbody = $('#tableBodyLeft');

                // Expect response.data or response.data_left
                const dataList = response.data || response.data_left || [];

                if (dataList.length === 0) {
                    allLoaded_left = true;
                    if (offset_left === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    // WhatsApp লিঙ্কের জন্য নম্বর থেকে স্পেস বা ড্যাশ সরিয়ে ফেলা
                    const cleanPhone = item.phone.toString().replace(/\D/g, '');
                
                    const row = `
                        <tr data-regno="${item.reg_no}">
                            <td>${item.sl}</td>
                            <td>${item.u_name}</td>
                            <td>${item.reg_no}</td>
                            <td>
                                <div class="d-flex align-items-center justify-content-between">
                                    <span>${item.phone}</span>
                                    <div class="ms-2" style="white-space: nowrap;">
                                        <a href="https://wa.me/${cleanPhone}" target="_blank" class="text-success me-2" title="WhatsApp">
                                            <i class="fab fa-whatsapp fa-lg"></i>
                                        </a>
                                        <a href="tel:${item.phone}" class="text-primary" title="Call">
                                            <i class="fas fa-phone-alt"></i>
                                        </a>
                                    </div>
                                </div>
                            </td>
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
                                <button type="button" class="btn btn-sm btn-danger removeBtnLeft" data-regno="${item.reg_no}">X</button>
                            </td>
                        </tr>`;
                    tbody.append(row);
                });

                offset_left += dataList.length;
                if (dataList.length < limit_left) allLoaded_left = true;
            },
            complete: function() {
                loading_left = false;
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    }

    // ✅ Reload function
    function reloadLeftTable() {
        $('#tableBodyLeft').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset_left = 0;
        allLoaded_left = false;
        loadMoreDataLeft();
    }

    window.reloadLeftTable = reloadLeftTable;  // ✅ make it global

    // // ✅ Attach reload button
    // $('#reloadBtnLeft').on('click', reloadLeftTable);

    // ✅ Infinite scroll
    $('#tableContainerLeft').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreDataLeft();
        }
    });

    // ✅ Example: load data initially
    reloadLeftTable();

    $(document).on('change', '#event', function() {
        reloadLeftTable();
    });

    $(document).on('click', '#searchBtnLeft', function(e) {
        e.preventDefault();
        offset_left = 0;
        allLoaded_left = false;
        reloadLeftTable();
    });

    // ✅ Example: handle remove button click (reload after delete)
    $(document).on('click', '.removeBtnLeft', function () {
        const reg_no = $(this).data('regno');

        console.log("reg_no-->>: ",reg_no);
        alert(reg_no);
        
        if (!reg_no) {
            alert('Invalid registration number');
            return;
        }

        if (confirm('Remove this communicator?')) {
            $.ajax({
                url: '/communicator-remove/',
                type: 'POST',
                data: { reg_no: reg_no },
                headers: {
                    'X-CSRFToken': getCookie('csrftoken') // Django CSRF
                },
                success: function (response) {
                    reloadLeftTable();
                },
                exists: function (response) {
                    alert(response.exists || "Can not remove!");
                },
                error: function (xhr) {
                    alert('❌ Failed to remove communicator');
                }
            });
        }
    });
    
});