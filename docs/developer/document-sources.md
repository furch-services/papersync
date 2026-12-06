# Document sources

!!! info "In progress"
    Support for several document types (#8) and pluggable sources such as Kimai (#35)
    is being built for v1.1.0. The interface is proposed in
    [PR #49](https://github.com/furch-services/papersync/pull/49) and discussed in
    [issue #35](https://github.com/furch-services/papersync/issues/35). This page will
    describe it once it's merged.

Today PaperSync has one source: Papierkram invoices, fetched by
`app/services/papierkram.py` and processed by `app/services/sync.py`.
