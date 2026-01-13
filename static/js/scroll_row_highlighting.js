function enableRowNavigation(tableBodySelector, containerSelector) {

    const $tableBody = $(tableBodySelector);
    const $container = $(containerSelector);

    // Highlight first row on load
    function highlightFirst() {
        const $firstRow = $tableBody.find("tr:first");
        if ($firstRow.length) {
            $tableBody.find(".highlighted-row").removeClass("highlighted-row");
            $firstRow.addClass("highlighted-row");
        }
    }

    highlightFirst();

    // Click to highlight
    $tableBody.off("click.rowSelect").on("click.rowSelect", "tr", function () {
        $tableBody.find(".highlighted-row").removeClass("highlighted-row");
        $(this).addClass("highlighted-row");
    });

    // Keyboard navigation
    $(document).off("keydown.rowNav_" + tableBodySelector).on("keydown.rowNav_" + tableBodySelector, function (e) {
        
        if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;

        e.preventDefault();

        const $current = $tableBody.find(".highlighted-row");
        let $next = null;

        if (!$current.length) {
            $next = $tableBody.find("tr:first");
        } else if (e.key === "ArrowDown") {
            $next = $current.next("tr");
        } else if (e.key === "ArrowUp") {
            $next = $current.prev("tr");
        }

        if ($next && $next.length) {
            $tableBody.find(".highlighted-row").removeClass("highlighted-row");
            $next.addClass("highlighted-row");

            // Scroll into view
            $container[0].scrollTop = $next[0].offsetTop - 100;
        }
    });
}
