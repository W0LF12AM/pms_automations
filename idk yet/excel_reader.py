import openpyxl
from typing import TypedDict, List


class ItemData(TypedDict):
    no: int
    main_component: str
    sub_component: str
    part_name: str
    part_number: str
    item_code: str
    satuan: str
    min_qty: str
    interval_hour: str
    maximum_hour: str
    tags: List[str]


def load_inventory_items(filepath: str = "Inventory_MV._LATIFAH_BARUNA_SemuaStok.xlsx") -> List[ItemData]:
    """
    Load items from Excel and apply business rules:
    - item code = part number (jika kosong / '-' -> 'no part number')
    - part name = Nama Barang / Part Description
    - part number = Part Number
    - min qty = 1
    - interval hour = 12000
    - maximum hour in calendar = 1
    - tags = [item_code, part_name, sub_component]
    """
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active  # or wb['Inventory_MV. LATIFAH BARUNA']

    items: List[ItemData] = []

    # Row 1 is title, Row 2 is header, Data starts from Row 3
    for r in range(3, ws.max_row + 1):
        no_val = ws.cell(r, 1).value
        if no_val is None:
            continue

        try:
            no = int(no_val)
        except (ValueError, TypeError):
            continue

        main_comp = str(ws.cell(r, 2).value or "").strip()
        sub_comp = str(ws.cell(r, 3).value or "").strip()
        part_desc = str(ws.cell(r, 4).value or "").strip()
        part_num = str(ws.cell(r, 5).value or "").strip()
        satuan = str(ws.cell(r, 6).value or "").strip()

        # Rule item code
        if not part_num or part_num == "-":
            item_code = "no part number"
            clean_part_number = "-"
        else:
            item_code = part_num
            clean_part_number = part_num

        min_qty = "1"
        interval_hour = "12000"
        maximum_hour = "1"

        tags = [
            item_code,
            part_desc,
            sub_comp
        ]

        items.append({
            "no": no,
            "main_component": main_comp,
            "sub_component": sub_comp,
            "part_name": part_desc,
            "part_number": clean_part_number,
            "item_code": item_code,
            "satuan": satuan,
            "min_qty": min_qty,
            "interval_hour": interval_hour,
            "maximum_hour": maximum_hour,
            "tags": tags
        })

    return items
