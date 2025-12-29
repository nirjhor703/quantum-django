document.addEventListener("DOMContentLoaded", function() {
    const searchForm = document.getElementById("searchForm");
    const qrInput = document.getElementById("std_qr_regno1");

    searchForm.addEventListener("submit", function(e) {
        e.preventDefault();

        let qr_regno = qrInput.value.trim();
        console.log("QR/RegNo entered:", qr_regno); // debug

        if (!qr_regno) {
            alert("Please enter a QR or Reg No.");
            return;
        }

        fetch(`/std_search/?std_qr_regno1=${encodeURIComponent(qr_regno)}`, {
            headers: { "X-Requested-With": "XMLHttpRequest" }
        })
        .then(response => response.json())
        .then(data => {
            console.log("AJAX response:", data);

            if (data.status === "ok" && data.data.length > 0) {
                const staff = data.data[0];

                // Fill the form fields
                document.getElementById("uid").value = staff.sl || "";
                document.getElementById("name").value = staff.name || "";
                document.getElementById("mobile").value = staff.phone || "";
                document.getElementById("branch").value = staff.branch_name || "";

                // Show the staff image (with fallback)
                const img = document.getElementById("photo");
                img.onerror = () => { img.src = "/media/none.jpg"; };
                img.src = `${data.MEDIA_URL}${staff.sl}.jpeg`;

                // Clear the search input
                qrInput.value = "";

            } else {
                // Staff not found, clear form
                alert("No staff found.");
                document.getElementById("uid").value = "";
                document.getElementById("name").value = "";
                document.getElementById("mobile").value = "";
                document.getElementById("branch").value = "";
                document.getElementById("photo").src = "/media/none.jpg";
            }
        })
        .catch(err => {
            console.error("AJAX error:", err);
        });
    });
});
