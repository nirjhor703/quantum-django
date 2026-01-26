$(document).ready(function() {
    let offset_left = 0;
    const limit_left = 20;
    let loading_left = false;
    let allLoaded_left = false;

    function loadMoreDataLeft() {
        if (loading_left || allLoaded_left) return;
        loading_left = true;

        const branch_id = $('#branch_combo').val();
        const all_search_left = $('#all_search_left').val() || '';

        console.log("SEARCH LEFT VALUE:", all_search_left);

        $.ajax({
            url: '/load-table-left/',
            method: 'GET',
            data: {
                branch: branch_id,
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
                    // WhatsApp-এর জন্য ফোন নম্বর থেকে শুধু সংখ্যাগুলো ফিল্টার করা
                    const cleanPhone = item.phone.toString().replace(/\D/g, '');
                
                    const row = `
                        <tr class="class-row"
                            data-regno="${item.reg_no}"
                            data-name="${item.u_name}"
                            data-phone="${item.phone}"
                            data-branch="${item.branch || ''}"
                            data-sl="${item.sl || ''}">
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
                                <button type="button" class="btn btn-sm btn-danger removeBtnLeft" style="display:none" data-regno="${item.reg_no}">X</button>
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

    $(document).on('change', '#branch_combo', function() {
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
                error: function (xhr) {
                    alert('❌ Failed to remove communicator');
                }
            });
        }
    });

    function clear_communication_data() {
        document.getElementById("communication-reg-no").value = '';
        document.getElementById("communication-name").value = '';
        document.getElementById("communication-mobile").value = '';
        document.getElementById("communication-branch").value = '';
        document.getElementById("communication-photo").src = '/media/none.jpg';
    }

    $(document).on("click", "#tableBodyLeft tr", function () {
        clear_communication_data();
        document.getElementById("reg-no").value = $(this).data('regno');
        document.getElementById("name").value = $(this).data('name');
        document.getElementById("mobile").value = $(this).data('phone');
        document.getElementById("branch").value = $(this).data('branch');
        document.getElementById("photo").src = '/media/none.jpg';
        if ($(this).data('sl')) {
            document.getElementById("photo").src = `/media/${$(this).data('sl')}.jpeg`;
        }
        // remove previous highlight
        $("#tableBodyLeft tr").removeClass("selected-row");

        // highlight clicked row
        $(this).addClass("selected-row");

        // store index for keyboard navigation
        currentIndex = $(this).index();

        console.log("Row selected:", {
            regno: $(this).data("regno"),
            index: currentIndex
        });
    });


});