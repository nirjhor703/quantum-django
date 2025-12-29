
    $(document).ready(function(){

        $('#searchBtn').click(function(e) {
            e.preventDefault();   // stop the page from reloading
            // var event_id = $(this).val();
            var event_id = $('#event').val();
            var qr = $('#std_qr_regno2').val().trim();
            const selectedDate = document.getElementById('att_date').value;
            // console.log(event_id);
            // console.log(qr);
            if (!qr) {
                alert("Please enter a QR or Reg No.");
                $('#std_qr_regno2').val('').focus();
                $('#cardRegNo2, #cardName, #cardPhone, #cardQtStatus, #cardBranch').text('---');
                $('#cardPhoto').attr('src', '/media/none.jpg');
                return;
            }
            $.ajax({
                // url: "{% url 'attendance_new' %}",
                url: attendanceUrl,
                method: "GET",
                data: {
                    "event": event_id,                    // 🔥 Must match the key name in Django: request.GET.get("event")
                    "std_qr_regno2": qr                   // 🔥 Must match the key name in Django: request.GET.get("event")
                },
                success: function(data) {    

                    // console.log(data); // ✅ You’ll see the full JSON  
                    if (data.event_tag_list.length > 0) {  
                        const user = data.event_tag_list[0];  // take the first record

                        $('#cardName').text(user.u_name);
                        $('#cardRegNo2').text(user.reg_no);
                        $('#cardPhone').text(user.phone);
                        $('#cardQtStatus').text(user.qt_status);
                        $('#cardBranch').text(user.branch);
                        // $('#cardPhoto').attr('src', `/media/${data.id}.jpeg`);
                        const img = document.getElementById("cardPhoto");
                        img.onerror = () => { img.src = "/media/none.jpg"; };
                        // img.src = `/media/${data.id}.jpeg`;
                        img.src = `/media/${user.sl}.jpeg`;
                        
                        const qr = user.reg_no;

                        console.log(event_id);
                        console.log(qr);
                        console.log(selectedDate); 
                        // Check if this reg_no already has attendance for this event and date
                        const exists = data.attendance_check_list.some(function(item) {
                            return (
                                // (
                                //     item.reg_no.trim().toLowerCase() === qr.trim().toLowerCase() ||
                                //     (item.qr_url && item.qr_url.trim().toLowerCase() === qr.trim().toLowerCase())
                                // ) &&
                                item.reg_no.trim().toLowerCase() === qr.trim().toLowerCase() &&
                                item.event_id === parseInt(event_id) &&
                                item.date === selectedDate
                            );
                        });

                        if (exists) {
                            $('#cardMsg')
                            .text("Already In The Attendance List!")
                            .removeClass()
                            .css({                                
                                'background-color': 'orange',
                                'color': '#fff',
                                'padding': '10px',
                                'border-radius': '6px'
                            });
                        } 
                        else {
                            const item = {
                                event_id: event_id,
                                reg_no: qr,
                                date: selectedDate
                            };
                            saveAttendance(item);
                            $('#cardMsg')
                                .text("Attendance Successful!")
                                .removeClass()
                                .css({
                                    'background-color': 'green',
                                    'color': 'white',
                                    'padding': '10px',
                                    'border-radius': '6px'
                                }); 

                            // const eventexists = data.events.some(function(item) {
                            //     return (
                            //         item.event_id === parseInt(event_id) &&
                            //         item.all === 1
                            //     );
                            // });
                            // if (eventexists) {
                            //     const item = {
                            //         event_id: event_id,
                            //         reg_no: qr,
                            //         date: selectedDate
                            //     };
                            //     saveAttendance(item);
                            //     $('#cardMsg')
                            //         .text("Attendance Successful!")
                            //         // .removeClass()
                            //         .css({
                            //             'background-color': 'green',
                            //             'color': 'white'
                            //         });  
                            // }
                        }
                        
                    } 
                    else {
                    
                        // $('#cardMsg')
                        //     .text(data.message)
                        //     .removeClass()       // remove any previous message style
                        //     .addClass("msg-error");
                        
                        // console.log("DB:",qr);   

                        $('#cardRegNo2, #cardName, #cardPhone, #cardQtStatus, #cardBranch').text('-00--');
                        $('#cardPhoto').attr('src', '/media/none.jpg');
                        // $('#cardMsg').text(data.message).css({
                        //         'background-color': 'red',
                        //         'color': 'white'
                        //     });
                        
                        
                        // console.log(event_id);
                        // console.log("DB--1:",$('#std_qr_regno2').val());
                        // console.log(selectedDate); 
                        if ($('#std_qr_regno2').val().toLowerCase().startsWith('http')) {                            
                            const eventexists = data.events.some(function(item) {
                                return (
                                    item.id === parseInt(event_id) &&
                                    item.all === 1
                                );
                            });
                            if (eventexists) { 
                                const item_temp = {
                                    event_id: event_id,
                                    qr_url: qr,
                                    date: selectedDate
                                };
                                saveAttendanceTemp(item_temp);
                                $('#cardMsg')
                                    .text("Added to TEMP Table")
                                    .removeClass()
                                    .css({
                                        'background-color': 'green',
                                        'color': 'white',
                                        'padding': '10px',
                                        'border-radius': '6px'
                                    });  

                            }
                                                    
                        }
                        else {
                            $('#cardMsg')
                                .text("Participant not in the list !!")
                                .removeClass()
                                .css({
                                    'background-color': 'red',
                                    'color': 'white',
                                    'padding': '10px',
                                    'border-radius': '6px'
                                });  
                        }

                    }
                    $('#std_qr_regno2').val('').focus();

                }                
            });
        })
    });

