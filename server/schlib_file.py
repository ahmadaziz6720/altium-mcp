"""The footprint links of a symbol in a saved .SchLib, and the .PcbLib beside
it that a placed part's footprint is linked to (A116).

A part placed from a .SchLib comes with the footprint models its symbol
holds. A symbol links a footprint by the library's file name alone (Altium
then takes the first library of that name the project, the installed
libraries or the search path reach) or by a full path, which may be another
folder's copy. edit_schematic's place_component links each footprint to the
.PcbLib beside the .SchLib instead, when one there holds it.

A .SchLib is an OLE compound file: one storage per symbol, whose Data stream
holds its records (as a .SchDoc's FileHeader does): the component first
(LIBREFERENCE), its implementations (RECORD=45) with MODELTYPE, MODELNAME and
the library as MODELDATAFILE0.
"""

import os

import pythoncom

import pcblib_file
from pcblib_file import _CHILD, _STORAGE, _open_root, _read_stream
from schdoc_reader import parse_records


def _symbol_records(root, symbol):
    names = [e[0] for e in root.EnumElements() if e[1] == _STORAGE]
    # Storage names are symbol names cut to 31 characters: check those first
    likely = [n for n in names if symbol.upper().startswith(n.upper())]
    for name in likely + [n for n in names if n not in likely]:
        storage = root.OpenStorage(name, None, _CHILD, None, 0)
        try:
            records = parse_records(_read_stream(storage, "Data"))
        except pythoncom.com_error:
            continue
        if records and records[0] and records[0].get("LIBREFERENCE") == symbol:
            return records
    return None


def symbol_footprints(path, symbol):
    """The footprint models of the symbol (its library reference, as the
    placement matches it) in the saved file: [(model name, library as
    stored)]; [] when the symbol is not there, None when the file cannot be
    read."""
    temp = None
    root = None
    try:
        root, temp = _open_root(path)
        records = _symbol_records(root, symbol)
    except (pythoncom.com_error, OSError):
        return None
    finally:
        root = None
        if temp:
            try:
                os.remove(temp)
            except OSError:
                pass
    return [(r.get("MODELNAME", ""), r.get("MODELDATAFILE0", "")) for r in records or []
            if r and r.get("RECORD") == "45" and r.get("MODELTYPE", "").upper() == "PCBLIB" and r.get("MODELNAME")]


def beside_links(schlib, symbol, footprints=symbol_footprints, holds=pcblib_file.holds_footprint):
    """[(model, .PcbLib path)]: each footprint of the symbol that a .PcbLib in
    the .SchLib's folder holds, and is not linked there already. The library
    the symbol's link names by file name comes first; else the one .PcbLib
    there that holds the footprint (none when several do)."""
    folder = os.path.dirname(schlib)
    try:
        pcblibs = sorted(f for f in os.listdir(folder) if f.lower().endswith(".pcblib")
                         and os.path.isfile(os.path.join(folder, f)))
    except OSError:
        return []
    if not pcblibs:
        return []
    links = []
    for model, library in footprints(schlib, symbol) or []:
        if os.path.dirname(library) and os.path.normcase(os.path.dirname(library)) == os.path.normcase(folder):
            continue
        named = [f for f in pcblibs if f.lower() == os.path.basename(library).lower()]
        if named and holds(os.path.join(folder, named[0]), model):
            links.append((model, os.path.join(folder, named[0])))
            continue
        others = [f for f in pcblibs if f not in named and holds(os.path.join(folder, f), model)]
        if len(others) == 1:
            links.append((model, os.path.join(folder, others[0])))
    return links
