"""The `fields` command: show available fields for queries and format strings."""

from __future__ import annotations

from typing import TYPE_CHECKING

from beets import library, ui

if TYPE_CHECKING:
    import optparse
    from collections.abc import Iterable

    from beets.dbcore import Model
    from beets.library import Library


def fields_func(lib: Library, opts: optparse.Values, args: list[str]) -> None:
    def _print_rows(names: Iterable[str], model: type[Model]) -> None:
        for name in sorted(names):
            if opts.types:
                name = f"{name} ({type(model._type(name)).__name__})"
            ui.print_(f"  {name}")

    ui.print_("Item fields:")
    _print_rows(library.Item.all_keys(), library.Item)

    ui.print_("Album fields:")
    _print_rows(library.Album.all_keys(), library.Album)

    with lib.transaction() as tx:
        # The SQL uses the DISTINCT to get unique values from the query
        unique_fields = "SELECT DISTINCT key FROM ({})"

        for model in (library.Item, library.Album):
            ui.print_(f"{model.__name__} flexible attributes:")
            rows = tx.query(unique_fields.format(model._flex_table))
            _print_rows((row["key"] for row in rows), model)


fields_cmd = ui.Subcommand(
    "fields", help="show fields available for queries and format strings"
)
fields_cmd.parser.add_option(
    "-t",
    "--types",
    action="store_true",
    default=False,
    help="show the type of each field",
)
fields_cmd.func = fields_func
