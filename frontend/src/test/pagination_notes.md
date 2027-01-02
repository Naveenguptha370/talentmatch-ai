# PaginationBar Test Plan

Planned Vitest assertions once PaginationBar PR merges:
- Renders disabled Previous button on page 1
- Renders disabled Next button on final page
- Fires onChange with incremented/decremented page index
- Hides controls when totalPages <= 1
