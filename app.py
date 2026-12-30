import os
import re
import shutil
from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path
from string import capwords
from tempfile import TemporaryDirectory
from urllib.parse import quote

import streamlit as st
from dotenv import dotenv_values

from products import BUNDLES, BY_ID, PRODUCTS, Product
from rental import PREPARATION_DAYS, FirstRental, first_rental, tanggal, today
from rooms import ROOMS

ROOT = Path(__file__).resolve().parent
PRODUCT_NOTE = (
    "Perbedaan model dan warna dapat terjadi. "
    "Kegunaan barang kami pastikan tetap sama."
)


def whatsapp_number() -> str:
    number = os.getenv("WHATSAPP_NUMBER")
    if number is None:
        number = dotenv_values(ROOT / ".env", interpolate=False).get("WHATSAPP_NUMBER")
    digits = re.sub(r"[ ()-]", "", (number or "").strip()).removeprefix("+")
    if digits.startswith("08"):
        digits = "62" + digits[1:]
    return digits if re.fullmatch(r"[1-9][0-9]{7,14}", digits) else ""


WHATSAPP_NUMBER = whatsapp_number()
st.set_page_config(
    page_title="Mr. Kost",
    page_icon=ROOT / "assets" / "favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.html(ROOT / "style.css")
cart = st.session_state.setdefault("cart", {})
for obsolete_id in cart.keys() - BY_ID.keys():
    del cart[obsolete_id]
st.session_state.setdefault("query", "")
use_static_photos = (
    st.get_option("server.enableStaticServing")
    and (ROOT / "static").is_dir()
    and not st.session_state.get("embed_photos", False)
)


def rupiah(value: int) -> str:
    return f"Rp{value:,}".replace(",", ".")


def rate(product: Product) -> str:
    return rupiah(product.harga) + (" / bulan" if product.sewa else " / kemasan")


@st.cache_data(max_entries=64, show_spinner=False)
def embedded_photo(filename: str, modified: int) -> str:
    # The modification time invalidates cached data when an asset is replaced.
    data = (ROOT / "assets" / filename).read_bytes()
    mime = {".png": "image/png", ".woff2": "font/woff2"}.get(
        Path(filename).suffix.lower(), "image/jpeg"
    )
    return f"data:{mime};base64," + b64encode(data).decode("ascii")


def photo(filename: str, modified: int) -> str:
    source = ROOT / "assets" / filename
    target = ROOT / "static" / filename
    if use_static_photos:
        try:
            if not target.is_file() or target.stat().st_mtime_ns != modified:
                # Publish a complete file, even when multiple sessions open together.
                with TemporaryDirectory(dir=target.parent) as tmp:
                    staged = Path(tmp) / filename
                    shutil.copy2(source, staged)
                    staged.replace(target)
            return f"app/static/{quote(filename)}?v={modified}"
        except OSError:
            pass
    return embedded_photo(filename, modified)


def asset(filename: str) -> str:
    return photo(filename, (ROOT / "assets" / filename).stat().st_mtime_ns)


st.html(
    '<style>@font-face { font-family: "Nunito"; font-weight: 500 700; '
    f'font-display: swap; src: url("{asset("nunito.woff2")}") format("woff2"); }}</style>'
)


def use_embedded_photos():
    st.session_state.embed_photos = True


# A static file can exist on the server while its URL fails in the browser.
photo_monitor = st.components.v2.component(
    "photo_monitor",
    js="""
        export default function({setTriggerValue}) {
            const selector = 'img.product-photo:not([src^="data:"])';
            let reported = false;
            function check(image) {
                if (!reported && image.complete && !image.naturalWidth) {
                    reported = true;
                    setTriggerValue("failed", true);
                }
            }
            function onError(event) {
                if (event.target.matches?.(selector)) check(event.target);
            }
            document.addEventListener("error", onError, true);
            document.querySelectorAll(selector).forEach(check);
            return () => document.removeEventListener("error", onError, true);
        }
    """,
)


# Show the back-to-top button on upward scrolling; hide it on downward or no scrolling.
back_to_top_visibility = st.components.v2.component(
    "back_to_top_visibility",
    js="""
        export default function() {
            const root = document.documentElement;
            const page = document.querySelector('[data-testid="stMain"]');
            if (!page) return;
            let last = page.scrollTop;
            let timer;
            function hide() {
                clearTimeout(timer);
                root.dataset.hideBackToTop = "";
            }
            function show() {
                clearTimeout(timer);
                delete root.dataset.hideBackToTop;
                timer = setTimeout(hide, 2000);
            }
            function onScroll() {
                const moved = page.scrollTop - last;
                if (Math.abs(moved) < 4) return;
                last = page.scrollTop;
                if (moved > 0) hide();
                else show();
            }
            page.addEventListener("scroll", onScroll, {passive: true});
            hide();
            return () => {
                clearTimeout(timer);
                page.removeEventListener("scroll", onScroll);
            };
        }
    """,
)


def picture(product: Product) -> str:
    if product.isi:
        images = '<span aria-hidden="true">+</span>'.join(
            picture(p) for p in product.isi
        )
        return f'<div class="bundle-photos">{images}</div>'
    path = ROOT / "assets" / product.gambar
    if not path.is_file():
        return (
            f'<span class="missing">Foto {escape(product.nama)} belum tersedia</span>'
        )
    source = photo(product.gambar, path.stat().st_mtime_ns)
    return f'<img class="product-photo" src="{source}" alt="{escape(product.nama)}" decoding="async">'


def change(item_id: str, delta: int):
    basket = st.session_state.cart
    quantity = basket.get(item_id, 0) + delta
    if quantity > 0:
        basket[item_id] = quantity
    else:
        basket.pop(item_id, None)
    if delta > 0:
        st.session_state.added = item_id


def show_confirmation():
    item_id = st.session_state.pop("added", None)
    if item_id not in cart:
        return
    item = BY_ID[item_id]
    st.html(
        '<div class="cart-notice" role="status" aria-live="polite">'
        '<span aria-hidden="true">✓</span>'
        f"<div><b>{escape(item.nama)} ditambahkan</b>"
        f"<div>Sekarang {cart[item_id]} {item.satuan} di keranjang</div></div></div>"
    )


def card_info(item: Product) -> str:
    title = f"<strong>{escape(item.nama)}</strong>"
    if not item.isi:
        return f"{title}<small>{rate(item)}</small>"
    normal = sum(part.harga for part in item.isi)
    savings = normal - item.harga
    return (
        f'{title}<small class="contents">{escape(item.rincian)}</small>'
        f'<div class="discount"><s>{rupiah(normal)}</s> '
        f"<span>Hemat {rupiah(savings)}</span></div>"
        f'<b class="package-price">{rate(item)}</b>'
    )


live_search = st.components.v2.component(
    "catalog_search",
    isolate_styles=False,
    html="""
        <form role="search">
            <input type="search" aria-label="Cari" autocomplete="off"
                   placeholder="Cari perlengkapan dan kebutuhan harian">
            <button type="submit" aria-label="Cari" title="Cari">
                <span aria-hidden="true" translate="no">search</span>
            </button>
        </form>
    """,
    js="""
        export default function({parentElement, data, setStateValue}) {
            const form = parentElement.querySelector("form");
            const input = form.querySelector("input");
            if (!input.dataset.ready) {
                input.value = data.query;
                input.dataset.ready = "true";
            }
            input.disabled = data.disabled;
            form.querySelector("button").disabled = data.disabled;
            let pending;
            function search() {
                clearTimeout(pending);
                pending = undefined;
                form.closest('[data-testid="stMain"]')?.scrollTo(0, 0);
                setStateValue("query", input.value);
            }
            input.oninput = event => {
                clearTimeout(pending);
                if (!event.isComposing) pending = setTimeout(search, 120);
            };
            input.onblur = () => {
                if (pending) search();
            };
            input.oncompositionend = search;
            form.onsubmit = event => {
                event.preventDefault();
                search();
            };
            return () => clearTimeout(pending);
        }
    """,
)


def update_query():
    st.session_state.query = st.session_state.search_input.query


def clear_room():
    st.session_state.room_choice = None


name_history = st.components.v2.component(
    "name_history",
    isolate_styles=False,
    js=(ROOT / "name_history.js").read_text(encoding="utf-8"),
)


DUE_DAYS = range(1, 32)


def restore_resident(last):
    # Browser data can be outdated, so only restore choices that still exist.
    if not isinstance(last, dict) or st.session_state.get("resident_restored"):
        return
    st.session_state.resident_restored = True
    if st.session_state.get("property_choice"):
        return
    if last.get("due_day") in DUE_DAYS:
        st.session_state.due_day_choice = last["due_day"]
    property_name, room = last.get("property"), last.get("room")
    if isinstance(property_name, str) and property_name in ROOMS:
        st.session_state.property_choice = property_name
        if room in ROOMS[property_name]:
            st.session_state.room_choice = room


@st.dialog("Data penghuni", dismissible=False)
def ask_resident():
    with st.container(key="resident"):
        st.caption(
            "Data ini akan muncul di pesan WhatsApp saat kamu memesan barang. "
            "Tanggal jatuh tempo dipakai untuk menghitung biaya sewa pertama."
        )
        entry = name_history(
            key="resident_name",
            default={"value": "", "last": None},
            on_value_change=lambda: None,
            on_last_change=lambda: None,
        )
        restore_resident(entry.last)
        name = entry.value.strip()
        property_name = st.selectbox(
            "Nama kos",
            list(ROOMS),
            index=None,
            placeholder="Cari atau pilih kos",
            filter_mode="contains",
            key="property_choice",
            on_change=clear_room,
        )
        choices = ROOMS.get(property_name, ())
        room = st.selectbox(
            "Nomor kamar",
            choices,
            index=None,
            placeholder=(
                "Cari atau pilih nomor kamar"
                if choices
                else "Pilih kos terlebih dahulu"
            ),
            filter_mode="contains",
            key="room_choice",
            disabled=not choices,
        )
        due_day = st.selectbox(
            "Tanggal jatuh tempo sewa kost",
            DUE_DAYS,
            index=None,
            format_func=lambda day: f"Setiap tanggal {day}",
            placeholder="Pilih tanggal bayar sewa kost",
            filter_mode="contains",
            key="due_day_choice",
        )
        if st.button(
            "Lanjut ke Beranda",
            type="primary",
            width="stretch",
            key="enter_home",
            icon=":material/arrow_forward:",
            icon_position="right",
        ):
            if not name:
                st.error("Masukkan nama kamu.")
            elif not property_name:
                st.error("Pilih nama kos.")
            elif room not in choices:
                st.error("Pilih nomor kamar yang sesuai dengan kos kamu.")
            elif due_day is None:
                st.error("Pilih tanggal jatuh tempo sewa kost.")
            else:
                st.session_state.resident = (name, property_name, room, due_day)
                st.rerun()


def brand():
    st.html(
        f'<div class="brand"><img class="product-photo" src="{asset("logo.png")}" alt="">'
        "Mr. Kost</div>"
    )


def catalog(background=False):
    with st.container(key="backdrop" if background else "home"):
        with st.container(key="bar", horizontal=True):
            brand()
            live_search(
                key="search_input",
                data={"query": st.session_state.query, "disabled": background},
                on_query_change=update_query,
            )
            if st.button(
                "FAQ", icon=":material/help:", key="open_faq", disabled=background
            ):
                st.switch_page(faq_page)
            with st.container(key="basket", horizontal=True):
                if st.button(
                    "Keranjang",
                    icon=":material/shopping_cart:",
                    key="open",
                    disabled=background,
                ):
                    st.switch_page(cart_page)
                pulse = " pulse" if "added" in st.session_state else ""
                st.html(f'<span class="count{pulse}">{sum(cart.values())}</span>')

        with st.container(key="catalog"):
            st.html('<h1 id="atas-katalog" tabindex="-1">Perlengkapan Sewa</h1>')
            st.html(f'<p class="product-note">{PRODUCT_NOTE}</p>')
            query = st.session_state.query.strip().casefold()
            sections = []
            for heading, grid, items in [
                ("Pilihan Barang Sewa", "rent", [p for p in PRODUCTS if p.sewa]),
                ("Kebutuhan Harian", "daily", [p for p in PRODUCTS if not p.sewa]),
                ("Paket Bundling", "bundles", BUNDLES),
            ]:
                group = [
                    p
                    for p in items
                    if query in p.nama.casefold() or query in p.rincian.casefold()
                ]
                if group:
                    sections.append((heading, grid, group))
            if not sections:
                st.write("Barang tidak ditemukan")
                return

            links = "".join(
                f'<a href="#kategori-{grid}">{heading}</a>'
                for heading, grid, _ in sections
            )
            inert = " inert" if background else ""
            back_to_top = "" if background else (
                '<a class="back-to-top" href="#atas-katalog" '
                'aria-label="Kembali ke atas" title="Kembali ke atas">↑</a>'
            )
            st.html(
                '<p class="category-label" id="pilih-kategori">Pilih Kategori</p>'
                f'<nav class="category-nav" aria-labelledby="pilih-kategori"{inert}>{links}</nav>'
                + back_to_top
            )
            for heading, grid, group in sections:
                st.html(f'<h2 id="kategori-{grid}" tabindex="-1">{heading}</h2>')
                with st.container(key=grid, horizontal=True):
                    for item in group:
                        with st.container(key=f"card_{item.id}"):
                            st.html(picture(item))
                            with st.container(key=f"details_{item.id}"):
                                st.html(card_info(item))
                                st.button(
                                    "Tambahkan",
                                    key=f"add_{item.id}",
                                    width="stretch",
                                    on_click=change,
                                    args=(item.id, 1),
                                    disabled=background,
                                )


def line_cost(product: Product, quantity: int, plan: FirstRental) -> int:
    amount = product.harga * quantity
    return plan.cost(amount) if product.sewa else amount


def remaining_dates(plan: FirstRental, start: date) -> str:
    if plan.due == start:
        return " (jatuh tempo hari ini)"
    return f" ({start:%d/%m/%Y} sampai jatuh tempo {plan.due:%d/%m/%Y})"


def rental_notes(plan: FirstRental, start: date) -> list[str]:
    if plan.deferred:
        reason = "jadi periode berjalan tidak ditagih"
    else:
        reason = f"dikurangi {PREPARATION_DAYS} hari persiapan barang"
    return [
        f"Sisa masa kost {plan.remaining} hari{remaining_dates(plan, start)}, {reason}.",
        f"Biaya sewa pertama dihitung {plan.billed_days} dari {plan.period_days} hari.",
    ]


def payment_time(plan: FirstRental) -> str:
    # A deferred first payment is billed together with the rent on the due date.
    return f"{'pada' if plan.deferred else 'sebelum'} {tanggal(plan.payment_date)}"


def joint_payment_notes(plan: FirstRental) -> list[str]:
    if not plan.deferred:
        return []
    return [
        "Pembayaran pertama dilakukan pada tanggal jatuh tempo sewa kost, sehingga "
        "penghuni wajib membayar total biaya sewa kost + sewa barang."
    ]


def cost_rows(rows: list[tuple[str, str]]) -> str:
    return "".join(
        f"<div>{escape(label)} <span>{value}</span></div>" for label, value in rows
    )


def calculation(items: list[tuple[Product, int]], plan: FirstRental, start: date) -> str:
    rows = [
        ("Tanggal pemesanan", tanggal(start)),
        ("Jatuh tempo kost", tanggal(plan.due)),
        ("Sisa masa kost", f"{plan.remaining} hari"),
        ("Dasar hitungan 1 bulan", f"{plan.period_days} hari"),
    ]
    if plan.deferred:
        discount = PREPARATION_DAYS - plan.remaining
        rows += [
            ("Potongan hari", f"{PREPARATION_DAYS} − {plan.remaining} = {discount} hari"),
            (
                "Hari yang dihitung",
                f"{plan.period_days} − {discount} = {plan.billed_days} hari",
            ),
        ]
    else:
        rows.append(
            (
                "Hari yang dihitung",
                f"{plan.remaining} − {PREPARATION_DAYS} = {plan.billed_days} hari",
            )
        )
    for item, quantity in items:
        if not item.sewa:
            continue
        units = f"{quantity} × " if quantity > 1 else ""
        rounded = item.harga * quantity * plan.billed_days % plan.period_days
        rows.append(
            (
                item.nama,
                f"{plan.billed_days} / {plan.period_days} × {units}{rupiah(item.harga)} = "
                f"<b>{rupiah(line_cost(item, quantity, plan))}</b>"
                + (" (dibulatkan)" if rounded else ""),
            )
        )
    return f'<div class="cost-details">{cost_rows(rows)}</div>'


def order_url(total: int, monthly: int, plan: FirstRental, start: date) -> str:
    name, property_name, room, _ = st.session_state.resident
    lines = [
        "Halo Mr. Kost, saya ingin memesan barang berikut.",
        "",
        "*Data Penghuni*",
        f"Nama: {capwords(name)}",
        f"Kos: {property_name}",
        f"Kamar: {room}",
        f"Jatuh tempo kost: {tanggal(plan.due)}",
    ]
    number = 0
    for heading, rental in [("Biaya Sewa Pertama", True), ("Pembelian", False)]:
        group = [
            (BY_ID[item_id], quantity)
            for item_id, quantity in cart.items()
            if BY_ID[item_id].sewa == rental
        ]
        if group:
            lines += ["", f"*{heading}*"]
        for product, quantity in group:
            number += 1
            amount = f"{quantity} {product.satuan}"
            if product.sewa:
                amount += f" × {rupiah(product.harga)}/bulan"
            elif quantity > 1:
                amount += f" × {rupiah(product.harga)}"
            lines.append(
                f"{number}. {product.nama} ({amount}): "
                f"{rupiah(line_cost(product, quantity, plan))}"
            )
            if product.isi:
                contents = ", ".join(part.nama for part in product.isi)
                lines.append(f"_Isi: {contents}_")
    label, extra, notes = "Total", "", [PRODUCT_NOTE]
    if monthly:
        label = f"Total biaya pertama dibayar {payment_time(plan)}"
        extra = " (+ biaya sewa kost)" if plan.deferred else ""
        notes = [
            " ".join(rental_notes(plan, start)),
            *joint_payment_notes(plan),
            f"Mulai {tanggal(plan.full_rate_from)}: {rupiah(monthly)}/bulan",
            PRODUCT_NOTE,
        ]
    lines += ["", f"*{label}: {rupiah(total)}{extra}*", "", "Catatan:"]
    lines += [f"- {note}" for note in notes]
    lines += ["", "Mohon konfirmasinya. Terima kasih."]
    return f"https://wa.me/{WHATSAPP_NUMBER}?text=" + quote("\n".join(lines), safe="")


def cart_row(product: Product, quantity: int, plan: FirstRental):
    key = product.id
    kind = "Sewa" if product.sewa else "Beli"
    contents = f"<small>{escape(product.rincian)}</small>" if product.isi else ""
    with st.container(key=f"row_{key}", horizontal=True):
        st.html(picture(product))
        st.html(
            f"<strong>{escape(product.nama)}</strong>{contents}"
            f"<small>{kind} · {quantity} {product.satuan}</small><small>{rate(product)}</small>"
        )
        with st.container(key=f"qty_{key}", horizontal=True):
            for delta, symbol, label in [(-1, "−", "Kurangi"), (1, "+", "Tambah")]:
                if delta == 1:
                    st.html(f"<b>{quantity}</b>")
                st.button(
                    symbol,
                    key=f"{label}_{key}",
                    help=f"{label} {product.nama}",
                    disabled=quantity == 1 and delta < 0,
                    on_click=change,
                    args=(key, delta),
                )
        st.html(f'<b class="amount">{rupiah(line_cost(product, quantity, plan))}</b>')
        st.button(
            "",
            icon=":material/delete:",
            key=f"delete_{key}",
            help=f"Hapus {product.nama}",
            on_click=change,
            args=(key, -quantity),
        )


def basket():
    with st.container(key="veil"):
        with st.container(key="panel"):
            with st.container(key="title", horizontal=True):
                st.html("<h2>Keranjang</h2>")
                if st.button("", icon=":material/close:", key="close", help="Tutup"):
                    st.switch_page(home_page)
            if not cart:
                st.html('<p class="empty">Keranjang masih kosong</p>')
            start = today()
            plan = first_rental(st.session_state.resident[3], start)
            for item_id, quantity in cart.items():
                cart_row(BY_ID[item_id], quantity, plan)
            items = [(BY_ID[key], quantity) for key, quantity in cart.items()]
            total = sum(line_cost(item, qty, plan) for item, qty in items)
            monthly = sum(item.harga * qty for item, qty in items if item.sewa)
            if monthly:
                purchases = sum(item.harga * qty for item, qty in items if not item.sewa)
                rows = [("Biaya sewa pertama", rupiah(total - purchases))]
                if purchases:
                    rows.append(("Pembelian", rupiah(purchases)))
                rows.append(
                    (
                        f"Sewa mulai {tanggal(plan.full_rate_from)}",
                        f"{rupiah(monthly)}/bulan",
                    )
                )
                notes = [
                    *rental_notes(plan, start),
                    f"<b>Dibayar {payment_time(plan)}.</b>",
                    *joint_payment_notes(plan),
                ]
                points = "".join(f"<li>{note}</li>" for note in notes)
                st.html(f'<ul class="cost-note">{points}</ul>')
                with st.container(key="calculation"):
                    with st.expander("Lihat cara hitung"):
                        st.html(calculation(items, plan, start))
                st.html(f'<div class="cost-details">{cost_rows(rows)}</div>')
            label = "Total biaya pertama" if monthly else "Total"
            st.html(f'<div class="total">{label} <b>{rupiah(total)}</b></div>')
            with st.container(key="actions", horizontal=True):
                if st.button("Pilih Barang Lain", key="back"):
                    st.switch_page(home_page)
                with st.container(key="checkout", width="content"):
                    if cart and WHATSAPP_NUMBER:
                        st.link_button(
                            "Lanjut ke WhatsApp",
                            order_url(total, monthly, plan, start),
                            icon=":material/arrow_forward:",
                            icon_position="right",
                        )
                    else:
                        st.button(
                            "Lanjut ke WhatsApp",
                            disabled=True,
                            key="empty_checkout",
                            help=(
                                "Nomor WhatsApp belum dikonfigurasi dengan benar."
                                if cart
                                else None
                            ),
                            icon=":material/arrow_forward:",
                            icon_position="right",
                        )
    catalog(background=True)


def faq():
    with st.container(key="faq"):
        with st.container(key="faq_bar", horizontal=True):
            brand()
            if st.button("Beranda", icon=":material/arrow_back:", key="faq_home"):
                st.switch_page(home_page)
        st.html(ROOT / "faq.html")


home_page = st.Page(catalog, title="Beranda", default=True)
cart_page = st.Page(basket, title="Keranjang", url_path="keranjang")
faq_page = st.Page(faq, title="FAQ", url_path="faq")
page = st.navigation([home_page, cart_page, faq_page], position="hidden")
if page == faq_page:
    # The terms stay readable from a direct link, before resident data is filled in.
    page.run()
elif "resident" not in st.session_state:
    ask_resident()
    catalog(background=True)
else:
    page.run()
    show_confirmation()
    back_to_top_visibility(key="back_to_top_visibility")
    # Keep this mounted: a quick rerun could remove it before the browser saves.
    saved = dict(zip(("name", "property", "room", "due_day"), st.session_state.resident))
    name_history(key="save_resident", data={"save": saved})

# A photo rerun while the dialog is open could clear the restored resident data.
if use_static_photos and (page == faq_page or "resident" in st.session_state):
    photo_monitor(key="photo_monitor", on_failed_change=use_embedded_photos)
