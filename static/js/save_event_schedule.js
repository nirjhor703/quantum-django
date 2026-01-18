$(document).ready(function(){

    // ------------------ ADD ------------------
    $("#addForm").submit(function(e){
        e.preventDefault(); // prevent page reload

        const event_id = $("#event").val();
        const schedule_date = $("#schedule_date").val();

        if(!event_id || !schedule_date){
            toastr.warning("Event & Date are required!");
            return;
        }

        $.ajax({
            url: "/event-schedule/",
            type: "POST",
            data: {
                event: event_id,
                date: schedule_date,
                csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val()
            },
            success: function(res){
                if(res.status=="success"){
                    toastr.success(res.message);
                    // redirect to last page after 1 second
                    setTimeout(function(){
                        window.location.href = "/event-schedule/?page="+res.redirect_page;
                    }, 1000);
                } else if(res.status=="exists"){
                    toastr.warning(res.message);
                } else {
                    toastr.error("Error: "+res.message);
                }
            },
            error:function(xhr,status,error){
                toastr.error("Server error: "+error);
            }
        });
    });

    // ------------------ EDIT ------------------
    $(document).on("click",".editBtn",function(){
        let id = $(this).data("id");
        $.get("/event-schedule/get/"+id+"/", function(res){
            $("#edit_id").val(res.id);
            $("#edit_event").val(res.event);
            $("#edit_date").val(res.date);
            $("#editModal").modal("show");
        });
    });

    $("#editForm").submit(function(e){
        e.preventDefault();
        $.post("/event-schedule/update/", $(this).serialize(), function(res){
            if(res.status=="success"){
                toastr.success(res.message);
                setTimeout(function(){ location.reload(); }, 1000);
            } else {
                toastr.error(res.message);
            }
        });
    });

    // ------------------ DELETE ------------------
    $(document).on("click",".deleteBtn",function(){
        if(confirm("Delete this schedule?")){
            let id = $(this).data("id");
            $.get("/event-schedule/delete/"+id+"/", function(res){
                if(res.status=="success"){
                    toastr.success("Deleted!");
                    setTimeout(function(){ location.reload(); }, 800);
                } else {
                    toastr.error(res.message);
                }
            });
        }
    });

});
